"""P4 part of the S₁ composition root (S₁.1 v1.1 10.2–10.10): evidence after every S₁ run (F09 manifest and
attestation, F06 companions), series start/cancel and cell jobs, run estimate and preflight.

Estimates count calls and tokens only (v1.1 00.2, 08.6) — no money. Previews are never persisted and never a permit.
"""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from ..contracts.common import FieldId
from ..contracts.data import DefinitionKind as K
from ..contracts.eligibility import EligibilityStatus
from ..contracts.execution import JobState, JobTaskSpec
from ..contracts.experiment import (AXIS_CLAIMS, ConditionManifest, ExperimentConfig, PlannedComparability,
                                    PlannedGroup, RunEstimate)
from ..contracts.f05 import SweepDirection, SweepRun
from ..contracts.f05_live import LiveSweepRecord
from ..contracts.f06 import EvaluationReport
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, VersionedId
from ..contracts.status import SubjectStatus
from ..core.errors import CiraError, ErrorCode
from ..data import theta_preview
from ..emulator import run_scenario
from ..metrics.eligibility import CompanionInputs, StabilityFacts, companions
from ..metrics.selection import RULE, select_inputs
from ..metrics.weights import validate_weights
from ..observation import observe
from ..store import FieldReader, FieldWriter
from ..syntx_adapter.compiler import PromptCompiler
from ..syntx_adapter.projection import engine_input_projection

if TYPE_CHECKING:
    from ..data import DefinitionService
    from ..execution import AIConfigService, ApprovalService, JobContext, JobOutcome, JobQueue
    from ..store import ArtifactStore
    from ..study import ComparisonService, ConfigService, EvidenceService, SeriesService
    from .orchestrator import Orchestrator

CELL_STATE = {SubjectStatus.COMPLETED: "COMPLETED", SubjectStatus.PARTIAL: "PARTIAL", SubjectStatus.FAILED: "FAILED",
              SubjectStatus.BLOCKED: "BLOCKED", SubjectStatus.CANCELLED: "CANCELLED",
              SubjectStatus.NOT_APPLICABLE: "COMPLETED", SubjectStatus.INTERRUPTED: "INTERRUPTED"}


def _ref(t: str, e: dict[str, Any]) -> ContentRef:
    return ContentRef(artifact_type=t, schema_version=schema_version_of(t), content_hash=e["content_hash"],
                      locator=e["artifact_id"])


class SeriesRuntime:
    store: ArtifactStore
    orch: Orchestrator
    ai: AIConfigService
    approvals: ApprovalService
    configs: ConfigService
    definitions: DefinitionService
    jobs: JobQueue
    series: SeriesService
    evidence: EvidenceService
    comparison: ComparisonService
    cancel_events: dict[str, threading.Event]
    _lock: threading.Lock

    def meta(self, exp: str) -> dict[str, Any]:  # overridden by LiveRuntime
        raise NotImplementedError

    @staticmethod
    def _fixture_config(scenario_id: str) -> str:  # overridden by LiveRuntime
        raise NotImplementedError

    @staticmethod
    def _registry() -> BaseModel:  # overridden by LiveRuntime
        raise NotImplementedError

    # ---- evidence after every S₁ run ---------------------------------------------------------------------
    def after_run(self, exp: str) -> ConditionManifest | None:
        ch = self.meta(exp).get("config_hash")
        if not ch:
            return None
        cfg = self.configs.get(ch)
        man = self.evidence.build_manifest(exp, cfg)
        self._companions(exp, cfg, man)
        self.evidence.attest(exp, cfg, man)
        return man

    def _companions(self, exp: str, cfg: ExperimentConfig, man: ConditionManifest) -> None:
        r6 = FieldReader(self.store, FieldId.F06, exp)
        reps = r6.entries("evaluation_report")
        if not reps:
            return
        rep_e = reps[-1]
        report = r6.get(rep_e["artifact_id"], "evaluation_report")
        assert isinstance(report, EvaluationReport)
        planned = tuple(self.evidence.planned_ticks(cfg))
        stab = None if cfg.stability_tick == "DISABLED" else int(cfg.stability_tick)
        by_type = {t: r6.entries(t) for t in ("actual_state", "observation_record", "observation_bundle",
                                              "reconstruction_result")}
        sel = select_inputs(by_type, list(planned), stab)
        refs = {a: (t, h) for a, t, h in sel.selected}
        latest_rec = {e["logical_key"]: e for e in by_type["reconstruction_result"]}
        r_inputs = tuple(_ref("reconstruction_result", latest_rec[f"t{t}:a0"]) for t in planned
                         if f"t{t}:a0" in latest_rec)
        ao_inputs = tuple(ContentRef(artifact_type=t, schema_version=schema_version_of(t), content_hash=h, locator=a)
                          for a, (t, h) in sorted(refs.items()) if t != "reconstruction_result")
        facts = None
        stab_inputs: tuple[ContentRef, ...] = ()
        if stab is not None:
            runs = {e["logical_key"]: e for e in r6.entries("sweep_run")}
            lsr = {e["logical_key"]: e for e in r6.entries("live_sweep_record")}

            def run(d: str, a: int) -> SweepRun | None:
                e = runs.get(f"{d}:t{stab}:a{a}")
                x = r6.get(e["artifact_id"], "sweep_run") if e else None
                return x if isinstance(x, SweepRun) else None

            def live(d: str, a: int) -> LiveSweepRecord | None:
                e = lsr.get(f"lsr:{d}:t{stab}:a{a}")
                x = r6.get(e["artifact_id"], "live_sweep_record") if e else None
                return x if isinstance(x, LiveSweepRecord) else None
            f0, f1, i0, i1 = run("fwd", 0), run("fwd", 1), run("inv", 0), run("inv", 1)
            l0 = [x for x in (live("fwd", 0), live("inv", 0)) if x is not None]
            l1 = [x for x in (live("fwd", 1), live("inv", 1)) if x is not None]
            facts = StabilityFacts(
                tick=stab, adapter_kind=cfg.adapter, recon_a0=f"t{stab}:a0" in latest_rec,
                recon_a1=f"t{stab}:a1" in latest_rec,
                bundle_a0=f0.input_bundle_ref.artifact_id if f0 else None,
                bundle_a1=f1.input_bundle_ref.artifact_id if f1 else None,
                target_a0=i0.target_ref.artifact_id if i0 and i0.target_ref else None,
                target_a1=i1.target_ref.artifact_id if i1 and i1.target_ref else None,
                binding_a0=tuple(x.binding_hash for x in l0), binding_a1=tuple(x.binding_hash for x in l1),
                evidence_a0=l0[0].model_evidence if l0 else None, evidence_a1=l1[0].model_evidence if l1 else None)
            stab_inputs = tuple(_ref("reconstruction_result", latest_rec[k]) for k in (f"t{stab}:a0", f"t{stab}:a1")
                                if k in latest_rec)
        inp = CompanionInputs(
            report=report, report_ref=_ref("evaluation_report", rep_e), manifest_fingerprint=man.fingerprint,
            planned_ticks=planned, hypothesis_policy=cfg.metric_config.hypothesis_policy.variant,
            weight_set_hash=man.weight_set_hash, selection_rule=RULE, experiment_id=exp, r_inputs=r_inputs,
            ao_inputs=ao_inputs, stab_inputs=stab_inputs,
            missing_r=tuple(t for t in planned if f"t{t}:a0" not in latest_rec), stability=facts)
        elig, ev, cov = companions(inp)
        w = FieldWriter(self.store, FieldId.F06, exp, "cira.metrics.eligibility", "1.0.0")
        rev = rep_e["revision"]
        w.put("measurement_eligibility", elig, f"elig:{rev}", None)
        if ev is not None:
            w.put("stability_evidence", ev, f"stab:{ev.tick}", ev.tick)
        w.put("metric_coverage_record", cov, f"mcov:{rev}", None)

    # ---- series start / cells / cancel -------------------------------------------------------------------
    def start_series(self, vid: VersionedId, approval_id: str | None) -> dict[str, Any]:
        s = self.series.get(vid)
        plan = self.series.plan(s)
        sref = self.series.ref(vid)
        if self.series.cells(vid):
            raise CiraError(ErrorCode.CONFLICT, f"series {vid.id} r{vid.revision} was started already; a new run "
                                                f"is a new revision", field="F09")
        cfgs = {c.cell_key: self.configs.get(c.config_hash) for c in plan.cells}
        if any(c.adapter == "LIVE" for c in cfgs.values()):
            if approval_id is None:
                raise CiraError(ErrorCode.NOT_APPROVED, "a LIVE series needs a run approval", field="F08")
            appr = self.approvals.get(approval_id)
            if self.approvals.effective_status(appr) != "ACTIVE" or appr.subject.content_hash != sref.content_hash \
                    or appr.plan_hash != plan.cell_plan_hash:
                raise CiraError(ErrorCode.NOT_APPROVED, "the approval is not an active approval of this cell plan",
                                field="F08")
        exps: dict[str, str] = {}
        for c in plan.cells:
            cfg = cfgs[c.cell_key]
            snap = self.configs.snapshot_hash(cfg)
            uv = self.definitions.use_view(snap)
            if not uv.definition_status_ok:
                raise CiraError(ErrorCode.DEFINITION_NOT_FROZEN, "a definition of the snapshot is no longer FROZEN",
                                field="F09")
            defs, edef = self.configs.materialize(cfg, self._fixture_config, self._registry)
            exp = self.orch.create_from(defs, edef, s1=True)
            th = self.configs.theta_id(cfg)
            self.store.meta(exp, {"config_hash": cfg.config_hash, "plan_hash": plan.cell_plan_hash,
                                  "subject_hash": sref.content_hash, "series": vid.model_dump(), "cell_id": c.cell_key,
                                  "approval": approval_id if cfg.adapter == "LIVE" else None, "snapshot": snap,
                                  "theta": th.model_dump() if th else None, "dataset_origin": uv.origin.value,
                                  "binding": cfg.forward_binding})
            exps[c.cell_key] = exp
        with self.store.transaction():  # all cells PLANNED with their experiments in one transaction (10.4)
            for c in plan.cells:
                self.series.append(vid, c.cell_key, "PLANNED", exps[c.cell_key], plan.cell_plan_hash)
        for c in plan.cells:
            self.series.append(vid, c.cell_key, "QUEUED", None, plan.cell_plan_hash)
        jobs: list[str] = []
        if s.schedule == "SEQUENTIAL":
            jobs.append(self.jobs.submit(JobTaskSpec(kind="SERIES_CELL", subject=vid.id,
                                                     arguments=(("revision", str(vid.revision)),))))
        else:
            for c in plan.cells:
                jobs.append(self.jobs.submit(JobTaskSpec(kind="SERIES_CELL", subject=exps[c.cell_key],
                                                         arguments=(("cell", c.cell_key), ("revision", str(vid.revision)),
                                                                    ("series", vid.id)))))
        st, counts = self.series.status(vid, plan)
        return {"series": vid.model_dump(), "cell_plan_hash": plan.cell_plan_hash, "jobs": jobs,
                "cells": [{"cell_key": c.cell_key, "experiment_id": exps[c.cell_key]} for c in plan.cells],
                "status": st, "counts": counts}

    def _run_cell(self, vid: VersionedId, cell: str, plan_hash: str, ctx: JobContext) -> str:
        ev = self.series.cells(vid).get(cell)
        exp = ev.experiment_id if ev else None
        if exp is None or ev is None or ev.state not in ("QUEUED", "PLANNED", "INTERRUPTED"):
            return ev.state if ev else "PLANNED"
        if ctx.cancelled or self.meta(exp).get("cancelled"):
            self.series.append(vid, cell, "CANCELLED", None, plan_hash)
            return "CANCELLED"
        self.series.append(vid, cell, "RUNNING", None, plan_hash)
        with self._lock:
            self.cancel_events[exp] = ctx.cancel_event
        self.store.meta(exp, {"interrupted": False})
        self.orch.run(exp)
        self.after_run(exp)
        st, counts = self.orch.status_s1(exp)
        if ctx.cancelled:
            st = SubjectStatus.PARTIAL if counts["terminal"] else SubjectStatus.CANCELLED
        state = CELL_STATE.get(st, "FAILED")
        self.series.append(vid, cell, state, None, plan_hash)  # type: ignore[arg-type]
        return state

    def _cell_job(self, ctx: JobContext) -> JobOutcome:
        from ..execution import JobOutcome
        a = dict(ctx.task.arguments)
        sid = a.get("series", ctx.task.subject)
        vid = VersionedId(id=sid, revision=int(a["revision"]))
        plan = self.series.plan(self.series.get(vid))
        cells = [a["cell"]] if "cell" in a else [c.cell_key for c in plan.cells]
        for c in cells:
            self._run_cell(vid, c, plan.cell_plan_hash, ctx)
        st, counts = self.series.status(vid, plan)
        state = {"COMPLETED": JobState.COMPLETED, "PARTIAL": JobState.PARTIAL, "FAILED": JobState.FAILED,
                 "BLOCKED": JobState.BLOCKED, "CANCELLED": JobState.CANCELLED}.get(st, JobState.PARTIAL)
        if "cell" in a:  # one cell of a parallel series: the job reports its cell
            cs = self.series.cells(vid)[a["cell"]].state
            state = {"COMPLETED": JobState.COMPLETED, "PARTIAL": JobState.PARTIAL, "FAILED": JobState.FAILED,
                     "BLOCKED": JobState.BLOCKED, "CANCELLED": JobState.CANCELLED}.get(cs, JobState.FAILED)
        return JobOutcome(state, counts=tuple(sorted(counts.items())))

    def cancel_series(self, sid: str) -> dict[str, Any]:
        revs = self.series.revisions(sid)
        started = [r for r in sorted(revs) if self.series.cells(VersionedId(id=sid, revision=r))]
        if not started:
            raise CiraError(ErrorCode.CONFLICT, f"series {sid} has not been started", field="F09")
        vid = VersionedId(id=sid, revision=started[-1])
        plan = self.series.plan(self.series.get(vid))
        cells = self.series.cells(vid)
        open_ = {k: e for k, e in cells.items() if e.state in ("PLANNED", "QUEUED", "RUNNING", "INTERRUPTED")}
        if not open_:
            raise CiraError(ErrorCode.CONFLICT, f"series {sid} r{vid.revision} has no open cells", field="F09")
        for k, e in open_.items():
            if e.experiment_id:
                self.store.meta(e.experiment_id, {"cancelled": True})
                with self._lock:
                    self.cancel_events.setdefault(e.experiment_id, threading.Event()).set()
            if e.state in ("PLANNED", "QUEUED", "INTERRUPTED"):
                self.series.append(vid, k, "CANCELLED", None, plan.cell_plan_hash)
        st, counts = self.series.status(vid, plan)
        return {"series": vid.model_dump(), "cancelled_cells": sorted(open_), "status": st, "counts": counts}

    # ---- estimate (calls and tokens only, 08.6) ---------------------------------------------------------
    def estimate(self, cfgs: list[ExperimentConfig]) -> RunEstimate:
        planned = with_retries = 0
        tin = tout = 0
        known = unknown = 0
        notes: list[str] = []
        cache: dict[str, tuple[int, int, int, int, int, list[str]]] = {}
        for cfg in cfgs:
            if cfg.adapter != "LIVE":
                continue
            if cfg.config_hash not in cache:
                cache[cfg.config_hash] = self._estimate_one(cfg)
            p, w, i, o, u, n = cache[cfg.config_hash]
            planned, with_retries, tin, tout = planned + p, with_retries + w, tin + i, tout + o
            unknown += u
            known += p - u
            notes += n
        kind = "BOUNDED" if unknown == 0 else ("PARTIAL_BOUND" if known > 0 else "UNKNOWN")
        if planned == 0:
            kind = "BOUNDED"
        return RunEstimate(kind=kind, planned_calls=planned, max_calls_with_retries=with_retries,  # type: ignore[arg-type]
                           input_tokens_upper=tin if kind == "BOUNDED" else (tin if known else None),
                           output_tokens_upper=tout if kind != "UNKNOWN" else None,
                           notes=tuple(dict.fromkeys(notes))[:20])

    def _estimate_one(self, cfg: ExperimentConfig) -> tuple[int, int, int, int, int, list[str]]:
        b = self.ai.binding(cfg.forward_binding or "")
        mdl, par, prof = self.ai._resolve(b.model), self.ai._resolve(b.parameters), self.ai._resolve(b.profile)
        plugin = self.ai.plugins.provider(b.plugin_family)
        view = self.ai.compiler_view(b)
        defs, _ = self.configs.materialize(cfg, self._fixture_config, self._registry)
        emu = run_scenario(defs["scenario_definition"], defs["immutable_topology"],  # type: ignore[arg-type]
                           defs["governance_definition"])  # type: ignore[arg-type]
        run = observe(defs["observation_config"], defs["immutable_topology"],  # type: ignore[arg-type]
                      defs["governance_definition"], emu.states)  # type: ignore[arg-type]
        ticks = self.evidence.planned_ticks(cfg) + ([] if cfg.stability_tick == "DISABLED" else [int(cfg.stability_tick)])
        mt = par.values.get("max_tokens")  # type: ignore[attr-defined]
        max_out = mt if isinstance(mt, int) else (mdl.max_output_tokens  # type: ignore[attr-defined]
                                                  if isinstance(mdl.max_output_tokens, int) else None)  # type: ignore[attr-defined]
        comp = PromptCompiler()
        p = i = o = u = 0
        notes: list[str] = []
        for t in ticks:
            bundle = run.ticks[t].bundle if t < len(run.ticks) else None
            for d in (SweepDirection.FORWARD, SweepDirection.INVERSE):
                p += 1
                if bundle is None:
                    notes.append(f"t{t}: no bundle (CONTEXT_INCOMPLETE) ⇒ the slot will not send")
                    continue
                eip = engine_input_projection(bundle, defs["target_definition"] if d is SweepDirection.INVERSE  # type: ignore[arg-type]
                                              else None, d, prof)  # type: ignore[arg-type]
                n = plugin.count_tokens_locally(comp.compile(eip, d, prof, view), mdl)  # type: ignore[arg-type]
                if n is None or max_out is None:
                    u += 1
                    notes.append("no local token count or no output bound ⇒ not bounded (CONTEXT_UNVERIFIED)")
                    continue
                i += n
                o += max_out
        return p, p * b.transport_max_sends, i, o, u, notes

    # ---- preflight (10.9) --------------------------------------------------------------------------------
    def preflight(self, vid: VersionedId) -> PlannedComparability:
        s = self.series.get(vid)
        plan = self.series.plan(s)
        cfgs = {c.cell_key: self.configs.get(c.config_hash) for c in plan.cells}
        proj = {c.cell_key: self.comparison.planned_projection(cfgs[c.cell_key], c.replicate_index)
                for c in plan.cells}
        problems: list[str] = []
        groups: list[PlannedGroup] = []
        for g in plan.groups:
            claim = AXIS_CLAIMS[g.axis]
            fixed = [p for p in claim.fixed_paths if not p.startswith("realized.")]
            diff = sorted({p for i, a in enumerate(g.cells) for b in g.cells[i + 1:] for p in fixed
                           if proj[a].get(p) != proj[b].get(p)})
            pinned = all(self._pinning(cfgs[k]) in ("PINNED", "NOT_APPLICABLE") for k in g.cells)
            bound = "COMPARABLE" if claim.identity_claim == "DESCRIPTIVE" or pinned else "DESCRIPTIVE_ONLY"
            gp = [f"fixed path differs: {p}" for p in diff]
            if bound == "DESCRIPTIVE_ONLY":
                gp.append("a model is not PINNED ⇒ at most REPORTED_ONLY identity ⇒ at most DESCRIPTIVE_ONLY")
            groups.append(PlannedGroup(group_id=g.group_id, axis=g.axis, cells=g.cells,
                                       size_ok=len(g.cells) <= 8, fixed_paths_equal=not diff,
                                       identity_upper_bound=bound, problems=tuple(gp)))  # type: ignore[arg-type]
            if diff:
                problems.append(f"{g.group_id}: fixed paths differ {diff}")
        validity: dict[str, str] = {}
        structural: list[tuple[str, EligibilityStatus, str]] = []
        for c in plan.cells:
            cfg = cfgs[c.cell_key]
            label = proj[c.cell_key][f"definitions.{K.OBSERVATION_CONFIG.value}"]
            if label in validity:
                continue
            defs, _ = self.configs.materialize(cfg, self._fixture_config, self._registry)
            pv = theta_preview(defs["topology_definition"], defs["governance_definition"],  # type: ignore[arg-type]
                               defs["scenario_definition"], defs["observation_config"],  # type: ignore[arg-type]
                               defs["target_definition"], defs["weight_set"], 10_000, 1_000_000)  # type: ignore[arg-type]
            validity[label] = pv.target_validity
            if pv.target_validity != "VALID":
                problems.append(f"target not evaluable under Θ {label[:20]}: {list(pv.target_problems)[:3]}")
            if not structural:
                wv = validate_weights(defs["immutable_topology"], defs["weight_set"])  # type: ignore[arg-type]
                structural.append(("W(A_app) > 0", EligibilityStatus.ELIGIBLE if wv.mass == "POSITIVE"
                                   else EligibilityStatus.UNDEFINED, f"applicable weight mass {wv.mass}"))
                if cfg.stability_tick == "DISABLED":
                    structural.append(("M10", EligibilityStatus.NOT_APPLICABLE, "no stability run planned"))
                elif cfg.adapter == "IMPORT":
                    structural.append(("M10", EligibilityStatus.LEGACY_ARITHMETIC_RESULT,
                                       "IMPORT without documented independent execution ⇒ PRESERVED_COPY"))
                else:
                    structural.append(("M10", EligibilityStatus.ELIGIBLE,
                                       "possible if attempts 0 and 1 resweep the same bundle with the same binding"))
        est = self.estimate(list(cfgs.values()))
        valid = all(g.size_ok for g in groups) and all(g.fixed_paths_equal for g in groups) and \
            all(v == "VALID" for v in validity.values())
        return PlannedComparability(cell_plan_hash=plan.cell_plan_hash, cells=len(plan.cells), groups=tuple(groups),
                                    target_validity=tuple(sorted(validity.items())),  # type: ignore[arg-type]
                                    structural_eligibility=tuple(structural), estimate=est, valid=valid,
                                    problems=tuple(problems))

    def _pinning(self, cfg: ExperimentConfig) -> str:
        if cfg.forward_binding is None:
            return "NOT_APPLICABLE"
        b = self.ai.binding(cfg.forward_binding)
        return str(self.ai._resolve(b.model).pinning)  # type: ignore[attr-defined]
