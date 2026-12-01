"""Provider family `fake` (S₁.1 v1.1 06.2): deterministic stand-in for CI and tests. No network, ever. Recording
and replay by request hash follow with the call path in P3."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from ...contracts.ai import (LevelState, ModelConfig, ParameterSet, ProbeResult, ProviderCapabilities,
                             ProviderConfig)
from ...contracts.s1_common import Tri, ui
from ..base import FormModel, check_form


class Settings(FormModel):
    recording_set: Annotated[str, Field(pattern=r"^[a-z0-9_\-]{1,64}$", json_schema_extra=ui(1, "text"))] = "default"


class ModelSettings(FormModel):
    behaviour: Annotated[Literal["replay", "echo_valid", "invalid_output", "refuse", "timeout"],
                         Field(json_schema_extra=ui(1, "select"))] = "replay"


class Parameters(FormModel):
    seed: Annotated[int | None, Field(ge=0, json_schema_extra=ui(1, "number"))] = None
    max_tokens: Annotated[int | None, Field(ge=1, json_schema_extra=ui(2, "number"))] = None


class Fake:
    family_id = "fake"
    version = "1.0.0"
    label = "Test provider (no network)"
    config_model: type[FormModel] = Settings
    model_model: type[FormModel] = ModelSettings
    parameter_model: type[FormModel] = Parameters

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
