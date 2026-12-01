"""F06 companions of an evaluation (S₁.1 v1.1 10.6–10.8a). Pure functions; the metric kernel stays blob-identical.

Metric keys and points are read from the S₀ EvaluationReport exactly as stored. M10 is ELIGIBLE only under 10.8;
otherwise m10.py has still computed its value unchanged and the point is shown as LEGACY_ARITHMETIC_RESULT with the
reasons. R-dependent metrics with planned but missing inputs are not eligible either (failures only count where they
hit a selected slot, 10.7). Comparison keys are the aggregated series (POOLED, TIME_MEAN_EXPLICIT).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from ..contracts.common import Rational, StageName
from ..contracts.f05 import SweepDirection
from ..contracts.eligibility import (EligibilityStatus, MeasurementEligibility, MetricCoverageRecord,
                                     MetricInputSelection, MetricKey, MetricPoint, StabilityEvidence)
from ..contracts.events import SlotKey
from ..contracts.f05_live import ModelEvidence
from ..contracts.f06 import Aggregation, EvaluationReport, MetricResult, MetricStatus, UndefinedReason
from ..contracts.s1_common import ContentRef
from .aggregation import series_key

R_RELATIONS = frozenset({"R", "A_R", "ANNOTATION_R", "R1_R2"})
COMPARED = (Aggregation.POOLED, Aggregation.TIME_MEAN_EXPLICIT)


@dataclass(frozen=True)
class StabilityFacts:
    """What the store says about attempts 0 and 1 at the planned stability tick (gathered by the composition root)."""

    tick: int
    adapter_kind: str
    recon_a0: bool
    recon_a1: bool
    bundle_a0: str | None
    bundle_a1: str | None
    target_a0: str | None
    target_a1: str | None
    binding_a0: tuple[str, ...] = ()
    binding_a1: tuple[str, ...] = ()
    evidence_a0: ModelEvidence | None = None
    evidence_a1: ModelEvidence | None = None
    preserved_copy: bool = False


@dataclass(frozen=True)
class CompanionInputs:
    report: EvaluationReport
    report_ref: ContentRef
    manifest_fingerprint: str
    planned_ticks: tuple[int, ...]
    hypothesis_policy: str
    weight_set_hash: str
    selection_rule: str
    experiment_id: str
    r_inputs: tuple[ContentRef, ...]              # selected reconstruction refs (attempt 0, planned ticks)
    ao_inputs: tuple[ContentRef, ...]             # selected states, records, bundles
    stab_inputs: tuple[ContentRef, ...]           # reconstructions (stability tick, attempts 0 and 1)
    missing_r: tuple[int, ...]                    # planned ticks without a reconstruction at attempt 0
    stability: StabilityFacts | None
    weights_note: dict[str, str] = field(default_factory=dict)


def key_of(r: MetricResult, i: CompanionInputs) -> MetricKey:
    mid, rel, subset, space = series_key(r)
    return MetricKey(metric_id=mid, relation=rel, subset=subset, series_key=space, aggregation=r.aggregation.value,
                     planned_ticks=",".join(str(t) for t in i.planned_ticks), hypothesis_policy=i.hypothesis_policy,
                     weight_set_hash=i.weight_set_hash, selection_rule=i.selection_rule)


def _rat(x: Rational | None) -> Fraction | None:
    return None if x is None else Fraction(x.n, x.d)


def to_rational(f: Fraction) -> Rational:
    return Rational(n=f.numerator, d=f.denominator)


def point_of(r: MetricResult, key: MetricKey, elig: EligibilityStatus) -> MetricPoint:
    if r.status is MetricStatus.EVALUATED:
        num, den = _rat(r.numerator), _rat(r.denominator)
        assert num is not None and den is not None
        return MetricPoint(metric_key=key, state="EVALUATED", numerator=r.numerator, denominator=r.denominator,
                           value=to_rational(num / den), eligibility=elig)
    state = "ZERO_DENOMINATOR" if r.undefined_reason is UndefinedReason.ZERO_DENOMINATOR else "INPUT_MISSING"
    return MetricPoint(metric_key=key, state=state, numerator=r.numerator,  # type: ignore[arg-type]
                       denominator=r.denominator, eligibility=elig)


def stability_evidence(s: StabilityFacts) -> StabilityEvidence:
    same_bundle = s.bundle_a0 is not None and s.bundle_a0 == s.bundle_a1
    if s.adapter_kind == "LIVE":
        pair: bool | str = bool(s.binding_a0) and s.binding_a0 == s.binding_a1
        e0, e1 = s.evidence_a0, s.evidence_a1
        ok = (pair is True and e0 is not None and e1 is not None and e0.reported_model_id == e1.reported_model_id
              and e0.evidence_kind == e1.evidence_kind and e0.evidence_kind in ("PINNED_ATTESTED", "CLAIM_REPORTED"))
        claim = "INDEPENDENT_EXECUTION" if ok else "NONE"
    else:
        pair = "NOT_APPLICABLE"
        claim = {"FIXTURE": "STATIC_REPRODUCTION", "IMPORT": "PRESERVED_COPY"}.get(s.adapter_kind, "NONE")
    if s.preserved_copy:
        claim = "PRESERVED_COPY"
    return StabilityEvidence(tick=s.tick, repetition="PRESERVED_COPY" if s.preserved_copy else "RESWEEP_SAME_BUNDLE",
                             claim=claim, same_bundle=same_bundle, same_binding_pair=pair,  # type: ignore[arg-type]
                             model_evidence=(s.evidence_a0, s.evidence_a1))


def m10_status(r: MetricResult, s: StabilityFacts | None, ev: StabilityEvidence | None
               ) -> tuple[EligibilityStatus, tuple[str, ...]]:
    """10.8: EligibleM10 — otherwise the unchanged m10 value is a LEGACY_ARITHMETIC_RESULT."""
    if s is None or ev is None:
        return EligibilityStatus.NOT_APPLICABLE, ("no stability run planned",)
    if r.status is not MetricStatus.EVALUATED:
        return EligibilityStatus.UNDEFINED, (f"m10 undefined ({r.undefined_reason.value if r.undefined_reason else '?'};"
                                             " W(S_shared) = 0 or input missing)",)
    why: list[str] = []
    if not (s.recon_a0 and s.recon_a1):
        why.append("attempts 0 and 1 not both reconstructed")
    if not ev.same_bundle:
        why.append("attempts 0 and 1 did not read the same bundle")
    if s.target_a0 != s.target_a1:
        why.append("attempts 0 and 1 assessed different targets")
    if ev.repetition != "RESWEEP_SAME_BUNDLE":
        why.append("repetition is a preserved copy, not a resweep of the same bundle")
    if ev.claim in ("NONE", "PRESERVED_COPY"):
        why.append({"PRESERVED_COPY": "IMPORT without documented independent execution ⇒ PRESERVED_COPY",
                    "NONE": "no reproduction claim (LIVE: binding pair or model evidence does not hold)"}[ev.claim])
    if why:
        return EligibilityStatus.LEGACY_ARITHMETIC_RESULT, tuple(why)
    return EligibilityStatus.ELIGIBLE, (f"claim {ev.claim}",)


def coverage_mass(report: EvaluationReport, ticks: Sequence[int]) -> tuple[Fraction, Fraction, Fraction]:
    """Weighted reference mass split C + E + U over the planned ticks: observed · determined without observation ·
    neither (from the report's attribute membership)."""
    c = e = u = Fraction(0)
    for m in report.attribute_membership:
        if m.tick not in ticks or not m.in_d_ref:
            continue
        w = Fraction(m.weight.n, m.weight.d)
        if m.in_d_obs:
            c += w
        elif m.in_d_det:
            e += w
        else:
            u += w
    return c, e, u


def companions(i: CompanionInputs) -> tuple[MeasurementEligibility, StabilityEvidence | None, MetricCoverageRecord]:
    ev = stability_evidence(i.stability) if i.stability is not None else None
    exp = i.experiment_id
    F, I_ = SweepDirection.FORWARD, SweepDirection.INVERSE
    r_slots = tuple(SlotKey(experiment_id=exp, run_section="run:main", stage=st, tick=t, direction=d, attempt=0)
                    for t in i.planned_ticks for st, d in ((StageName.FORWARD, F), (StageName.INVERSE, I_)))
    missing_slots = tuple(k for k in r_slots if k.tick in i.missing_r)
    ao_slots = tuple(SlotKey(experiment_id=exp, run_section="run:main", stage=st)
                     for st in (StageName.EMULATION, StageName.OBSERVATION))
    entries: list[tuple[MetricKey, EligibilityStatus, tuple[str, ...]]] = []
    points: list[MetricPoint] = []
    selections: list[MetricInputSelection] = []
    for r in i.report.results:
        if r.aggregation not in COMPARED:
            continue
        key = key_of(r, i)
        if r.metric_id.value == "M10":
            st, why = m10_status(r, i.stability, ev)
            t = i.stability.tick if i.stability else None
            slots = tuple(SlotKey(experiment_id=exp, run_section="run:main",
                                  stage=StageName.STABILITY if a else (StageName.FORWARD if d is F else StageName.INVERSE),
                                  tick=t, direction=d, attempt=a)
                          for a in (0, 1) for d in (F, I_)) if t is not None else ()
            sel = MetricInputSelection(metric_key=key, planned_slots=slots, selected_inputs=i.stab_inputs,
                                       expected_missing=() if i.stability and i.stability.recon_a0
                                       and i.stability.recon_a1 else slots, rule=i.selection_rule)
        elif key.relation in R_RELATIONS:
            if r.status is not MetricStatus.EVALUATED:
                st, why = EligibilityStatus.UNDEFINED, (r.undefined_reason.value if r.undefined_reason else "UNDEFINED",)
            elif i.missing_r:
                st, why = EligibilityStatus.LEGACY_ARITHMETIC_RESULT, (
                    f"planned reconstructions missing at ticks {list(i.missing_r)}",)
            else:
                st, why = EligibilityStatus.ELIGIBLE, ()
            sel = MetricInputSelection(metric_key=key, planned_slots=r_slots, selected_inputs=i.r_inputs + i.ao_inputs,
                                       expected_missing=missing_slots, rule=i.selection_rule)
        else:
            st, why = ((EligibilityStatus.ELIGIBLE, ()) if r.status is MetricStatus.EVALUATED else
                       (EligibilityStatus.UNDEFINED, (r.undefined_reason.value if r.undefined_reason else "UNDEFINED",)))
            sel = MetricInputSelection(metric_key=key, planned_slots=ao_slots, selected_inputs=i.ao_inputs,
                                       expected_missing=(), rule=i.selection_rule)
        entries.append((key, st, why))
        points.append(point_of(r, key, st))
        selections.append(sel)
    mass = None
    m01 = next((p.metric_key for p in points if p.metric_key.metric_id == "M01"
                and p.metric_key.aggregation == Aggregation.POOLED.value), None)
    if m01 is not None and i.report.attribute_membership:
        c, e, u = coverage_mass(i.report, i.planned_ticks)
        mass = ((m01, to_rational(c), to_rational(e), to_rational(u)),)
    elig = MeasurementEligibility(evaluation=i.report_ref, manifest_fingerprint=i.manifest_fingerprint,
                                  entries=tuple(entries), selections=tuple(selections))
    cov = MetricCoverageRecord(evaluation=i.report_ref, points=tuple(points), reference_mass=mass)
    return elig, ev, cov
