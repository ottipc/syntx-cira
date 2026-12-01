"""Comparison of series cells and replicate statistics (S₁.1 v1.1 10.5, 10.6). Writer F09.

`assess` judges exactly two cells under one metric key and one axis claim — it never infers a third pair (no
transitivity). State comparison and numeric contrast are kept apart: a difference exists only for EVALUABLE pairs.
ZERO_DENOMINATOR and INPUT_MISSING are distinct and never 0. No rank, no overall index. Statistics are exact
fractions over the evaluable replicates; failed replicates are counted, never imputed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any

from ..contracts.common import FieldId, Rational
from ..contracts.data import DefinitionKind as K
from ..contracts.eligibility import EligibilityStatus, MetricCoverageRecord, MetricKey, MetricPoint
from ..contracts.experiment import (AXIS_CLAIMS, Axis, AxisClaim, CellPlan, ComparisonEvidence, ComparisonGroup,
                                    ConditionManifest, ExperimentConfig, RealizationAttestation, ReplicateStatistics,
                                    SeriesComparisonReport, SeriesDefinition, StatisticValue)
from ..contracts.f05_live import ModelEvidence
from ..contracts.s1_common import SignedRational, VersionedId
from ..core.canon_s1 import domain_hash
from ..store import ArtifactStore, FieldReader, FieldWriter
from .config import ConfigService
from .evidence import EvidenceService
from .series import SeriesService


@dataclass
class CellView:
    cell_key: str
    projection: dict[str, str]
    manifest_status: str  # COMPLETE / INCOMPLETE / INVALID / NOT_RUN
    evidence: list[ModelEvidence | None] = field(default_factory=list)
    points: dict[str, MetricPoint] = field(default_factory=dict)


def _rat(f: Fraction) -> Rational:
    return Rational(n=f.numerator, d=f.denominator)


def _frac(r: Rational | None) -> Fraction:
    assert r is not None
    return Fraction(r.n, r.d)


def signed(f: Fraction) -> SignedRational:
    return SignedRational(sign=0 if f == 0 else (1 if f > 0 else -1), magnitude=_rat(abs(f)))


def absent(key: MetricKey) -> MetricPoint:
    return MetricPoint(metric_key=key, state="ABSENT", eligibility=EligibilityStatus.NOT_APPLICABLE)


def _side(c: CellView) -> tuple[str, set[str], bool]:
    """(kind, reported ids, reported = requested on every sweep) of one cell's realised model evidence."""
    evs = c.evidence
    if not evs or any(e is None or e.evidence_kind == "NOT_REPORTED" for e in evs):
        return "UNKNOWN", set(), False
    kinds = {e.evidence_kind for e in evs if e is not None}
    reported = {e.reported_model_id for e in evs if e is not None}
    planned = all(e.reported_model_id == e.requested_model_id for e in evs if e is not None)
    if kinds <= {"PINNED_ATTESTED"}:
        return "PINNED", reported, planned
    if kinds <= {"FIXTURE_STATIC"}:
        return "STATIC", reported, True
    return "CLAIM", reported, planned


def identity(x: CellView, y: CellView, claim: AxisClaim) -> str:
    if claim.identity_claim == "DESCRIPTIVE":
        return "UNKNOWN"
    (kx, rx, px), (ky, ry, py) = _side(x), _side(y)
    if "UNKNOWN" in (kx, ky):
        return "UNKNOWN"
    if claim.identity_claim == "EACH_SIDE_PLANNED_IDENTITY":
        if not (px and py) or len(rx) != 1 or len(ry) != 1:
            return "MISMATCH"
    elif rx != ry or len(rx) != 1:  # SAME_ACTUAL_IDENTITY
        return "MISMATCH"
    return "SUFFICIENT" if {kx, ky} <= {"PINNED", "STATIC"} else "REPORTED_ONLY"


def assess(x: CellView, y: CellView, key: MetricKey, claim: AxisClaim, group_id: str) -> ComparisonEvidence:
    lp, rp = x.points.get(key.key(), absent(key)), y.points.get(key.key(), absent(key))
    reasons: list[str] = []
    if x.manifest_status != "COMPLETE" or y.manifest_status != "COMPLETE":
        controlled = "UNVERIFIED"
        reasons.append(f"manifest {x.manifest_status} / {y.manifest_status}: equal hashes of incomplete manifests are "
                       f"no evidence")
    else:
        diff = [p for p in claim.fixed_paths if x.projection.get(p) != y.projection.get(p)]
        controlled = "MISMATCH" if diff else "MATCH"
        reasons += [f"fixed path differs: {p}" for p in diff]
    ident = identity(x, y, claim)
    if controlled == "MISMATCH" or lp.metric_key != rp.metric_key:
        state = "NOT_COMPARABLE"
    elif controlled == "UNVERIFIED":
        state = "UNVERIFIED"
    elif (claim.identity_claim != "DESCRIPTIVE" and ident != "SUFFICIENT") or \
            lp.state in ("INPUT_MISSING", "ABSENT") or rp.state in ("INPUT_MISSING", "ABSENT"):
        state = "DESCRIPTIVE_ONLY"
        if ident != "SUFFICIENT":
            reasons.append(f"identity {ident} under claim {claim.identity_claim}")
        for side, p in (("left", lp), ("right", rp)):
            if p.state in ("INPUT_MISSING", "ABSENT"):
                reasons.append(f"{side} point {p.state}")
    else:
        state = "COMPARABLE"
    numeric: str
    difference = None
    if state == "COMPARABLE":
        if lp.state == "EVALUATED" and rp.state == "EVALUATED" and \
                lp.eligibility is EligibilityStatus.ELIGIBLE and rp.eligibility is EligibilityStatus.ELIGIBLE:
            numeric = "EVALUABLE"
            difference = signed(_frac(rp.value) - _frac(lp.value))
        else:
            numeric = "NOT_EVALUABLE"
            reasons += [f"{s} point {p.state}/{p.eligibility.value}" for s, p in (("left", lp), ("right", rp))
                        if p.state != "EVALUATED" or p.eligibility is not EligibilityStatus.ELIGIBLE]
    else:
        numeric = state
    return ComparisonEvidence(group_id=group_id, left=x.cell_key, right=y.cell_key,
                              axis_claim=(claim.axis, claim.version), controlled=controlled,  # type: ignore[arg-type]
                              identity=ident, left_point=lp, right_point=rp,  # type: ignore[arg-type]
                              state_comparison=state, numeric_comparison=numeric,  # type: ignore[arg-type]
                              difference=difference, reasons=tuple(dict.fromkeys(reasons)))


def statistic(values: Sequence[Fraction], planned: int, key: MetricKey) -> ReplicateStatistics:
    n = len(values)
    none = StatisticValue(status="NO_EVALUABLE_REPLICATES")
    if n == 0:
        return ReplicateStatistics(metric_key=key, n=0, planned=planned, mean=none, sample_variance=none,
                                   minimum=none, maximum=none)
    mean = sum(values, Fraction(0)) / n
    if n >= 2:
        var = sum(((v - mean) ** 2 for v in values), Fraction(0)) / (n - 1)
        var_v = StatisticValue(value=_rat(var), status="DEFINED")
        sd = f"{math.sqrt(float(var)):.4f}"
    else:
        var_v, sd = StatisticValue(status="INSUFFICIENT_REPLICATES"), None
    return ReplicateStatistics(metric_key=key, n=n, planned=planned, mean=StatisticValue(value=_rat(mean), status="DEFINED"),
                               sample_variance=var_v, minimum=StatisticValue(value=_rat(min(values)), status="DEFINED"),
                               maximum=StatisticValue(value=_rat(max(values)), status="DEFINED"), sd_display=sd)


class ComparisonService:
    def __init__(self, store: ArtifactStore, configs: ConfigService, series: SeriesService,
                 evidence: EvidenceService) -> None:
        self.store, self.configs, self.series, self.evidence = store, configs, series, evidence
        self._r = FieldReader(store, FieldId.F09)

    # ---- projection of a cell's conditions ---------------------------------------------------------------
    def planned_projection(self, cfg: ExperimentConfig, replicate: int) -> dict[str, str]:
        p: dict[str, str] = {}
        if cfg.forward_binding is not None:
            b = self.series.binding(cfg.forward_binding)
            p.update({"binding.plugin": f"{b.plugin_family}@{b.plugin_version.split('.')[0]}",
                      "binding.provider": b.provider.content_hash, "binding.model": b.model.content_hash,
                      "binding.parameters": domain_hash("parameter_values", "1", self.series.parameter_values(b)),
                      "binding.profile": b.profile.content_hash})
        else:
            p.update({k: "NOT_APPLICABLE" for k in ("binding.plugin", "binding.provider", "binding.model",
                                                    "binding.parameters", "binding.profile")})
        snap = self.configs.definitions.get_snapshot(self.configs.snapshot_hash(cfg))
        for k, v in snap.definitions.revisions:
            p[f"definitions.{k.value}"] = self.configs.definitions.revision(k, v).native_ref.content_hash
        theta = self.configs.theta_native(cfg)
        if theta is not None:
            p[f"definitions.{K.OBSERVATION_CONFIG.value}"] = theta
        p.setdefault("definitions.ANNOTATIONS", "NONE")
        p.update({"plan.adapter": cfg.adapter, "plan.sweep_ticks": str(cfg.sweep_ticks),
                  "plan.stability_tick": str(cfg.stability_tick), "plan.reference_mode": cfg.reference_mode,
                  "plan.metric_config": domain_hash("metric_config", "1", cfg.metric_config.model_dump(mode="json")),
                  "replicate_index": str(replicate)})
        return p

    def view(self, cell_key: str, cfg: ExperimentConfig, replicate: int, exp: str | None) -> CellView:
        p = self.planned_projection(cfg, replicate)
        if exp is None:
            return CellView(cell_key, p, "NOT_RUN")
        m: ConditionManifest | None = self.evidence.manifest(exp)
        a: RealizationAttestation | None = self.evidence.attestation(exp)
        if m is None or a is None:
            return CellView(cell_key, p, "NOT_RUN")
        p["realized.actual_states"] = domain_hash("states", "1", [list(x) for x in m.actual_state_hash_by_tick])
        p["realized.bundles"] = domain_hash("bundles", "1", [list(x) for x in m.bundle_hash_by_tick])
        points: dict[str, MetricPoint] = {}
        for e in self.store.entries(exp, "metric_coverage_record")[-1:]:
            cov = FieldReader(self.store, FieldId.F09, exp).get(e["artifact_id"], "metric_coverage_record")
            assert isinstance(cov, MetricCoverageRecord)
            points = {pt.metric_key.key(): pt for pt in cov.points}
        return CellView(cell_key, p, m.status, [s.model_evidence for s in a.sweeps], points)

    # ---- report --------------------------------------------------------------------------------------------
    def compare(self, vid: VersionedId) -> SeriesComparisonReport:
        s: SeriesDefinition = self.series.get(vid)
        plan: CellPlan = self.series.plan(s)
        cells = self.series.cells(vid)
        views: dict[str, CellView] = {}
        for c in plan.cells:
            ev = cells.get(c.cell_key)
            views[c.cell_key] = self.view(c.cell_key, self.configs.get(c.config_hash), c.replicate_index,
                                          ev.experiment_id if ev is not None else None)
        groups: list[ComparisonGroup] = []
        stats: list[tuple[str, tuple[ReplicateStatistics, ...]]] = []
        for g in plan.groups:
            vs = [views[k] for k in g.cells]
            keys: dict[str, MetricKey] = {}
            for v in vs:
                for k, pt in v.points.items():
                    keys.setdefault(k, pt.metric_key)
            claim = AXIS_CLAIMS[g.axis]
            evidence = [assess(x, y, keys[k], claim, g.group_id)
                        for i, x in enumerate(vs) for y in vs[i + 1:] for k in sorted(keys)]
            groups.append(ComparisonGroup(group_id=g.group_id, axis=g.axis, cells=g.cells, evidence=tuple(evidence)))
            if g.axis is Axis.REPLICATE:
                st = []
                for k in sorted(keys):
                    vals = [_frac(v.points[k].value) for v in vs if k in v.points
                            and v.points[k].state == "EVALUATED"
                            and v.points[k].eligibility is EligibilityStatus.ELIGIBLE]
                    st.append(statistic(vals, len(vs), keys[k]))
                stats.append((g.group_id, tuple(st)))
        counts: dict[str, int] = {}
        for c in plan.cells:
            stt = cells[c.cell_key].state if c.cell_key in cells else "NOT_STARTED"
            counts[stt] = counts.get(stt, 0) + 1
        rep = SeriesComparisonReport(series=self.series.ref(vid), revision=vid.revision, groups=tuple(groups),
                                     replicate_statistics=tuple(stats), cell_counts=counts)
        with self.store.transaction():
            FieldWriter(self.store, FieldId.F09, None, "cira.study.comparison", "1.0.0").put(
                "series_comparison_report", rep, f"scmp:{vid.id.split(':', 1)[1]}:r{vid.revision}", None)
        return rep


def report_summary(rep: SeriesComparisonReport) -> dict[str, Any]:
    out: dict[str, dict[str, int]] = {}
    for g in rep.groups:
        for e in g.evidence:
            d = out.setdefault(g.group_id, {})
            d[e.numeric_comparison] = d.get(e.numeric_comparison, 0) + 1
    return out
