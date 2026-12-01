"""S₁ run composition root (S₁.1 v1.1 07.7, 08.1, 10): wires F05 (LiveAdapter), F06 (companion artifacts), F08
(execution, approvals), F09 (configuration, series, evidence, comparison) and F10 (dataset use view) without letting
any of them import the others.

`StorePort` is the LivePort: it writes provider_request / live_sweep_record with F05's writer, hands the invocation to
F08 and gives F05 back only T20 (evidence view, model content of a captured response). `LiveRuntime` builds LIVE
adapters for the orchestrator, starts configured experiments as RUN jobs and keeps the per-run cancel signals.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from ..contracts.common import FieldId
from ..contracts.data import DatasetUseView
from ..contracts.execution import JobState, JobTaskSpec
from ..contracts.f05 import SweepDirection
from ..contracts.f05_live import (CallCorrelation, EngineProfile, InvocationEvidenceView, LiveSweepRecord,
                                  ProviderRequestRecord)
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef
from ..contracts.status import SubjectStatus
from ..core.errors import CiraError, ErrorCode
from ..data import DefinitionService
from ..execution import AIConfigService, ApprovalService, ExecutionService, JobContext, JobOutcome, JobQueue
from ..execution.service import RunContext
from ..plugins.providers.fake import recording_key, write_recording
from ..store import ArtifactStore, FieldReader, FieldWriter
from ..contracts.s1_common import DatasetOrigin, VersionedId
from ..execution.clock import now_iso
from ..study import ComparisonService, ConfigService, EvidenceService, SeriesService
from ..syntx_adapter.adapters.fixture import fixture_configs
from ..syntx_adapter.adapters.live import LiveAdapter
from . import catalog
from .orchestrator import Orchestrator
from .series_runtime import SeriesRuntime

JOB_STATE = {SubjectStatus.COMPLETED: JobState.COMPLETED, SubjectStatus.PARTIAL: JobState.PARTIAL,
             SubjectStatus.FAILED: JobState.FAILED, SubjectStatus.BLOCKED: JobState.BLOCKED,
             SubjectStatus.CANCELLED: JobState.CANCELLED, SubjectStatus.NOT_APPLICABLE: JobState.COMPLETED}


class StorePort:
    def __init__(self, store: ArtifactStore, exp: str, execution: ExecutionService, ai: AIConfigService,
                 run: RunContext, family_id: str) -> None:
        self.store, self.exp, self.execution, self.ai = store, exp, execution, ai
        self.run, self.family_id = run, family_id
        self._w = FieldWriter(store, FieldId.F05, exp, "cira.syntx_adapter.live", "1.0.0")
        self._refs: dict[str, ContentRef] = {}

    @staticmethod
    def _slot(c: CallCorrelation) -> str:
        return f"{'fwd' if c.direction is SweepDirection.FORWARD else 'inv'}:t{c.tick}:a{c.attempt}"

    def available(self) -> bool:
        lv = {x.level: x.state.value for x in self.ai.readiness(self.run.binding_hash).levels}
        return all(lv.get(k) == "READY" for k in ("R0", "R1", "R2"))

    def record_request(self, req: ProviderRequestRecord) -> None:
        c = req.correlation
        env = self._w.put("provider_request", req,
                          f"req:{self._slot(c)}:{req.binding_hash.split(':')[1][:16]}", c.tick)
        self._refs[req.request_hash + self._slot(c)] = ContentRef(
            artifact_type="provider_request", schema_version=schema_version_of("provider_request"),
            content_hash=env.content_hash, locator=env.artifact_id)

    def invoke(self, req: ProviderRequestRecord) -> InvocationEvidenceView:
        ref = self._refs[req.request_hash + self._slot(req.correlation)]
        return self.execution.invoke(req, ref, self.run)

    def raw_text(self, ref: ContentRef) -> str:
        return self.execution.response_text(ref, self.family_id)

    def record_sweep(self, rec: LiveSweepRecord) -> None:
        self._w.put("live_sweep_record", rec, f"lsr:{self._slot(rec.correlation)}", rec.correlation.tick)


class LiveRuntime(SeriesRuntime):
    def __init__(self, store: ArtifactStore, orch: Orchestrator, ai: AIConfigService, execution: ExecutionService,
                 approvals: ApprovalService, configs: ConfigService, definitions: DefinitionService,
                 jobs: JobQueue, series: SeriesService | None = None, evidence: EvidenceService | None = None,
                 comparison: ComparisonService | None = None) -> None:
        self.store, self.orch, self.ai, self.execution = store, orch, ai, execution
        self.approvals, self.configs, self.definitions, self.jobs = approvals, configs, definitions, jobs
        self.series = series or SeriesService(store, configs, now_iso)
        self.evidence = evidence or EvidenceService(store, configs)
        self.comparison = comparison or ComparisonService(store, configs, self.series, self.evidence)
        self.cancel_events: dict[str, threading.Event] = {}
        self._lock = threading.Lock()
        orch.live_factory = self.adapter
        jobs.register("RUN", self._run_job)
        jobs.register("SERIES_CELL", self._cell_job)

    # ---- metadata of a started experiment ----------------------------------------------------------------
    def meta(self, exp: str) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for m in self.store.metas(exp):
            out.update({k: v for k, v in m.items() if k not in ("kind", "experiment_id", "txn", "recorded_at")})
        return out

    def _event(self, exp: str) -> threading.Event:
        with self._lock:
            return self.cancel_events.setdefault(exp, threading.Event())

    # ---- adapter factory (orchestrator hook) --------------------------------------------------------------
    def adapter(self, exp: str, config_ref: str) -> LiveAdapter:
        m = self.meta(exp)
        bh = "sha256:" + config_ref.split(":", 1)[1]
        b = self.ai.binding(bh)
        profile = self.ai._resolve(b.profile)
        assert isinstance(profile, EngineProfile)
        snap = m.get("snapshot")
        theta = m.get("theta")

        def use_view() -> DatasetUseView:
            """T36 for the run: the snapshot's view, with a Θ override folded in (origin and status, 10.2)."""
            if snap is None:
                raise CiraError(ErrorCode.NOT_FOUND, "experiment has no dataset snapshot", field="F08")
            uv = self.definitions.use_view(snap)
            if theta is None:
                return uv
            d = self.configs.theta_revision(VersionedId(**theta))
            origin = DatasetOrigin.CUSTOMER if DatasetOrigin.CUSTOMER in (uv.origin, d.origin) else uv.origin
            ok = uv.definition_status_ok and self.definitions.effective_status(d) == "FROZEN"
            return DatasetUseView(snapshot_hash=uv.snapshot_hash, origin=origin, definition_status_ok=ok)

        run = RunContext(experiment_id=exp, approval_id=m.get("approval"), subject_hash=m.get("subject_hash", ""),
                         plan_hash=m.get("plan_hash") or m.get("config_hash", ""), binding_hash=bh, use_view=use_view,
                         cancel=self._event(exp))
        port = StorePort(self.store, exp, self.execution, self.ai, run, b.plugin_family)
        base = CallCorrelation(experiment_id=exp, cell_id=m.get("cell_id"), direction=SweepDirection.FORWARD, tick=0,
                               attempt=0)
        return LiveAdapter(self.ai.compiler_view(b), profile, base, port)

    # ---- start / run / cancel ---------------------------------------------------------------------------
    def start(self, config_hash: str, approval_id: str | None) -> dict[str, Any]:
        cfg = self.configs.get(config_hash)
        cref = self.configs.ref(config_hash)
        snap_hash = self.configs.snapshot_hash(cfg)
        uv = self.definitions.use_view(snap_hash)
        if not uv.definition_status_ok:
            raise CiraError(ErrorCode.DEFINITION_NOT_FROZEN, "a definition of the snapshot is no longer FROZEN",
                            field="F09")
        if cfg.adapter == "LIVE":  # LIVE starts only from APPROVED (13.2); FIXTURE/IMPORT need no approval
            if approval_id is None:
                raise CiraError(ErrorCode.NOT_APPROVED, "a LIVE start needs a run approval", field="F08")
            appr = self.approvals.get(approval_id)
            if self.approvals.effective_status(appr) != "ACTIVE" or appr.subject.content_hash != cref.content_hash \
                    or appr.plan_hash != cfg.config_hash:
                raise CiraError(ErrorCode.NOT_APPROVED, "the approval is not an active approval of this plan",
                                field="F08")
        defs, edef = self.configs.materialize(cfg, self._fixture_config, self._registry)
        exp = self.orch.create_from(defs, edef, s1=True)
        self.store.meta(exp, {"config_hash": cfg.config_hash, "subject_hash": cref.content_hash,
                              "approval": approval_id if cfg.adapter == "LIVE" else None,
                              "snapshot": snap_hash, "dataset_origin": uv.origin.value,
                              "binding": cfg.forward_binding})
        job = self.jobs.submit(JobTaskSpec(kind="RUN", subject=exp))
        return {"experiment_id": exp, "job_id": job, "state": (self.jobs.state(job) or JobState.QUEUED).value}

    @staticmethod
    def _fixture_config(scenario_id: str) -> str:
        return next((k for k, v in sorted(fixture_configs().items()) if v == scenario_id), "adcfg:none")

    @staticmethod
    def _registry() -> BaseModel:
        return catalog.get("operator_registry", "oreg:placeholder")

    def _run_job(self, ctx: JobContext) -> JobOutcome:
        exp = ctx.task.subject
        with self._lock:
            self.cancel_events[exp] = ctx.cancel_event  # the job's cancel signal is the run's (08.3: unsent calls)
        self.store.meta(exp, {"interrupted": False})
        self.orch.run(exp)
        self.after_run(exp)
        st, counts = self.orch.status_s1(exp)
        if ctx.cancelled:
            st = SubjectStatus.PARTIAL if counts["terminal"] else SubjectStatus.CANCELLED
        return JobOutcome(JOB_STATE.get(st, JobState.FAILED), counts=tuple(sorted(counts.items())))

    def job_of(self, exp: str) -> str | None:
        ids = [e["logical_key"].rsplit(":", 1)[0] for e in self.store.config_entries("job_event")]
        for jid in reversed(list(dict.fromkeys(ids))):
            evs = self.jobs.events(jid)
            if evs and evs[0].task.kind == "RUN" and evs[0].task.subject == exp:
                return str(jid)
        return None

    def cancel(self, exp: str) -> dict[str, Any]:
        if not self.store.slot_plans(exp):
            raise CiraError(ErrorCode.NOT_FOUND, f"{exp} is not an S₁ experiment", subjects=(exp,))
        jid = self.job_of(exp)
        state = self.jobs.state(jid) if jid else None
        if state is None or state in (JobState.COMPLETED, JobState.PARTIAL, JobState.FAILED, JobState.BLOCKED,
                                      JobState.CANCELLED):
            raise CiraError(ErrorCode.CONFLICT, f"{exp} is not running (job {state.value if state else '—'})",
                            subjects=(exp,))
        self._event(exp).set()
        self.store.meta(exp, {"cancelled": True})
        self.jobs.cancel(jid)  # type: ignore[arg-type]
        return {"experiment_id": exp, "job_id": jid, "cancelled": True}

    def mark_interrupted(self, job_ids: list[str]) -> list[str]:
        """Experiments of RUN jobs that a restart interrupted (status INTERRUPTED until the owner resumes)."""
        out = []
        for jid in job_ids:
            evs = self.jobs.events(jid)
            if evs and evs[0].task.kind == "RUN":
                self.store.meta(evs[0].task.subject, {"interrupted": True})
                out.append(evs[0].task.subject)
        return out

    def export_recordings(self, exp: str, directory: Path, recording_set: str) -> int:
        """Captured responses of an experiment as `fake` recordings (S1T-LIVE-01): a real-provider run replays offline
        and deterministically under the same model id. Only model content leaves the store; never headers or keys."""
        n = 0
        r8 = FieldReader(self.store, FieldId.F08, exp)
        for evs in self.execution.calls.calls(exp).values():
            last = evs[-1]
            if last.state.value != "RESPONSE_CAPTURED" or last.raw_ref is None:
                continue
            req = r8.get(last.request_ref.locator, "provider_request")
            assert isinstance(req, ProviderRequestRecord)
            fam = self.ai.binding(last.binding_hash).plugin_family
            text = self.execution.response_text(last.raw_ref, fam)
            write_recording(directory, recording_set, recording_key(req.model_request), text,
                            {"family": fam, "model_id": req.model_request.model_id,
                             "reported_model_id": last.model_evidence.reported_model_id if last.model_evidence
                             else None})
            n += 1
        return n

    def rerun(self, exp: str) -> str:
        """Re-execute the open slots of an experiment after a reconciliation (captured responses are reused)."""
        return self.jobs.submit(JobTaskSpec(kind="RUN", subject=exp))


def dumps(x: Any) -> Any:
    return json.loads(json.dumps(x.model_dump(mode="json") if hasattr(x, "model_dump") else x))
