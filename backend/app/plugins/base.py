"""Plugin protocol for provider families (S₁.1 v1.1 06.2).

A family brings three form models (provider settings, model settings, parameters). Their JSON schemas — with
`x-cira-ui` annotations — drive the UI forms; the same models validate on the server (INV-24). P1 covers
configuration, validation and the metadata probe; `to_wire`/`from_wire`/`count_tokens_locally` follow in P3.
"""

from __future__ import annotations

from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict

from ..contracts.ai import ModelConfig, ParameterSet, ProbeResult, ProviderCapabilities, ProviderConfig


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


def check_form(model: type[FormModel], values: dict[str, Any]) -> tuple[str, ...]:
    """Validate form values exactly like the JSON path the UI uses; returns human-readable problems."""
    import json

    from pydantic import ValidationError
    try:
        model.model_validate_json(json.dumps(values, ensure_ascii=False))
    except ValidationError as e:
        return tuple(f"{'.'.join(str(x) for x in err['loc']) or '$'}: {err['msg']}" for err in e.errors())
    return ()
