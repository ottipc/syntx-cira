"""F09 EXPERIMENT CONFIGURATION contracts (v1.1 10). P3: the single experiment configuration. P4: series (axes, cell
plan, groups), condition manifest and realization attestation, comparison evidence, replicate statistics, preflight
and run estimate (calls and tokens only — no money, v1.1 00.2).

Imports only contracts.common, s1_common, f03 (MetricConfig), f05, f05_live (ModelEvidence) and eligibility."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, Frozen, Rational, StableId, Text, Tick
from .eligibility import EligibilityStatus, MetricKey, MetricPoint
from .f03 import MetricConfig
from .f05 import SweepDirection
from .f05_live import ModelEvidence
from .s1_common import ContentRef, ExecTime, Label, SignedRational, VersionedId, ui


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
    theta_override: ContentRef | None = None  # P4: OBSERVATION_CONFIG revision replacing the snapshot's Θ (THETA cells)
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
    config: Annotated[ContentHash | None, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="experiment_config"))] \
        = None
    series: Annotated[VersionedId | None, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="series"))] = None
    approval: Annotated[str | None, Field(pattern=r"^runappr:[a-z0-9]{1,64}$",
                                          json_schema_extra=ui(3, "ref-picker", ref_kind="approval",
                                                               help="required for LIVE"))] = None

    @model_validator(mode="after")
    def _one(self) -> "StartInput":
        if (self.config is None) == (self.series is None):
            raise ValueError("exactly one of config or series")
        return self


# ---- P4: series (v1.1 10.2–10.4) ---------------------------------------------------------------------------------
class Axis(str, Enum):
    MODEL = "MODEL"
    PROFILE = "PROFILE"
    THETA = "THETA"
    REPLICATE = "REPLICATE"


IdentityClaim = Literal["EACH_SIDE_PLANNED_IDENTITY", "SAME_ACTUAL_IDENTITY", "DESCRIPTIVE"]


class AxisClaim(Frozen):
    """Versioned code constant (readable over the API): what an axis varies and what must stay fixed."""

    axis: Axis
    version: int
    varied_path: str
    fixed_paths: tuple[str, ...]
    identity_claim: IdentityClaim


# condition paths of a cell (projection used by `controlled`, 10.5)
PATHS: tuple[str, ...] = (
    "binding.plugin", "binding.provider", "binding.model", "binding.parameters", "binding.profile",
    "definitions.TOPOLOGY", "definitions.GOVERNANCE", "definitions.SCENARIO", "definitions.ANNOTATIONS",
    "definitions.OBSERVATION_CONFIG", "definitions.TARGET", "definitions.WEIGHT_SET",
    "plan.adapter", "plan.sweep_ticks", "plan.stability_tick", "plan.metric_config", "plan.reference_mode",
    "realized.actual_states", "realized.bundles", "replicate_index")


def _claim(axis: Axis, varied: tuple[str, ...], identity: IdentityClaim) -> AxisClaim:
    return AxisClaim(axis=axis, version=1, varied_path=varied[0],
                     fixed_paths=tuple(p for p in PATHS if p not in varied and p != "replicate_index"),
                     identity_claim=identity)


AXIS_CLAIMS: dict[Axis, AxisClaim] = {
    Axis.MODEL: _claim(Axis.MODEL, ("binding.model", "binding.provider", "binding.plugin"),
                       "EACH_SIDE_PLANNED_IDENTITY"),
    Axis.PROFILE: _claim(Axis.PROFILE, ("binding.profile",), "SAME_ACTUAL_IDENTITY"),
    Axis.THETA: _claim(Axis.THETA, ("definitions.OBSERVATION_CONFIG", "realized.bundles"), "SAME_ACTUAL_IDENTITY"),
    Axis.REPLICATE: _claim(Axis.REPLICATE, ("replicate_index",), "SAME_ACTUAL_IDENTITY"),
}
MAX_CELLS_PER_GROUP = 8
MAX_CELLS = 64


AxisValue = ContentRef | int


class SeriesDefinition(Frozen):
    """Type series_definition (writer F09, key `series:<id>:r<rev>`). Values: MODEL/PROFILE bindings, THETA
    OBSERVATION_CONFIG definition revisions, REPLICATE indices 0…replicates−1."""

    id: VersionedId
    label: Label
    base: ContentRef
    axes: tuple[tuple[Axis, tuple[AxisValue, ...]], ...]
    replicates: Annotated[int, Field(ge=1, le=64)] = 1
    schedule: Literal["SEQUENTIAL", "PARALLEL"] = "SEQUENTIAL"


class SeriesAxisInput(Frozen):
    axis: Annotated[Axis, Field(json_schema_extra=ui(1, "select"))]
    values: Annotated[list[Annotated[str, StringConstraints(pattern=r"^sha256:[0-9a-f]{64}$")] | VersionedId | int],
                      Field(min_length=1, max_length=MAX_CELLS,
                            json_schema_extra=ui(2, "list", help="MODEL/PROFILE: binding hashes · THETA: "
                                                                 "OBSERVATION_CONFIG revisions · REPLICATE: 0…n−1"))]


class SeriesInput(Frozen):
    id: Annotated[StableId | None, Field(json_schema_extra=ui(0, "text", "identity",
                                                             help="empty: new series; existing id: new revision"))] = None
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    base: Annotated[ContentHash, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="experiment_config"))]
    axes: Annotated[list[SeriesAxisInput], Field(min_length=1, max_length=4, json_schema_extra=ui(3, "list"))]
    schedule: Annotated[Literal["SEQUENTIAL", "PARALLEL"], Field(json_schema_extra=ui(4, "select"))] = "SEQUENTIAL"


class CellPlanEntry(Frozen):
    cell_key: StableId
    coordinates: tuple[tuple[Axis, str], ...]
    config_hash: ContentHash
    replicate_index: int


class CellGroup(Frozen):
    group_id: StableId
    axis: Axis
    cells: tuple[StableId, ...]


class CellPlan(Frozen):
    """Ordered cells and groups of one series revision; `cell_plan_hash` = H₁('cell_plan', cells) (10.4)."""

    cells: tuple[CellPlanEntry, ...]
    groups: tuple[CellGroup, ...]
    cell_plan_hash: ContentHash


CellState = Literal["PLANNED", "QUEUED", "RUNNING", "COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED",
                    "INTERRUPTED"]


class SeriesCellEvent(Frozen):
    """Type series_cell_event (writer F09, key `cell:<series>:<cell>:<seq>`)."""

    series: VersionedId
    cell_key: StableId
    seq: Annotated[int, Field(ge=0)]
    state: CellState
    experiment_id: StableId | None = None
    cell_plan_hash: ContentHash
    at: ExecTime


# ---- P4: condition evidence (v1.1 10.5) -----------------------------------------------------------------------
class ConditionManifest(Frozen):
    """Type condition_manifest (writer F09, readers F09/F06 only, never projected). Contains no binding."""

    config_hash_without_binding: ContentHash
    actual_state_hash_by_tick: tuple[tuple[Tick, ContentHash], ...]
    bundle_hash_by_tick: tuple[tuple[Tick, ContentHash | Literal["INPUT_MISSING", "CONTEXT_INCOMPLETE"]], ...]
    target_hash: ContentHash
    metric_config_hash: ContentHash
    weight_set_hash: ContentHash
    planned_stability_tick: Tick | Literal["DISABLED"]
    status: Literal["COMPLETE", "INCOMPLETE", "INVALID"]
    violations: tuple[Text, ...] = ()
    fingerprint: ContentHash


class RealizedSweep(Frozen):
    direction: SweepDirection
    tick: Tick
    attempt: int
    request_hash: ContentHash | None = None
    model_evidence: ModelEvidence | None = None
    outcome: str


class RealizationAttestation(Frozen):
    """Type realization_attestation (writer F09): what was actually executed, time-free."""

    fingerprint: ContentHash
    sweeps: tuple[RealizedSweep, ...]
    actual_stability_tick: Tick | Literal["NOT_REALIZED", "DISABLED"]


class ComparisonEvidence(Frozen):
    group_id: StableId
    left: StableId
    right: StableId
    axis_claim: tuple[Axis, int]
    controlled: Literal["MATCH", "MISMATCH", "UNVERIFIED"]
    identity: Literal["SUFFICIENT", "REPORTED_ONLY", "MISMATCH", "UNKNOWN"]
    left_point: MetricPoint
    right_point: MetricPoint
    state_comparison: Literal["COMPARABLE", "DESCRIPTIVE_ONLY", "NOT_COMPARABLE", "UNVERIFIED"]
    numeric_comparison: Literal["EVALUABLE", "NOT_EVALUABLE", "DESCRIPTIVE_ONLY", "NOT_COMPARABLE", "UNVERIFIED"]
    difference: SignedRational | None = None
    reasons: tuple[Text, ...] = ()

    @model_validator(mode="after")
    def _diff(self) -> "ComparisonEvidence":
        if (self.numeric_comparison == "EVALUABLE") != (self.difference is not None):
            raise ValueError("a difference exists exactly for EVALUABLE comparisons")
        return self


# ---- P4: replicate statistics and report (v1.1 10.6) ------------------------------------------------------------
class StatisticValue(Frozen):
    value: Rational | None = None
    status: Literal["DEFINED", "NO_EVALUABLE_REPLICATES", "INSUFFICIENT_REPLICATES"]

    @model_validator(mode="after")
    def _inv(self) -> "StatisticValue":
        if (self.status == "DEFINED") != (self.value is not None):
            raise ValueError("DEFINED ⇔ value ≠ null")
        return self


class ReplicateStatistics(Frozen):
    metric_key: MetricKey
    n: int
    planned: int
    mean: StatisticValue
    sample_variance: StatisticValue
    minimum: StatisticValue
    maximum: StatisticValue
    sd_display: str | None = None


class ComparisonGroup(Frozen):
    group_id: StableId
    axis: Axis
    cells: tuple[StableId, ...]
    evidence: tuple[ComparisonEvidence, ...]


class SeriesComparisonReport(Frozen):
    """Type series_comparison_report (writer F09, key `scmp:<series>:r<rev>`). No rank, no overall index."""

    series: ContentRef
    revision: int
    groups: tuple[ComparisonGroup, ...]
    replicate_statistics: tuple[tuple[StableId, tuple[ReplicateStatistics, ...]], ...]
    cell_counts: dict[str, int]


# ---- P4: preflight and estimate (v1.1 08.6, 10.9) — previews, never persisted, never a permit ------------------
class RunEstimate(Frozen):
    kind: Literal["BOUNDED", "PARTIAL_BOUND", "UNKNOWN"]
    planned_calls: int
    max_calls_with_retries: int
    input_tokens_upper: int | None = None
    output_tokens_upper: int | None = None
    notes: tuple[Text, ...] = ()


class PlannedGroup(Frozen):
    group_id: StableId
    axis: Axis
    cells: tuple[StableId, ...]
    size_ok: bool
    fixed_paths_equal: bool
    identity_upper_bound: Literal["COMPARABLE", "DESCRIPTIVE_ONLY"]
    problems: tuple[Text, ...] = ()


class PlannedComparability(Frozen):
    kind: Literal["PREVIEW"] = "PREVIEW"
    cell_plan_hash: ContentHash
    cells: int
    groups: tuple[PlannedGroup, ...]
    target_validity: tuple[tuple[str, Literal["VALID", "INVALID", "NOT_APPLICABLE"]], ...]
    structural_eligibility: tuple[tuple[str, EligibilityStatus, Text], ...]
    estimate: RunEstimate
    realization: Literal["UNVERIFIED"] = "UNVERIFIED"
    valid: bool
    problems: tuple[Text, ...] = ()
    send_permitted: Literal[False] = False


class EstimateInput(Frozen):
    config: Annotated[ContentHash | None, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="experiment_config"))] \
        = None
    series: Annotated[VersionedId | None, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="series"))] = None

    @model_validator(mode="after")
    def _one(self) -> "EstimateInput":
        if (self.config is None) == (self.series is None):
            raise ValueError("exactly one of config or series")
        return self
