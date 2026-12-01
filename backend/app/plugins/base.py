"""Plugin protocol for provider families (S₁.1 v1.1 06.2).

A family brings three form models (provider settings, model settings, parameters). Their JSON schemas — with
`x-cira-ui` annotations — drive the UI forms; the same models validate on the server (INV-24). P1 covers
configuration, validation and the metadata probe; P3 adds the call path: `to_wire`, `from_wire`,
`count_tokens_locally`, `attests_pinned` and an optional in-process `transport()` (the `fake` family never touches a
network). Wire types are plugin-internal and never persisted (v1.1 08.4).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict

from ..contracts.ai import ModelConfig, ParameterSet, ProbeResult, ProviderCapabilities, ProviderConfig
from ..contracts.f05_live import ModelRequest


# ---- wire types (plugin-internal, not persisted) -------------------------------------------------------------
@dataclass(frozen=True)
class WireRequest:
    url: str
    headers: tuple[tuple[str, str], ...]
    body: bytes


@dataclass(frozen=True)
class WireResponse:
    status: int
    headers: tuple[tuple[str, str], ...]
    body: bytes


@dataclass(frozen=True)
class TransportFailure:
    """Where a transport attempt ended without a complete response (v1.1 13.5):
    BEFORE_CONNECT ⇒ nothing sent · AFTER_CONNECT ⇒ sent, no status line · AFTER_STATUS ⇒ status seen, body lost."""

    stage: Literal["BEFORE_CONNECT", "AFTER_CONNECT", "AFTER_STATUS"]
    kind: Literal["CONNECT", "TIMEOUT", "RESET", "TOO_LARGE", "READ"]
    partial: WireResponse | None = None


class Transport(Protocol):
    def send(self, wire: WireRequest, timeout_s: float, max_bytes: int,
             on_status: Callable[[int], None]) -> WireResponse | TransportFailure: ...


@dataclass(frozen=True)
class ProviderResponse:
    text: str
    finish: Literal["STOP", "LENGTH", "CONTENT_FILTER", "UNKNOWN"]
    reported_model_id: str | None
    usage_in: int | None
    usage_out: int | None


@dataclass(frozen=True)
class ProviderError:
    kind: Literal["RATE_LIMITED", "AUTH_FAILED", "QUOTA_EXHAUSTED", "PROVIDER_ERROR"]
    retryable_unprocessed: bool  # the provider says the request was not processed (429 before processing, 503)
    message: str = ""


class FormModel(BaseModel):
    """Base of plugin form models: unknown keys rejected, no coercion of strings into numbers."""

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class ProviderPlugin(Protocol):
    family_id: str
    version: str
    label: str
    config_model: type[FormModel]
    model_model: type[FormModel]
    parameter_model: type[FormModel]

    def capabilities(self) -> ProviderCapabilities: ...

    def validate(self, provider: ProviderConfig, model: ModelConfig | None, params: ParameterSet | None
                 ) -> tuple[str, ...]: ...

    def probe(self, provider: ProviderConfig, secret: str | None, timeout_s: float) -> ProbeResult: ...

    def to_wire(self, request: ModelRequest, provider: ProviderConfig, model: ModelConfig) -> WireRequest: ...

    def from_wire(self, response: WireResponse) -> ProviderResponse | ProviderError: ...

    def count_tokens_locally(self, request: ModelRequest, model: ModelConfig) -> int | None: ...

    def attests_pinned(self, provider: ProviderConfig, model: ModelConfig, reported_model_id: str) -> bool: ...

    def output_bound(self, model: ModelConfig, params: ParameterSet) -> int | None: ...  # P5: family-specific names

    def presets(self) -> tuple[dict[str, Any], ...]: ...  # P5: form presets, data only

    def transport(self) -> Transport | None: ...


def check_form(model: type[FormModel], values: dict[str, Any]) -> tuple[str, ...]:
    """Validate form values exactly like the JSON path the UI uses; returns human-readable problems."""
    import json

    from pydantic import ValidationError
    try:
        model.model_validate_json(json.dumps(values, ensure_ascii=False))
    except ValidationError as e:
        return tuple(f"{'.'.join(str(x) for x in err['loc']) or '$'}: {err['msg']}" for err in e.errors())
    return ()
