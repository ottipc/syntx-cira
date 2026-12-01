"""Orchestrator — composition root of the pipeline (Kap. 05.6, D-23, D-24, K-35, K-48).

It acts *on behalf of* fields: every read uses the FieldReader of the field it acts for, every write the FieldWriter
of the producing field (L3 capabilities stay in force, the access log feeds TX18). Field modules stay pure (ADR-0002).
Experiment state is a projection over StageEvents; no mutable experiment artifact exists.
"""

from __future__ import annotations

import json
import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from ..contracts.common import (AdapterKind, ArtifactRef, DataOrigin, ErrorCodeC, ErrorRecord, ExecutionStatus,
                                FieldId, RecoveryAction, StageEvent, StageName, load, make_ref)
from ..contracts.f01 import ImmutableTopology, TopologyDefinition
from ..contracts.f02 import GovernanceDefinition
from ..contracts.f03 import ActualState, ExperimentDefinition, ScenarioDefinition
from ..contracts.f04_public import ObservationBundle, TargetDefinition
from ..contracts.f04_record import ObservationConfig, ObservationRecord
from ..core.canonical_json import canonical_bytes
from ..core.errors import CiraError, ErrorCode
from ..core.hashing import sha256_hex
from ..emulator import run_scenario, validate_scenario
from ..contracts.events import SlotKey, SlotPlan, StageEventEnvelopeV2
from ..contracts.f05 import ReconstructionResult, SweepDirection
from ..contracts.status import SubjectStatus, project_subject_status
from ..metrics.selection import select_inputs
from ..governance import validate_governance
from ..metrics import EvaluationInputs, evaluate_experiment
from ..observation import observable_rules, observable_topology, observe, validate_config, validate_target
from ..store import ArtifactStore, FieldReader, FieldWriter, capabilities
from ..syntx_adapter import EngineAdapter, SweepOutcome, make_adapter, run_sweeps
from ..syntx_adapter.adapters.fixture import fixture_configs
from ..syntx_adapter.adapters.import_export import validate_document
from ..strategies import ref as sref
from ..topology import seal
from . import catalog

PRODUCER = "cira.orchestrator"
VERSION = "1.0.2"


@dataclass
class CreateRequest:
    scenario_id: str
    observation_config_id: str
    target_definition_id: str
    adapter: str = "FIXTURE"
    scenario_version: str | None = None
    sweep_schedule: dict[str, Any] | None = None
    stability: dict[str, Any] | None = None
    metric_config: dict[str, Any] | None = None
    label: str = ""
    replay_of: str | None = None
    replay_mode: str | None = None
    adapter_config: str = "adcfg:fixture"
    extra: dict[str, Any] = field(default_factory=dict)


def _err(code: ErrorCodeC, f: FieldId, msg: str, rec: RecoveryAction, tick: int | None = None,
         subjects: tuple[str, ...] = ()) -> ErrorRecord:
    return ErrorRecord(code=code, field=f, message=msg, subject_refs=subjects, tick=tick, recovery=rec)


class Orchestrator:
    def __init__(self, store: ArtifactStore) -> None:
        self.store = store
        self._locks: dict[str, tuple[threading.Lock, int]] = {}
        self._locks_guard = threading.Lock()
        self._s1: dict[str, bool] = {}
        # S₁ LIVE: set by the composition root (experiments/live.py); None ⇒ LIVE adapters stay unwired (BLOCKED)
        self.live_factory: Any = None

    @contextmanager
    def _exp_lock(self, exp: str) -> Iterator[None]:
        """Per-experiment lock with reference counting; the entry is removed when unused (FB-10, C-12)."""
        with self._locks_guard:
            lock, n = self._locks.get(exp, (threading.Lock(), 0))
            self._locks[exp] = (lock, n + 1)
        try:
            with lock:
                yield
        finally:
            with self._locks_guard:
                lock, n = self._locks[exp]
                if n <= 1:
                    del self._locks[exp]
                else:
                    self._locks[exp] = (lock, n - 1)

    # ---- helpers --------------------------------------------------------------------------------------
    def w(self, exp: str, f: str) -> FieldWriter:
        return FieldWriter(self.store, FieldId(f), exp, f"{PRODUCER}/{f}", VERSION)

    def r(self, exp: str, f: str) -> FieldReader:
        return FieldReader(self.store, FieldId(f), exp)

    def stage(self, exp: str, st: StageName, status: ExecutionStatus, tick: int | None = None,
              error: ErrorRecord | None = None) -> None:
        self.store.stage(exp, StageEvent(seq=self.store.next_stage_seq(exp), stage=st, status=status, tick=tick,
                                         error=error))

    def definition_payloads(self, exp: str, f: str | None = None) -> dict[str, BaseModel]:
        """Latest definition artifacts, read with the capability of the field the orchestrator acts for (K-48);
        types that field may not read fall back to their default reader (they are then not handed to that field)."""
        caps = capabilities()
        out: dict[str, BaseModel] = {}
        readers = {"topology_definition": "F03", "immutable_topology": "F03", "governance_definition": "F03",
                   "scenario_definition": "F03", "experiment_definition": "F03", "observation_config": "F04",
                   "target_definition": "F04", "weight_set": "F06", "consistency_annotation_set": "F06",
                   "operator_registry": "F05"}
        for t, rf in readers.items():
            es = self.store.entries(exp, t)
            if es:
                use = f if f is not None and f in caps[t]["R"] else rf
                out[t] = self.r(exp, use).get(es[-1]["artifact_id"], t)
        return out

    # ---- creation (synchronous validation, 422 on error) ---------------------------------------------
    def build_definition(self, req: CreateRequest) -> tuple[dict[str, BaseModel], ExperimentDefinition]:
        scn = catalog.get("scenario_definition", req.scenario_id)
        assert isinstance(scn, ScenarioDefinition)
        if req.scenario_version and scn.version != req.scenario_version:
            raise CiraError(ErrorCode.NOT_FOUND, f"scenario {req.scenario_id}@{req.scenario_version} not found")
        topo_def = next((m for (t, _), (rel, _) in catalog.index().items() if t == "topology_definition"
                         for m in [catalog.load_file(rel, t)] if make_ref(t, m) == scn.topology_ref), None)
        gov = next((m for (t, _), (rel, _) in catalog.index().items() if t == "governance_definition"
                    for m in [catalog.load_file(rel, t)] if make_ref(t, m) == scn.governance_ref), None)
        if not isinstance(topo_def, TopologyDefinition) or not isinstance(gov, GovernanceDefinition):
            raise CiraError(ErrorCode.NOT_FOUND, "scenario references unknown topology or governance")
        itopo = seal(topo_def)
        validate_governance(gov, topo_def)
        validate_scenario(scn, itopo, gov)
        cfg = catalog.get("observation_config", req.observation_config_id)
        assert isinstance(cfg, ObservationConfig)
        validate_config(cfg, itopo, gov)
        tgt = catalog.get("target_definition", req.target_definition_id)
        assert isinstance(tgt, TargetDefinition)
        validate_target(tgt, observable_topology(cfg, itopo), observable_rules(cfg, gov))
        ws = catalog.get("weight_set", (req.metric_config or {}).get("weight_set_ref", "ws:fx_default"))
        defs: dict[str, BaseModel] = {"topology_definition": topo_def, "immutable_topology": itopo,
                                      "governance_definition": gov, "scenario_definition": scn,
                                      "observation_config": cfg, "target_definition": tgt, "weight_set": ws}
        ann = catalog.annotations_for(scn.scenario_id)
        if ann is not None:
            defs["consistency_annotation_set"] = ann
        if req.adapter == "FIXTURE":
            defs["operator_registry"] = catalog.get("operator_registry", "oreg:placeholder")
        mc = {"weight_set_ref": ws.weight_set_id, "comparison_tick": None,  # type: ignore[attr-defined]
              "hypothesis_policy": sref("metrics.hypothesis_policy").model_dump(),
              "coverage_weighting": sref("metrics.coverage_weighting").model_dump(),
              "service_function_spaces": sref("metrics.service_function_spaces").model_dump(),
              "closure_basis": sref("metrics.closure_basis").model_dump(),
              "stability_source": sref("metrics.stability_source").model_dump(),
              "gap_matcher": sref("metrics.gap_matcher").model_dump()}
        mc.update({k: v for k, v in (req.metric_config or {}).items()})
        edef = load(ExperimentDefinition, {
            "definition_version": VERSION, "scenario_ref": make_ref("scenario_definition", scn).model_dump(),
            "observation_config_ref": make_ref("observation_config", cfg).model_dump(),
            "target_definition_ref": make_ref("target_definition", tgt).model_dump(),
            "adapter": {"kind": req.adapter, "config_ref": self._adapter_config(req, scn),
                        "merge_policy": sref("merge.policy").model_dump()},
            "sweep_schedule": req.sweep_schedule or {"mode": "EVERY_TICK", "ticks": []},
            "stability": req.stability or {"enabled": True, "tick": None},
            "metric_config": mc, "observation_strategy": {"budget_unit": sref("observation.budget_unit").model_dump()},
            "replay_of": req.replay_of, "replay_mode": req.replay_mode, "label": req.label or scn.label})
        return defs, edef

    @staticmethod
    def _adapter_config(req: CreateRequest, scn: ScenarioDefinition) -> str:
        if req.adapter == "FIXTURE" and req.adapter_config == "adcfg:fixture":
            return next((k for k, v in sorted(fixture_configs().items()) if v == scn.scenario_id), "adcfg:none")
        return req.adapter_config

    def create(self, req: CreateRequest) -> str:
        defs, edef = self.build_definition(req)
        return self.create_from(defs, edef)

    def create_from(self, defs: dict[str, BaseModel], edef: ExperimentDefinition, s1: bool = False) -> str:
        """`s1=True` (S₁ runs only): immutable slot plan, v2 slot events, metric input selection, fixed attempt
        numbers. The S₀ path (s1=False) is unchanged."""
        plan_ticks = self._planned_ticks(edef, defs) if s1 else []
        if s1 and edef.stability.enabled and edef.stability.tick is None:
            raise CiraError(ErrorCode.PLAN_INVALID, "S₁ runs need a stability tick fixed in advance (OD-19)", field="F05")
        base = sha256_hex(canonical_bytes(edef.model_dump(mode="json")))[:12]
        n = sum(1 for e in self.store.experiments() if e.startswith(f"exp:{base}-"))
        exp = f"exp:{base}-{n}"
        self.stage(exp, StageName.DEFINITIONS, ExecutionStatus.RUNNING)
        if s1:
            self._s1[exp] = True
            with self.store.transaction():
                self.store.meta(exp, {"s1": True})
                self.store.put_slot_plan(exp, self._slot_plan(exp, edef, plan_ticks).model_dump(mode="json"))

        def W(f: str) -> FieldWriter:
            return self.w(exp, f)

        topo_ref = W("F01").put("topology_definition", defs["topology_definition"], _key(defs["topology_definition"],
                                "topology_id"), None)
        W("F01").put("immutable_topology", defs["immutable_topology"], _key(defs["topology_definition"], "topology_id"),
                     None, (_ref(topo_ref),))
        W("F02").put("governance_definition", defs["governance_definition"],
                     _key(defs["governance_definition"], "governance_id"), None, (_ref(topo_ref),))
        W("F03").put("scenario_definition", defs["scenario_definition"], _key(defs["scenario_definition"], "scenario_id"),
                     None, (_ref(topo_ref),))
        if "consistency_annotation_set" in defs:
            W("F03").put("consistency_annotation_set", defs["consistency_annotation_set"],
                         _key(defs["scenario_definition"], "scenario_id"), None)
        cfg_env = W("F04").put("observation_config", defs["observation_config"],
                               _key(defs["observation_config"], "config_id"), None, (_ref(topo_ref),))
        W("F04").put("target_definition", defs["target_definition"], _key(defs["target_definition"], "target_id"), None,
                     (_ref(cfg_env), _ref(topo_ref)))
        W("F06").put("weight_set", defs["weight_set"], _key(defs["weight_set"], "weight_set_id"), None)
        if "operator_registry" in defs:
            W("F05").put("operator_registry", defs["operator_registry"], _key(defs["operator_registry"], "registry_id"),
                         None, (), "FIXTURE")
        W("F03").put("experiment_definition", edef, "definition", None)
        self.store.meta(exp, {"label": edef.label, "scenario_id": defs["scenario_definition"].scenario_id})  # type: ignore[attr-defined]
        self.stage(exp, StageName.DEFINITIONS, ExecutionStatus.COMPLETED)
        return exp

    # ---- execution --------------------------------------------------------------------------------------
    def run(self, exp: str, preserved_from: str | None = None) -> None:
        with self._exp_lock(exp):
            try:
                self._emulate(exp)
                self._observe(exp)
                self._after_observation(exp, preserved_from)
            except CiraError as e:
                st = _stage_of(e)
                er = _err(ErrorCodeC(e.code.value), FieldId(e.field or "F03"), e.message, RecoveryAction.REPLAY_FROM_INITIAL)
                self.stage(exp, st, ExecutionStatus.FAILED, error=er)
                self._slot(exp, st, ExecutionStatus.FAILED, error=er)

    # ---- S₁ run mode (v1.1 11.1, 11.3, 10.7, 10.8) --------------------------------------------------------
    def is_s1(self, exp: str) -> bool:
        if exp not in self._s1:
            self._s1[exp] = any(m.get("s1") for m in self.store.metas(exp))
        return self._s1[exp]

    @staticmethod
    def _planned_ticks(edef: ExperimentDefinition, defs: dict[str, BaseModel]) -> list[int]:
        scn = defs["scenario_definition"]
        assert isinstance(scn, ScenarioDefinition)
        n = scn.tick_count
        mode = edef.sweep_schedule.mode.value
        if mode == "FINAL":
            return [n - 1]
        if mode == "EXPLICIT":
            return sorted(t for t in set(edef.sweep_schedule.ticks) if 0 <= t < n)
        return list(range(n))

    @staticmethod
    def _slot_plan(exp: str, edef: ExperimentDefinition, ticks: list[int]) -> SlotPlan:
        sec = "run:main"
        slots = [SlotKey(experiment_id=exp, run_section=sec, stage=StageName.EMULATION),
                 SlotKey(experiment_id=exp, run_section=sec, stage=StageName.OBSERVATION)]
        for t in ticks:
            for st, d in ((StageName.FORWARD, SweepDirection.FORWARD), (StageName.INVERSE, SweepDirection.INVERSE)):
                slots.append(SlotKey(experiment_id=exp, run_section=sec, stage=st, tick=t, direction=d, attempt=0))
        if edef.stability.enabled and edef.stability.tick is not None:
            for d in (SweepDirection.FORWARD, SweepDirection.INVERSE):
                slots.append(SlotKey(experiment_id=exp, run_section=sec, stage=StageName.STABILITY,
                                     tick=edef.stability.tick, direction=d, attempt=1))
        slots.append(SlotKey(experiment_id=exp, run_section=sec, stage=StageName.EVALUATION))
        return SlotPlan(experiment_id=exp, run_section=sec, slots=tuple(slots))

    def _slot(self, exp: str, stage: StageName, status: ExecutionStatus, tick: int | None = None,
              direction: SweepDirection | None = None, attempt: int | None = None,
              error: ErrorRecord | None = None) -> None:
        """Write one SLOT-scoped v2 event for S₁ runs; no-op for S₀ experiments."""
        if not self.is_s1(exp):
            return
        key = SlotKey(experiment_id=exp, run_section="run:main", stage=stage, tick=tick,
                      direction=direction if direction is not None else "NOT_APPLICABLE",
                      attempt=attempt if attempt is not None else "NOT_APPLICABLE")
        ev = StageEventEnvelopeV2(experiment_id=exp, event_id="evt:" + uuid.uuid4().hex, seq=0, scope="SLOT",
                                  stage=stage, slot=key, execution_status=status, error=error)
        self.store.stage_v2(exp, ev.model_dump(mode="json"))

    def status_s1(self, exp: str) -> tuple[SubjectStatus, dict[str, int]]:
        """Honest status over the planned slot space (FB-19); S₀ `status()` stays unchanged."""
        plans = self.store.slot_plans(exp)
        if not plans:
            raise CiraError(ErrorCode.NOT_FOUND, f"{exp} has no S₁ slot plan", subjects=(exp,))
        plan = SlotPlan.model_validate_json(json.dumps(plans[-1]))
        latest: dict[str, ExecutionStatus] = {}
        for ev in self.store.stage_events_v2(exp):
            e = StageEventEnvelopeV2.model_validate_json(json.dumps(ev))
            if e.slot is not None and e.execution_status is not None:
                latest[e.slot.key()] = e.execution_status
        last: dict[str, Any] = {}  # latest value per meta key (a resumed run clears `interrupted`)
        for m in self.store.metas(exp):
            last.update({k: m[k] for k in ("cancelled", "interrupted") if k in m})
        cancelled, interrupted = bool(last.get("cancelled")), bool(last.get("interrupted"))
        return project_subject_status([k.key() for k in plan.slots], latest, interrupted=interrupted,
                                      cancelled=cancelled)

    def _after_observation(self, exp: str, preserved_from: str | None = None) -> None:
        if preserved_from is not None:
            self._preserve_engine_outputs(exp, preserved_from)
        else:
            self._sweeps(exp)
            self._stability(exp)
        self._evaluate(exp)

    # ---- F05 (on behalf of F05: reads with F05 capability only) ---------------------------------------------
    def edef(self, exp: str) -> ExperimentDefinition:
        e = self.store.entries(exp, "experiment_definition")[-1]
        m = self.r(exp, "F03").get(e["artifact_id"], "experiment_definition")
        assert isinstance(m, ExperimentDefinition)
        return m

    def sweep_ticks(self, exp: str) -> list[int]:
        ed = self.edef(exp)
        n = len(self.store.entries(exp, "actual_state"))
        mode = ed.sweep_schedule.mode.value
        if mode == "FINAL":
            return [n - 1]
        if mode == "EXPLICIT":
            return sorted(t for t in set(ed.sweep_schedule.ticks) if 0 <= t < n)
        return list(range(n))

    def adapter(self, exp: str, documents: dict[tuple[int, int], dict[str, Any]] | None = None) -> EngineAdapter:
        ed = self.edef(exp)
        kind = AdapterKind.IMPORT if documents is not None else ed.adapter.kind
        if kind is AdapterKind.LIVE:
            fac = self.live_factory
            return make_adapter(kind, ed.adapter.config_ref,
                                live=(lambda cref: fac(exp, cref)) if fac is not None else None)
        return make_adapter(kind, ed.adapter.config_ref, documents=documents or {})

    def _bundle(self, exp: str, t: int) -> tuple[ObservationBundle, ArtifactRef] | None:
        got = self.r(exp, "F05").latest("observation_bundle", f"t{t}")
        if got is None:
            return None
        e, b = got
        assert isinstance(b, ObservationBundle)
        return b, ArtifactRef(artifact_id=e["artifact_id"], artifact_type="observation_bundle",
                              content_hash=e["content_hash"])

    def _target(self, exp: str) -> tuple[TargetDefinition, ArtifactRef]:
        e = self.store.entries(exp, "target_definition")[-1]
        t = self.r(exp, "F05").get(e["artifact_id"], "target_definition")
        assert isinstance(t, TargetDefinition)
        return t, ArtifactRef(artifact_id=e["artifact_id"], artifact_type="target_definition",
                              content_hash=e["content_hash"])

    def _previous_recon(self, exp: str, t: int, attempt: int) -> ReconstructionResult | None:
        prev = sorted(int(e["logical_key"].split(":")[0][1:]) for e in self.store.entries(exp, "reconstruction_result")
                      if e["logical_key"].endswith(f":a{attempt}") and int(e["logical_key"].split(":")[0][1:]) < t)
        if not prev:
            return None
        got = self.r(exp, "F05").latest("reconstruction_result", f"t{prev[-1]}:a{attempt}")
        return got[1] if got else None  # type: ignore[return-value]

    def _write_outcome(self, exp: str, oc: SweepOutcome, bundle_ref: ArtifactRef, target_ref: ArtifactRef,
                       origin: str) -> list[str]:
        W = self.w(exp, "F05")
        t, a = oc.forward_run.up_to_tick, oc.forward_run.attempt
        o_fwd = origin if oc.forward is not None else "SYNTHETIC"
        o_inv = origin if oc.inverse is not None else "SYNTHETIC"
        W.put("sweep_run", oc.forward_run, f"fwd:t{t}:a{a}", t, (bundle_ref,), o_fwd)
        W.put("sweep_run", oc.inverse_run, f"inv:t{t}:a{a}", t, (bundle_ref, target_ref), o_inv)
        if oc.forward is not None:
            W.put("forward_result", oc.forward, f"fwd:t{t}:a{a}", t, (bundle_ref,), origin)
        if oc.inverse is not None:
            W.put("inverse_result", oc.inverse, f"inv:t{t}:a{a}", t, (bundle_ref, target_ref), origin)
        if oc.reconstruction is not None:
            r = W.put("reconstruction_result", oc.reconstruction, f"t{t}:a{a}", t,
                      (make_ref("forward_result", oc.forward), make_ref("inverse_result", oc.inverse)), origin)  # type: ignore[arg-type]
            for p in oc.proposals:
                W.put("recovery_proposal", p, p.proposal_id, t, (_ref(r),), origin)
        return [oc.forward_run.sweep_id, oc.inverse_run.sweep_id]

    def _sweep_tick(self, exp: str, t: int, attempt: int, adapter: EngineAdapter, origin: str,
                    slot_stage: StageName | None = None) -> tuple[str, list[str]]:
        got = self._bundle(exp, t)
        if got is None:
            err = _err(ErrorCodeC.CONTEXT_INCOMPLETE, FieldId.F04, f"no bundle for t{t} (all profiles exhausted)",
                       RecoveryAction.RESERIALIZE, t)
            self.stage(exp, StageName.FORWARD, ExecutionStatus.BLOCKED, t, err)
            self.stage(exp, StageName.INVERSE, ExecutionStatus.BLOCKED, t, err)
            for st, d in ((StageName.FORWARD, SweepDirection.FORWARD), (StageName.INVERSE, SweepDirection.INVERSE)):
                self._slot(exp, slot_stage or st, ExecutionStatus.BLOCKED, t, d, attempt, err)
            return "BLOCKED", []
        bundle, bref = got
        target, tref = self._target(exp)
        ed = self.edef(exp)
        oc = run_sweeps(adapter, bundle, bref, target, tref, attempt, ed.adapter.merge_policy,
                        self._previous_recon(exp, t, attempt))
        ids = self._write_outcome(exp, oc, bref, tref, origin)
        for st, run in ((StageName.FORWARD, oc.forward_run), (StageName.INVERSE, oc.inverse_run)):
            if run.execution_status is not ExecutionStatus.COMPLETED:
                self.stage(exp, st, run.execution_status, t, run.error)
            self._slot(exp, slot_stage or st, run.execution_status, t, run.direction, attempt, run.error)
        if oc.reconstruction is None:
            return "BLOCKED", ids
        return "OK", ids

    def _sweeps(self, exp: str) -> None:
        adapter = self.adapter(exp)
        origin = _origin(adapter)
        self.stage(exp, StageName.FORWARD, ExecutionStatus.RUNNING)
        self.stage(exp, StageName.INVERSE, ExecutionStatus.RUNNING)
        res = [self._sweep_tick(exp, t, 0, adapter, origin)[0] for t in self.sweep_ticks(exp)]
        final = ExecutionStatus.COMPLETED if all(r == "OK" for r in res) else \
            (ExecutionStatus.BLOCKED if all(r == "BLOCKED" for r in res) else ExecutionStatus.PARTIAL)
        for st in (StageName.FORWARD, StageName.INVERSE, StageName.MERGE):
            self.stage(exp, st, final)

    def _stability(self, exp: str) -> None:
        ed = self.edef(exp)
        if not ed.stability.enabled:
            return
        t = self.stability_tick(exp)
        if t is None:
            self.stage(exp, StageName.STABILITY, ExecutionStatus.BLOCKED,
                       error=_err(ErrorCodeC.METRIC_UNDEFINED, FieldId.F05, "no reconstructed tick for the stability run",
                                  RecoveryAction.RESWEEP))
            return
        adapter = self.adapter(exp)
        self.stage(exp, StageName.STABILITY, ExecutionStatus.RUNNING, t)
        r, _ = self._sweep_tick(exp, t, 1, adapter, _origin(adapter), StageName.STABILITY)
        self.stage(exp, StageName.STABILITY, ExecutionStatus.COMPLETED if r == "OK" else ExecutionStatus.BLOCKED, t)

    def stability_tick(self, exp: str) -> int | None:
        ed = self.edef(exp)
        if ed.stability.tick is not None:
            return ed.stability.tick
        done = [int(e["logical_key"].split(":")[0][1:]) for e in self.store.entries(exp, "reconstruction_result")
                if e["logical_key"].endswith(":a0")]
        return max(done) if done else None

    def _preserve_engine_outputs(self, exp: str, original: str) -> None:
        """PRESERVED_ENGINE replay (K-23): F05 outputs of the original are carried over unchanged."""
        self.stage(exp, StageName.FORWARD, ExecutionStatus.RUNNING)
        W = self.w(exp, "F05")
        R5 = self.r(exp, "F05")  # reads of the original with F05's capability, logged in the replay (FB-22, C-09)
        for t in ("sweep_run", "forward_result", "inverse_result", "reconstruction_result", "recovery_proposal"):
            for e in R5.entries(t, original):
                p = R5.get(e["artifact_id"], t)
                prov = e["provenance"]
                refs = tuple(ArtifactRef.model_validate_json(json.dumps(r)) for r in prov["source_refs"])
                W.put(t, p, e["logical_key"], e["tick"], refs, prov["data_origin"])
        for st in (StageName.FORWARD, StageName.INVERSE, StageName.MERGE):
            last = [x for x in self.store.stage_events(original) if x.stage is st]
            self.stage(exp, st, last[-1].status if last else ExecutionStatus.COMPLETED)
        stab = [x for x in self.store.stage_events(original) if x.stage is StageName.STABILITY]
        if stab:
            self.stage(exp, StageName.STABILITY, stab[-1].status, stab[-1].tick)

    # ---- F06 ----------------------------------------------------------------------------------------------
    def _evaluate(self, exp: str) -> None:
        self.stage(exp, StageName.EVALUATION, ExecutionStatus.RUNNING)
        R6 = self.r(exp, "F06")
        d = self.definition_payloads(exp, "F06")
        ed = self.edef(exp)
        states: list[ActualState] = []
        for e in sorted(R6.entries("actual_state"), key=lambda e: e["tick"]):
            states.append(R6.get(e["artifact_id"], "actual_state"))  # type: ignore[arg-type]
        bundles: dict[int, ObservationBundle] = {}
        refs: list[ArtifactRef] = []
        for e in R6.entries("observation_bundle"):
            got = R6.latest("observation_bundle", e["logical_key"])
            assert got is not None
            bundles[int(e["logical_key"][1:])] = got[1]  # type: ignore[assignment]
        recs: dict[tuple[int, int], ReconstructionResult] = {}
        origins: set[str] = set()
        for e in R6.entries("reconstruction_result"):
            got = R6.latest("reconstruction_result", e["logical_key"])
            assert got is not None
            tk, ak = e["logical_key"].split(":")
            recs[(int(tk[1:]), int(ak[1:]))] = got[1]  # type: ignore[assignment]
            origins.add(got[0]["provenance"]["data_origin"])
        if self.is_s1(exp):  # COR-09: provenance and origin only from the selected inputs (v1.1 10.7)
            sel = select_inputs({t: R6.entries(t) for t in ("actual_state", "observation_record", "observation_bundle",
                                                            "reconstruction_result")},
                                self.sweep_ticks(exp), self.stability_tick(exp) if ed.stability.enabled else None)
            refs = [ArtifactRef(artifact_id=a, artifact_type=t, content_hash=h) for a, t, h in sel.selected]
            origins = set(sel.origins)
            self.store.meta(exp, {"metric_input_selection": {"rule": sel.rule, "selected": len(sel.selected),
                                                              "expected_missing": list(sel.expected_missing)}})
        else:
            for t in ("actual_state", "observation_record", "observation_bundle", "reconstruction_result"):
                for e in R6.entries(t):
                    refs.append(ArtifactRef(artifact_id=e["artifact_id"], artifact_type=t, content_hash=e["content_hash"]))
        origin = DataOrigin.IMPORTED if "IMPORTED" in origins else DataOrigin.ENGINE if "ENGINE" in origins else \
            DataOrigin.FIXTURE if "FIXTURE" in origins else DataOrigin.SYNTHETIC
        scn = d["scenario_definition"]
        assert isinstance(scn, ScenarioDefinition)
        blocked = [x.error for x in self.store.stage_events(exp)
                   if x.error is not None and x.stage in (StageName.FORWARD, StageName.INVERSE)]
        inp = EvaluationInputs(topology=d["immutable_topology"], governance=d["governance_definition"],  # type: ignore[arg-type]
                               weight_set=d["weight_set"], config=d["observation_config"],  # type: ignore[arg-type]
                               metric_config=ed.metric_config, states=states, bundles=bundles, reconstructions=recs,
                               sweep_ticks=self.sweep_ticks(exp), stability_tick=self.stability_tick(exp)
                               if ed.stability.enabled else None,
                               service_functions=scn.service_function_refs,
                               annotations=d.get("consistency_annotation_set"),  # type: ignore[arg-type]
                               input_refs=tuple(refs), data_origin=origin, extra_errors=tuple(e for e in blocked if e))
        out = evaluate_experiment(inp)
        W = self.w(exp, "F06")
        for rs in out.rule_sets:
            W.put("rule_evaluation_set", rs, f"{rs.space.value}:t{rs.tick}", rs.tick,
                  (make_ref("governance_definition", d["governance_definition"]),))
        W.put("evaluation_report", out.report, "report", None, tuple(refs[:0]), origin.value)
        self.stage(exp, StageName.EVALUATION, out.report.execution_status)
        self._slot(exp, StageName.EVALUATION, out.report.execution_status)

    # ---- control operations (endpoints #15, #16, #17, #18, #19) -------------------------------------------
    def resweep(self, exp: str, ticks: list[int] | None = None) -> list[str]:
        plan = self.sweep_ticks(exp)
        if ticks is not None:
            if not isinstance(ticks, list) or not all(isinstance(t, int) and not isinstance(t, bool) for t in ticks):
                raise CiraError(ErrorCode.SCHEMA_VIOLATION, "ticks must be a list of integers", field="F05")
            if not ticks:  # ticks = [] ⇒ NOT_APPLICABLE: nothing to do, no events (FB-26, v1.1 11.2)
                return []
            bad = sorted(set(ticks) - set(plan))
            if bad:
                raise CiraError(ErrorCode.SCHEMA_VIOLATION, f"ticks outside the planned sweep ticks: {bad}", field="F05",
                                details=tuple(("ticks", f"t{t} not planned") for t in bad))
        adapter = self.adapter(exp)
        s1 = self.is_s1(exp)
        ids: list[str] = []
        with self._exp_lock(exp):
            self.stage(exp, StageName.FORWARD, ExecutionStatus.RUNNING)
            for t in (sorted(set(ticks)) if ticks else plan):
                used = [int(e["logical_key"].split(":a")[1]) for e in self.store.entries(exp, "sweep_run")
                        if e["logical_key"].startswith(f"fwd:t{t}:")]
                attempt = (max(used) + 1) if used else 0
                if s1:  # 0 = plan, 1 = stability, ≥ 2 = manual repetitions (v1.1 10.8, C-18)
                    attempt = max(attempt, 2)
                ids += self._sweep_tick(exp, t, attempt, adapter, _origin(adapter))[1]
            for st in (StageName.FORWARD, StageName.INVERSE, StageName.MERGE):
                self.stage(exp, st, ExecutionStatus.COMPLETED)
            self._evaluate(exp)
        return ids

    def import_results(self, exp: str, doc: dict[str, Any]) -> list[ArtifactRef]:
        d = validate_document(doc)
        t, a = d["tick"], d["attempt"]
        adapter = self.adapter(exp, {(t, a): d})
        with self._exp_lock(exp):
            before = {e["artifact_id"] for e in self.store.entries(exp)}
            status, _ = self._sweep_tick(exp, t, a, adapter, "IMPORTED")
            if status != "OK":
                raise CiraError(ErrorCode.IMPORT_INVALID, f"imported result for t{t} could not be applied", field="F05")
            for st in (StageName.FORWARD, StageName.INVERSE, StageName.MERGE):
                self.stage(exp, st, ExecutionStatus.COMPLETED, t)
            self._evaluate(exp)
            return [ArtifactRef(artifact_id=e["artifact_id"], artifact_type=e["artifact_type"],
                                content_hash=e["content_hash"]) for e in self.store.entries(exp)
                    if e["artifact_id"] not in before and e["artifact_type"] in
                    ("sweep_run", "forward_result", "inverse_result", "reconstruction_result", "recovery_proposal")]

    def _emulate(self, exp: str) -> None:
        self.stage(exp, StageName.EMULATION, ExecutionStatus.RUNNING)
        d2 = self.definition_payloads(exp, "F02")  # F01 → F02: governance re-validated against the stored topology
        validate_governance(d2["governance_definition"], d2["topology_definition"])  # type: ignore[arg-type]
        d = self.definition_payloads(exp, "F03")
        scn, itopo, gov = d["scenario_definition"], d["immutable_topology"], d["governance_definition"]
        assert isinstance(scn, ScenarioDefinition) and isinstance(itopo, ImmutableTopology)
        assert isinstance(gov, GovernanceDefinition)
        emu = run_scenario(scn, itopo, gov)
        scn_ref = make_ref("scenario_definition", scn)
        W = self.w(exp, "F03")
        for st in emu.states:
            W.put("actual_state", st, f"t{st.tick}", st.tick, (scn_ref,))
        for ev in emu.events:
            W.put("event_record", ev, f"s{ev.seq}", ev.tick, (scn_ref,))
        self.stage(exp, StageName.EMULATION, ExecutionStatus.COMPLETED)
        self._slot(exp, StageName.EMULATION, ExecutionStatus.COMPLETED)

    def _observe(self, exp: str) -> None:
        self.stage(exp, StageName.OBSERVATION, ExecutionStatus.RUNNING)
        d = self.definition_payloads(exp, "F04")
        cfg, itopo, gov = d["observation_config"], d["immutable_topology"], d["governance_definition"]
        assert isinstance(cfg, ObservationConfig) and isinstance(itopo, ImmutableTopology)
        assert isinstance(gov, GovernanceDefinition)
        R4 = self.r(exp, "F04")
        states: list[ActualState] = []
        for e in sorted(R4.entries("actual_state"), key=lambda e: e["tick"]):
            s = R4.get(e["artifact_id"], "actual_state")
            assert isinstance(s, ActualState)
            states.append(s)
        run = observe(cfg, itopo, gov, states)
        W = self.w(exp, "F04")
        key = _key(cfg, "config_id")
        cfg_ref, topo_ref, gov_ref = make_ref("observation_config", cfg), make_ref("immutable_topology", itopo), \
            make_ref("governance_definition", gov)
        W.put("observable_topology", run.observable_topology, key, None, (cfg_ref, topo_ref))
        W.put("observable_rules", run.observable_rules, key, None, (cfg_ref, gov_ref))
        partial = False
        for to in run.ticks:
            for er in to.errors:
                self.stage(exp, StageName.OBSERVATION, ExecutionStatus.PARTIAL if to.bundle is None else
                           ExecutionStatus.RUNNING, to.tick, er)
            reg = run.register_at(to.tick)
            W.put("source_register", reg, f"t{to.tick}", to.tick, (cfg_ref,))
            if to.bundle is None:
                partial = True
                continue
            benv = W.put("observation_bundle", to.bundle, f"t{to.tick}", to.tick, (topo_ref, gov_ref, cfg_ref))
            st_refs = tuple(make_ref("actual_state", states[k]) for k in sorted(set(to.state_ticks) | {to.tick}))
            rec = ObservationRecord(bundle_ref=_ref(benv), tick=to.tick, actual_state_refs=st_refs,
                                    observation_config_ref=cfg_ref)
            W.put("observation_record", rec, f"t{to.tick}", to.tick, (_ref(benv), cfg_ref) + st_refs)
        self.stage(exp, StageName.OBSERVATION, ExecutionStatus.PARTIAL if partial else ExecutionStatus.COMPLETED)
        self._slot(exp, StageName.OBSERVATION, ExecutionStatus.PARTIAL if partial else ExecutionStatus.COMPLETED)

    # ---- status projection (K-35, D-24) ---------------------------------------------------------------
    def status(self, exp: str) -> ExecutionStatus:
        evs = self.store.stage_events(exp)
        if not evs:
            raise CiraError(ErrorCode.NOT_FOUND, f"experiment {exp} not found", subjects=(exp,))
        last: dict[StageName, ExecutionStatus] = {}
        for e in evs:
            last[e.stage] = e.status
        vals = set(last.values())
        if ExecutionStatus.FAILED in vals:
            return ExecutionStatus.FAILED
        if ExecutionStatus.RUNNING in vals or ExecutionStatus.CREATED in vals:
            return ExecutionStatus.RUNNING
        if ExecutionStatus.BLOCKED in vals and not self._has_reconstruction(exp):
            return ExecutionStatus.BLOCKED
        if ExecutionStatus.BLOCKED in vals or ExecutionStatus.PARTIAL in vals:
            return ExecutionStatus.PARTIAL
        return ExecutionStatus.COMPLETED if self._complete(last) else ExecutionStatus.RUNNING

    def _has_reconstruction(self, exp: str) -> bool:
        return bool(self.store.entries(exp, "reconstruction_result"))

    def _complete(self, last: dict[StageName, ExecutionStatus]) -> bool:
        return all(s in last for s in self.required_stages())

    def required_stages(self) -> tuple[StageName, ...]:
        return (StageName.DEFINITIONS, StageName.EMULATION, StageName.OBSERVATION, StageName.FORWARD,
                StageName.INVERSE, StageName.MERGE, StageName.EVALUATION)


def _origin(adapter: EngineAdapter) -> str:
    d = adapter.descriptor
    if d.kind is AdapterKind.IMPORT:
        return "IMPORTED"
    return "FIXTURE" if d.is_fixture else "ENGINE"


def _key(m: BaseModel, id_field: str) -> str:
    return f"{getattr(m, id_field)}@{getattr(m, 'version')}"


def _ref(env: Any) -> ArtifactRef:
    return ArtifactRef(artifact_id=env.artifact_id, artifact_type=env.artifact_type, content_hash=env.content_hash)


def _stage_of(e: CiraError) -> StageName:
    return {"F03": StageName.EMULATION, "F04": StageName.OBSERVATION, "F05": StageName.FORWARD,
            "F06": StageName.EVALUATION}.get(e.field or "", StageName.DEFINITIONS)


def experiment_payload_json(m: BaseModel) -> str:
    return json.dumps(m.model_dump(mode="json"), ensure_ascii=False)
