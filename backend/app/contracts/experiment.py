"""F09 EXPERIMENT CONFIGURATION contracts (v1.1 10.1). P3 brings the single experiment configuration needed to start
a LIVE run; series, manifests, comparison and statistics follow in P4.

Imports only contracts.common, s1_common and f03 (MetricConfig is the S₀ contract)."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, model_validator

from .common import ContentHash, Frozen, Tick
from .f03 import MetricConfig
from .s1_common import ContentRef, Label, ui


class ExperimentConfig(Frozen):
    """Type experiment_config (writer F09, key `xcfg:<hex>`). `config_hash` = H₁('experiment_config', everything
    except label and the snapshot locator)."""

    label: Label
    snapshot: ContentRef
    adapter: Literal["FIXTURE", "IMPORT", "LIVE"]
    forward_binding: ContentHash | None = None
    inverse_binding: ContentHash | None = None
    reference_mode: Literal["EMULATED"] = "EMULATED"
    sweep_ticks: tuple[Tick, ...] | Literal["ALL"]
    stability_tick: Tick | Literal["DISABLED"]
    metric_config: MetricConfig
    config_hash: ContentHash

    @model_validator(mode="after")
    def _bindings(self) -> "ExperimentConfig":
        if self.adapter == "LIVE":
            if self.forward_binding is None or self.inverse_binding is None:
                raise ValueError("LIVE needs forward_binding and inverse_binding")
            if self.forward_binding != self.inverse_binding:
                raise ValueError("forward_binding and inverse_binding must be equal in v1.1 (10.3)")
        elif self.forward_binding is not None or self.inverse_binding is not None:
            raise ValueError("bindings only for adapter LIVE")
        if isinstance(self.sweep_ticks, tuple) and (not self.sweep_ticks or
                                                    list(self.sweep_ticks) != sorted(set(self.sweep_ticks))):
            raise ValueError("sweep_ticks must be a non-empty, strictly ascending list or ALL")
        return self


class ExperimentConfigInput(Frozen):
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    snapshot: Annotated[ContentHash, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="snapshot"))]
    adapter: Annotated[Literal["FIXTURE", "IMPORT", "LIVE"], Field(json_schema_extra=ui(3, "select"))]
    binding: Annotated[ContentHash | None, Field(json_schema_extra=ui(4, "ref-picker", ref_kind="binding",
                                                                     help="LIVE only; both directions"))] = None
    sweep_ticks: Annotated[list[Tick] | Literal["ALL"], Field(json_schema_extra=ui(5, "list"))] = "ALL"
    stability_tick: Annotated[Tick | Literal["DISABLED"], Field(json_schema_extra=ui(6, "number",
                                                                                 help="fixed in advance"))] = \
        "DISABLED"


class StartInput(Frozen):
    config: Annotated[ContentHash, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="experiment_config"))]
    approval: Annotated[str | None, Field(pattern=r"^runappr:[a-z0-9]{1,64}$",
                                          json_schema_extra=ui(2, "ref-picker", ref_kind="approval",
                                                               help="required for LIVE"))] = None
