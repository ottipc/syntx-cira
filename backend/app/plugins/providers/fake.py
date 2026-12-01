"""Provider family `fake` (S₁.1 v1.1 06.2): deterministic stand-in for CI and tests. No network, ever — its transport
runs in-process and simulates every wire outcome the call protocol distinguishes (v1.1 13.5).

Recording and replay: every generated answer is recorded under (recording set, recording key); the behaviour
`replay` answers only from recordings (in memory, optionally a directory `CIRA_FAKE_RECORDINGS`). The recording key
covers model id and messages but not the provider family or sampling parameters, so a run captured from a real
provider (exported with `export_recordings`) replays offline under `fake` with the same model id (P5, S1T-LIVE-01).
`echo_valid` answers with a contract-valid direction document built only from the engine input it received
(observed values as SOURCE_OBSERVATION, everything else UNDETERMINED) — it computes nothing about the system.
"""

from __future__ import annotations

import json
import math
import os
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import Field

from ...contracts.ai import (LevelState, ModelConfig, ParameterSet, ProbeResult, ProviderCapabilities,
                             ProviderConfig)
from ...contracts.f05_live import ModelRequest
from ...contracts.s1_common import Tri, ui
from ...core.canon_s1 import domain_hash
from ...core.hashing import sha256_hex
from ..base import (FormModel, ProviderError, ProviderResponse, Transport, TransportFailure, WireRequest,
                    WireResponse, check_form)
from ._chat import chat_wire, parse_chat

Behaviour = Literal["replay", "echo_valid", "invalid_output", "evidence_invalid", "merged_output", "length",
                    "refuse", "rate_limited_once", "server_error", "auth_failed", "connect_error", "timeout",
                    "send_unknown", "body_too_large", "unreported_model"]


class Settings(FormModel):
    recording_set: Annotated[str, Field(pattern=r"^[a-z0-9_\-]{1,64}$", json_schema_extra=ui(1, "text"))] = "default"


class ModelSettings(FormModel):
    behaviour: Annotated[Behaviour, Field(json_schema_extra=ui(1, "select"))] = "replay"


class Parameters(FormModel):
    seed: Annotated[int | None, Field(ge=0, json_schema_extra=ui(1, "number"))] = None
    max_tokens: Annotated[int | None, Field(ge=1, json_schema_extra=ui(2, "number"))] = None


def recording_key(request: ModelRequest) -> str:
    """Model id + messages; neither family nor parameters (replay ignores sampling, it returns the captured text)."""
    return domain_hash("recording", "1", {"model_id": request.model_id,
                                          "messages": [m.model_dump(mode="json") for m in request.messages]})


def write_recording(directory: Path, rset: str, key: str, text: str, source: dict[str, Any] | None = None) -> Path:
    p = directory / rset / f"{key.split(':')[-1]}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"request_hash": key, "text": text, "source": source or {}}, ensure_ascii=False),
                 encoding="utf-8")
    return p


def _tokens(n_bytes: int) -> int:
    return math.ceil(n_bytes / 4)


def echo_document(eip: dict[str, Any]) -> dict[str, Any]:
    """A contract-valid direction document derived only from the received engine input."""
    known: dict[str, tuple[int, str, str]] = {}
    for ctx in eip.get("contexts", []):
        for o in ctx.get("observations", []):
            if o.get("status") == "KNOWN":
                prev = known.get(o["attribute_ref"])
                if prev is None or o["tick"] >= prev[0]:
                    known[o["attribute_ref"]] = (o["tick"], o["observation_id"], o["value"])
    values = []
    for n in eip.get("topology", {}).get("nodes", []):
        for a in n.get("attributes", []):
            aid = a["attribute_id"]
            if a.get("applicability") == "NOT_APPLICABLE":
                values.append({"attribute_ref": aid, "status": "NOT_APPLICABLE"})
            elif aid in known:
                _, oid, val = known[aid]
                values.append({"attribute_ref": aid, "status": "DETERMINED", "value": val,
                               "epistemic_class": "SOURCE_OBSERVATION", "derived_from": [oid]})
            else:
                values.append({"attribute_ref": aid, "status": "UNDETERMINED"})
    doc: dict[str, Any] = {
        "document_version": "cira.direction_result/1.0.0", "direction": eip["direction"],
        "output": {"values": sorted(values, key=lambda v: v["attribute_ref"])},
        "trace": [{"step_id": "step:echo:1", "step_seq": 1, "epistemic_class": "SOURCE_OBSERVATION",
                   "input_refs": sorted(oid for _, oid, _ in known.values())}],
        "termination": {"reason": "ENGINE_REPORTED_STOP", "steps_executed": 1, "last_step_seq": 1}}
    if eip["direction"] == "INVERSE":
        doc["target_assessment"] = [{"goal_id": g["goal_id"], "status": "UNDETERMINED"}
                                    for g in eip.get("target", {}).get("goals", [])]
    return doc


def _eip_of(body: dict[str, Any]) -> dict[str, Any]:
    for m in body.get("messages", []):
        if m.get("role") == "user":
            try:
                d = json.loads(m["content"])
            except (ValueError, TypeError):
                continue
            if isinstance(d, dict) and d.get("eip_version") == "eip/1":
                return d
    raise ValueError("no engine input in the request")


def _chat(model: str | None, content: str | None, finish: str, u_in: int, refusal: str | None = None) -> bytes:
    msg: dict[str, Any] = {"role": "assistant", "content": content}
    if refusal is not None:
        msg["refusal"] = refusal
    d: dict[str, Any] = {"object": "chat.completion", "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                         "usage": {"prompt_tokens": u_in,
                                   "completion_tokens": _tokens(len((content or refusal or "").encode()))}}
    if model is not None:
        d["model"] = model
    return json.dumps(d).encode("utf-8")


class FakeTransport:
    """In-process transport: the only code path that answers `fake` requests."""

    def __init__(self, fake: "Fake") -> None:
        self.fake = fake

    def send(self, wire: WireRequest, timeout_s: float, max_bytes: int,
             on_status: Callable[[int], None]) -> WireResponse | TransportFailure:
        h = dict(wire.headers)
        behaviour, rset = h.get("x-fake-behaviour", "replay"), h.get("x-fake-recording-set", "default")
        body = json.loads(wire.body.decode("utf-8"))
        model = body.get("model")
        rh = self.fake.request_hash_of(wire.body)
        u_in = _tokens(sum(len(m["content"].encode()) for m in body.get("messages", [])))
        if behaviour == "connect_error":
            return TransportFailure("BEFORE_CONNECT", "CONNECT")
        if behaviour == "timeout":
            return TransportFailure("AFTER_CONNECT", "TIMEOUT")
        if behaviour == "send_unknown":
            return TransportFailure("AFTER_CONNECT", "RESET")

        def respond(status: int, payload: bytes, headers: tuple[tuple[str, str], ...] = ()) -> WireResponse:
            on_status(status)
            return WireResponse(status, (("content-type", "application/json"),) + headers, payload)

        if behaviour == "server_error":
            return respond(500, b'{"error":{"message":"internal"}}')
        if behaviour == "auth_failed":
            return respond(401, b'{"error":{"message":"invalid key"}}')
        if behaviour == "rate_limited_once" and self.fake.first_time(rh):
            return respond(429, b'{"error":{"code":"rate_limit_exceeded"}}')
        if behaviour == "refuse":
            return respond(200, _chat(model, None, "content_filter", u_in, refusal="I cannot help with that."))
        if behaviour == "replay":
            text = self.fake.recorded(rset, rh)
            if text is None:
                return respond(404, b'{"error":{"message":"no recording for this request"}}')
            return respond(200, _chat(model, text, "stop", u_in))
        try:
            eip = _eip_of(body)
        except ValueError:
            return respond(400, b'{"error":{"message":"no engine input"}}')
        doc = echo_document(eip)
        finish = "stop"
        if behaviour == "invalid_output":
            text = "The system looks stable to me."
        else:
            if behaviour == "evidence_invalid":
                for v in doc["output"]["values"]:
                    if v["status"] == "DETERMINED":
                        v["derived_from"] = ["obs:not_in_the_input"]
                        break
            if behaviour == "merged_output" and eip["direction"] == "INVERSE":
                doc["merged"] = doc["output"]
            if behaviour == "length":
                finish = "length"
            text = json.dumps(doc, ensure_ascii=False, sort_keys=True)
        self.fake.record(rset, rh, text)
        payload = _chat(None if behaviour == "unreported_model" else model, text, finish, u_in)
        if behaviour == "body_too_large" or len(payload) > max_bytes:
            on_status(200)
            return TransportFailure("AFTER_STATUS", "TOO_LARGE",
                                    WireResponse(200, (("content-type", "application/json"),), payload[:max_bytes]))
        return respond(200, payload)


class Fake:
    family_id = "fake"
    version = "1.0.0"
    label = "Test provider (no network)"
    config_model: type[FormModel] = Settings
    model_model: type[FormModel] = ModelSettings
    parameter_model: type[FormModel] = Parameters

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._recordings: dict[tuple[str, str], str] = {}
        self._body_to_hash: dict[str, str] = {}
        self._seen: set[str] = set()
        rd = os.environ.get("CIRA_FAKE_RECORDINGS")
        self._dir = Path(rd) if rd else None

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(supports_seed=Tri.YES, reports_resolved_model=Tri.YES,
                                    stateless_by_contract=Tri.YES, json_mode=Tri.YES,
                                    declares_context_window=Tri.YES)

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
        return tuple(errs)

    def probe(self, provider: ProviderConfig, secret: str | None, timeout_s: float) -> ProbeResult:
        return ProbeResult(state=LevelState.READY, models=("fake-model-1",))

    # ---- call path (P3) ---------------------------------------------------------------------------------
    def to_wire(self, request: ModelRequest, provider: ProviderConfig, model: ModelConfig) -> WireRequest:
        s = Settings.model_validate_json(json.dumps(provider.settings))
        ms = ModelSettings.model_validate_json(json.dumps(model.settings))
        wire = chat_wire("fake://in-process/chat", request,
                         {"x-fake-behaviour": ms.behaviour, "x-fake-recording-set": s.recording_set})
        rh = recording_key(request)
        with self._lock:
            self._body_to_hash[sha256_hex(wire.body)] = rh
        return wire

    def from_wire(self, response: WireResponse) -> ProviderResponse | ProviderError:
        return parse_chat(response)

    def count_tokens_locally(self, request: ModelRequest, model: ModelConfig) -> int | None:
        """The fake's declared tokenizer: one token per started 4 bytes of message content."""
        return _tokens(sum(len(m.content.encode("utf-8")) for m in request.messages))

    def attests_pinned(self, provider: ProviderConfig, model: ModelConfig, reported_model_id: str) -> bool:
        return reported_model_id == model.model_id

    def output_bound(self, model: ModelConfig, params: ParameterSet) -> int | None:
        mt = params.values.get("max_tokens")
        if isinstance(mt, int) and not isinstance(mt, bool):
            return mt
        return model.max_output_tokens if isinstance(model.max_output_tokens, int) else None

    def presets(self) -> tuple[dict[str, Any], ...]:
        return ({"preset_id": "fake_echo", "label": "Test provider (echo, no network)",
                 "provider": {"label": "fake", "family_id": self.family_id, "endpoint": "http://fake.local",
                              "endpoint_class": "SELF_HOSTED", "auth_scheme": "NONE", "settings": {}},
                 "egress_host": None,
                 "model": {"label": "fake echo", "model_id": "fake-model-1", "pinning": "PINNED",
                           "context_window_tokens": 200000, "max_output_tokens": 4000,
                           "context_bound": "LOCAL_TOKENIZER", "settings": {"behaviour": "echo_valid"}},
                 "parameters": {"seed": 1}},)

    def transport(self) -> Transport | None:
        return FakeTransport(self)

    # ---- recordings -----------------------------------------------------------------------------------
    def request_hash_of(self, body: bytes) -> str:
        with self._lock:
            return self._body_to_hash.get(sha256_hex(body), "sha256:" + sha256_hex(body))

    def first_time(self, request_hash: str) -> bool:
        with self._lock:
            if request_hash in self._seen:
                return False
            self._seen.add(request_hash)
            return True

    def _path(self, rset: str, request_hash: str) -> Path | None:
        return None if self._dir is None else self._dir / rset / f"{request_hash.split(':')[-1]}.json"

    def record(self, rset: str, request_hash: str, text: str) -> None:
        with self._lock:
            self._recordings[(rset, request_hash)] = text
        if self._dir is not None:
            write_recording(self._dir, rset, request_hash, text)

    def recorded(self, rset: str, request_hash: str) -> str | None:
        with self._lock:
            hit = self._recordings.get((rset, request_hash))
        if hit is not None:
            return hit
        p = self._path(rset, request_hash)
        if p is not None and p.exists():
            return str(json.loads(p.read_text(encoding="utf-8"))["text"])
        return None
