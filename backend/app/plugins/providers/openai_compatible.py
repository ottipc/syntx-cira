"""Provider family `openai_compatible` (S₁.1 v1.1 06.2): every server that speaks the OpenAI chat-completions
interface — public APIs (OpenAI itself) and self-hosted servers (vLLM, Ollama, LM Studio, …).

P5: presets (OpenAI, self-hosted) are form data, not code paths — every value stays editable and further providers
of this family are plain configuration. The local token count is a strict upper bound for byte-level BPE
tokenizers (every token covers at least one byte) plus message framing; it is no estimate."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Annotated, Any, Literal

from pydantic import Field

from ...contracts.ai import (LevelState, ModelConfig, ParameterSet, ProbeResult, ProviderCapabilities,
                             ProviderConfig)
from ...contracts.f05_live import ModelRequest
from ...contracts.s1_common import Tri, ui
from ..base import FormModel, ProviderError, ProviderResponse, Transport, WireRequest, WireResponse, check_form
from ._chat import chat_wire, parse_chat


class Settings(FormModel):
    chat_path: Annotated[str, Field(pattern=r"^/[A-Za-z0-9/_.\-]*$", json_schema_extra=ui(1, "text"))] = \
        "/v1/chat/completions"
    models_path: Annotated[str, Field(pattern=r"^/[A-Za-z0-9/_.\-]*$", json_schema_extra=ui(2, "text"))] = \
        "/v1/models"
    extra_headers: Annotated[dict[Annotated[str, Field(pattern=r"^[A-Za-z0-9-]{1,64}$")], str],
                             Field(max_length=16, json_schema_extra=ui(3, "json",
                                                                       help="never put credentials here"))] = {}
    attests_dated_snapshots: Annotated[bool, Field(json_schema_extra=ui(
        4, "checkbox", help="owner decision: the provider's contract binds a dated model id to exactly one fixed "
                            "snapshot; then a reported id equal to a PINNED model id counts as PINNED_ATTESTED"))] = \
        False


BYTE_BOUND = "byte_level_bpe_bound"
FRAMING_PER_MESSAGE = 4  # role marker, separators (upper bound for chat framing)
FRAMING_PER_REQUEST = 3  # reply primer


class ModelSettings(FormModel):
    tokenizer: Annotated[Literal["none", "byte_level_bpe_bound"], Field(json_schema_extra=ui(
        1, "select", help="byte_level_bpe_bound: strict upper bound (UTF-8 bytes + framing) for byte-level BPE models; "
                          "none: no local count ⇒ CONTEXT_UNVERIFIED"))] = "none"


class Parameters(FormModel):
    """All optional and without defaults: a parameter that is not set is not sent."""

    temperature: Annotated[float | None, Field(ge=0, le=2, json_schema_extra=ui(1, "number"))] = None
    top_p: Annotated[float | None, Field(gt=0, le=1, json_schema_extra=ui(2, "number"))] = None
    max_tokens: Annotated[int | None, Field(ge=1, le=1_000_000, json_schema_extra=ui(3, "number"))] = None
    max_completion_tokens: Annotated[int | None, Field(ge=1, le=1_000_000, json_schema_extra=ui(
        9, "number", help="newer models use this instead of max_tokens"))] = None
    seed: Annotated[int | None, Field(ge=0, le=2**31 - 1, json_schema_extra=ui(4, "number"))] = None
    presence_penalty: Annotated[float | None, Field(ge=-2, le=2, json_schema_extra=ui(5, "number"))] = None
    frequency_penalty: Annotated[float | None, Field(ge=-2, le=2, json_schema_extra=ui(6, "number"))] = None
    stop: Annotated[list[Annotated[str, Field(min_length=1, max_length=64)]] | None,
                    Field(max_length=4, json_schema_extra=ui(7, "list"))] = None
    response_format: Annotated[Literal["text", "json_object"] | None, Field(json_schema_extra=ui(8, "select"))] = None


class OpenAICompatible:
    family_id = "openai_compatible"
    version = "1.1.0"
    label = "OpenAI-compatible chat interface"
    config_model: type[FormModel] = Settings
    model_model: type[FormModel] = ModelSettings
    parameter_model: type[FormModel] = Parameters

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(supports_seed=Tri.UNKNOWN, reports_resolved_model=Tri.YES,
                                    stateless_by_contract=Tri.YES, json_mode=Tri.UNKNOWN,
                                    declares_context_window=Tri.NO)

    def validate(self, provider: ProviderConfig, model: ModelConfig | None, params: ParameterSet | None
                 ) -> tuple[str, ...]:
        errs = [f"settings.{e}" for e in check_form(Settings, provider.settings)]
        if provider.family_id != self.family_id:
            errs.append(f"provider family {provider.family_id} ≠ {self.family_id}")
        if model is not None:
            errs += [f"model.settings.{e}" for e in check_form(ModelSettings, model.settings)]
            if model.provider.id != provider.id.id:
                errs.append(f"model belongs to {model.provider.id}, not {provider.id.id}")
        if params is not None:
            errs += [f"parameters.{e}" for e in check_form(Parameters, params.values)]
            if params.family_id != self.family_id:
                errs.append(f"parameter family {params.family_id} ≠ {self.family_id}")
            if params.values.get("max_tokens") is not None and params.values.get("max_completion_tokens") is not None:
                errs.append("set either max_tokens or max_completion_tokens, not both")
            mt = self._out(params.values)
            if model is not None and isinstance(mt, int) and isinstance(model.max_output_tokens, int) \
                    and mt > model.max_output_tokens:
                errs.append(f"output limit (max_tokens / max_completion_tokens) {mt} > model max_output_tokens "
                            f"{model.max_output_tokens}")
        return tuple(errs)

    def probe(self, provider: ProviderConfig, secret: str | None, timeout_s: float) -> ProbeResult:
        """GET <endpoint><models_path>: metadata only, no content is sent."""
        s = Settings.model_validate_json(json.dumps(provider.settings))
        headers = {"Accept": "application/json", **s.extra_headers}
        if provider.auth_scheme == "BEARER" and secret:
            headers["Authorization"] = f"Bearer {secret}"
        elif provider.auth_scheme == "HEADER_KEY" and secret and provider.auth_header_name:
            headers[provider.auth_header_name] = secret
        req = urllib.request.Request(provider.endpoint.rstrip("/") + s.models_path, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as r:  # noqa: S310 — host checked by the caller
                body = json.loads(r.read(1_048_576).decode("utf-8"))
        except urllib.error.HTTPError as e:
            reason = f"credential rejected (HTTP {e.code})" if e.code in (401, 403) else f"HTTP {e.code}"
            return ProbeResult(state=LevelState.NOT_READY, reasons=(reason,))
        except (urllib.error.URLError, TimeoutError, OSError):
            return ProbeResult(state=LevelState.NOT_READY, reasons=("endpoint unreachable",))
        except ValueError:
            return ProbeResult(state=LevelState.UNKNOWN, reasons=("model list is not JSON",))
        ids = tuple(sorted(str(m.get("id")) for m in body.get("data", []) if isinstance(m, dict) and m.get("id")))
        return ProbeResult(state=LevelState.READY, models=ids[:500])

    # ---- call path (P3, P5) -----------------------------------------------------------------------------
    def to_wire(self, request: ModelRequest, provider: ProviderConfig, model: ModelConfig) -> WireRequest:
        """Authorization headers are added by F08 right before the send; they never pass through a plugin. The
        response format travels in the provider's object form."""
        s = Settings.model_validate_json(json.dumps(provider.settings))
        params = dict(request.parameters)
        if isinstance(params.get("response_format"), str):
            params["response_format"] = {"type": params["response_format"]}
        req = request.model_copy(update={"parameters": params})
        return chat_wire(provider.endpoint.rstrip("/") + s.chat_path, req, dict(s.extra_headers))

    def from_wire(self, response: WireResponse) -> ProviderResponse | ProviderError:
        return parse_chat(response)

    @staticmethod
    def _out(values: dict[str, Any]) -> int | None:
        for k in ("max_completion_tokens", "max_tokens"):
            v = values.get(k)
            if isinstance(v, int) and not isinstance(v, bool):
                return v
        return None

    def output_bound(self, model: ModelConfig, params: ParameterSet) -> int | None:
        mt = self._out(params.values)
        if mt is not None:
            return mt
        return model.max_output_tokens if isinstance(model.max_output_tokens, int) else None

    def count_tokens_locally(self, request: ModelRequest, model: ModelConfig) -> int | None:
        """Strict upper bound for byte-level BPE tokenizers: tokens ≤ UTF-8 bytes, plus framing (v1.1 08.6)."""
        ms = ModelSettings.model_validate_json(json.dumps(model.settings))
        if ms.tokenizer != BYTE_BOUND:
            return None
        return sum(len(m.content.encode("utf-8")) + FRAMING_PER_MESSAGE for m in request.messages) + \
            FRAMING_PER_REQUEST

    def attests_pinned(self, provider: ProviderConfig, model: ModelConfig, reported_model_id: str) -> bool:
        s = Settings.model_validate_json(json.dumps(provider.settings))
        return s.attests_dated_snapshots and model.pinning == "PINNED" and reported_model_id == model.model_id

    def transport(self) -> Transport | None:
        return None  # HTTP transport of F08

    def presets(self) -> tuple[dict[str, Any], ...]:
        """Form presets (data only, every value editable). OpenAI: synthetic data only — customer data needs the
        legal release T-7 and stays off."""
        return (
            {"preset_id": "openai", "label": "OpenAI API",
             "provider": {"label": "OpenAI", "family_id": self.family_id, "endpoint": "https://api.openai.com/v1",
                          "endpoint_class": "PUBLIC_API", "auth_scheme": "BEARER", "customer_data_allowed": False,
                          "settings": {"chat_path": "/chat/completions", "models_path": "/models"}},
             "egress_host": "api.openai.com",
             "model": {"label": "gpt-4o-mini (snapshot 2024-07-18)", "model_id": "gpt-4o-mini-2024-07-18",
                       "pinning": "PINNED", "context_window_tokens": 128000, "max_output_tokens": 16384,
                       "context_bound": "LOCAL_TOKENIZER", "settings": {"tokenizer": BYTE_BOUND}},
             "parameters": {"temperature": 0.0, "seed": 7, "max_tokens": 4000, "response_format": "json_object"}},
            {"preset_id": "self_hosted", "label": "Self-hosted OpenAI-compatible server",
             "provider": {"label": "Self-hosted", "family_id": self.family_id, "endpoint": "http://127.0.0.1:8000",
                          "endpoint_class": "SELF_HOSTED", "auth_scheme": "NONE",
                          "settings": {"chat_path": "/v1/chat/completions", "models_path": "/v1/models"}},
             "egress_host": "127.0.0.1:8000", "model": None, "parameters": {}},
        )
