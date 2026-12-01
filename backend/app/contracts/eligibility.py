"""F06 S₁ contracts (v1.1 10.6, 10.7, 10.8a): metric keys and points, input selection, M10 eligibility, stability
evidence, coverage. Companion artifacts only — `metrics/m01…m11.py` stay unchanged and are called exactly as before.

Imports only contracts.common, s1_common, events, f05 and f05_live."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import model_validator

from .common import ContentHash, Frozen, Rational, Text, Tick
from .events import SlotKey
from .f05_live import ModelEvidence
from .s1_common import ContentRef


class MetricKey(Frozen):
    """Identity of one metric series across experiments (10.6). Two points are comparable only under equal keys."""

    metric_id: str
    relation: str
    subset: str
    series_key: str  # S₀ aggregation.series_key incl. reference space (M04 per function)
    aggregation: str
    planned_ticks: str
    hypothesis_policy: str
    weight_set_hash: str | None = None
    selection_rule: str

    def key(self) -> str:
        return "|".join((self.metric_id, self.relation, self.subset, self.series_key, self.aggregation,
                         self.planned_ticks, self.hypothesis_policy, self.weight_set_hash or "-",
                         self.selection_rule))


class EligibilityStatus(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    LEGACY_ARITHMETIC_RESULT = "LEGACY_ARITHMETIC_RESULT"
    UNDEFINED = "UNDEFINED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class MetricPoint(Frozen):
    """State of one metric key in one experiment. ZERO_DENOMINATOR and INPUT_MISSING are distinct and never 0."""

    metric_key: MetricKey
    state: Literal["EVALUATED", "ZERO_DENOMINATOR", "INPUT_MISSING", "ABSENT"]
    numerator: Rational | None = None
    denominator: Rational | None = None
    value: Rational | None = None
    eligibility: EligibilityStatus

    @model_validator(mode="after")
    def _inv(self) -> "MetricPoint":
        if (self.state == "EVALUATED") != (self.value is not None):
            raise ValueError("EVALUATED ⇔ value ≠ null")
        if self.state == "EVALUATED" and (self.denominator is None or self.denominator.n == 0):
            raise ValueError("EVALUATED needs a denominator > 0")
        return self


class MetricInputSelection(Frozen):
    """Exactly these references go into report provenance and data origin (COR-09, 10.7)."""

    metric_key: MetricKey
    planned_slots: tuple[SlotKey, ...]
    selected_inputs: tuple[ContentRef, ...]
    expected_missing: tuple[SlotKey, ...]
    rule: Text


class MeasurementEligibility(Frozen):
    """Type measurement_eligibility (writer F06)."""

    evaluation: ContentRef
    manifest_fingerprint: ContentHash
    entries: tuple[tuple[MetricKey, EligibilityStatus, tuple[str, ...]], ...]
    selections: tuple[MetricInputSelection, ...]


class StabilityEvidence(Frozen):
    """Type stability_evidence (writer F06): what the second run at the stability tick actually was."""

    tick: Tick
    attempts: tuple[int, int] = (0, 1)
    repetition: Literal["RESWEEP_SAME_BUNDLE", "PRESERVED_COPY"]
    claim: Literal["STATIC_REPRODUCTION", "INDEPENDENT_EXECUTION", "PRESERVED_COPY", "NONE"]
    same_bundle: bool
    same_binding_pair: bool | Literal["NOT_APPLICABLE"]
    model_evidence: tuple[ModelEvidence | None, ModelEvidence | None]


class MetricCoverageRecord(Frozen):
    """Type metric_coverage_record (writer F06): state per metric key; the weighted reference mass split C + E + U per
    tick-free key (covered = observed ∩ determined, determined only, undetermined) where the report carries the
    attribute membership, else null."""

    evaluation: ContentRef
    points: tuple[MetricPoint, ...]
    reference_mass: tuple[tuple[MetricKey, Rational, Rational, Rational], ...] | None = None
