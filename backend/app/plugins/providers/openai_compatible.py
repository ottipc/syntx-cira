"""Provider family `openai_compatible` (S₁.1 v1.1 06.2): every server that speaks the OpenAI chat-completions
interface — public APIs and self-hosted servers (vLLM, Ollama, LM Studio, …)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Annotated, Literal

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


class ModelSettings(FormModel):
    tokenizer: Annotated[Literal["none"], Field(json_schema_extra=ui(1, "select",
                                                                     help="local tokenizers follow with plug-ins"))] = \
        "none"


class Parameters(FormModel):
    """All optional and without defaults: a parameter that is not set is not sent."""

    temperature: Annotated[float | None, Field(ge=0, le=2, json_schema_extra=ui(1, "number"))] = None
    top_p: Annotated[float | None, Field(gt=0, le=1, json_schema_extra=ui(2, "number"))] = None
    max_tokens: Annotated[int | None, Field(ge=1, le=1_000_000, json_schema_extra=ui(3, "number"))] = None
    seed: Annotated[int | None, Field(ge=0, le=2**31 - 1, json_schema_extra=ui(4, "number"))] = None
    presence_penalty: Annotated[float | None, Field(ge=-2, le=2, json_schema_extra=ui(5, "number"))] = None
    frequency_penalty: Annotated[float | None, Field(ge=-2, le=2, json_schema_extra=ui(6, "number"))] = None
    stop: Annotated[list[Annotated[str, Field(min_length=1, max_length=64)]] | None,
                    Field(max_length=4, json_schema_extra=ui(7, "list"))] = None
    response_format: Annotated[Literal["text", "json_object"] | None, Field(json_schema_extra=ui(8, "select"))] = None


class OpenAICompatible:
    family_id = "openai_compatible"
    version = "1.0.0"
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
            mt = params.values.get("max_tokens")
            if model is not None and isinstance(mt, int) and isinstance(model.max_output_tokens, int) \
                    and mt > model.max_output_tokens:
                errs.append(f"max_tokens {mt} > model max_output_tokens {model.max_output_tokens}")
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
            reason = "credential rejected" if e.code in (401, 403) else f"HTTP {e.code}"
            return ProbeResult(state=LevelState.NOT_READY, reasons=(reason,))
        except (urllib.error.URLError, TimeoutError, OSError):
            return ProbeResult(state=LevelState.NOT_READY, reasons=("endpoint unreachable",))
        except ValueError:
            return ProbeResult(state=LevelState.UNKNOWN, reasons=("model list is not JSON",))
        ids = tuple(sorted(str(m.get("id")) for m in body.get("data", []) if isinstance(m, dict) and m.get("id")))
        return ProbeResult(state=LevelState.READY, models=ids[:500])

    # ---- call path (P3) -------------------------------------------------------------------------------------
    def to_wire(self, request: ModelRequest, provider: ProviderConfig, model: ModelConfig) -> WireRequest:
        """Authorization headers are added by F08 right before the send; they never pass through a plugin."""
        s = Settings.model_validate_json(json.dumps(provider.settings))
        return chat_wire(provider.endpoint.rstrip("/") + s.chat_path, request, dict(s.extra_headers))

    def from_wire(self, response: WireResponse) -> ProviderResponse | ProviderError:
        return parse_chat(response)

    def count_tokens_locally(self, request: ModelRequest, model: ModelConfig) -> int | None:
        return None  # no local tokenizer yet ⇒ CONTEXT_UNVERIFIED, no send (v1.1 08.6); tokenizer plug-ins in P5

    def attests_pinned(self, model: ModelConfig, reported_model_id: str) -> bool:
        return False  # the interface binds no reported string to a revision ⇒ CLAIM_REPORTED at most (07.5)

    def transport(self) -> Transport | None:
        return None  # HTTP transport of F08
