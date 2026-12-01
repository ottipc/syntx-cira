"""S₁.1 P0 — foundation tests (v1.1 17: ARCH, LEG, CANON, ST, MS, AUTH + store/jobs/S₀ hardening)."""

from __future__ import annotations

import ast
import hashlib
import importlib
import importlib.util
import json
import os
import stat
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.contracts.common import AdapterKind, ExecutionStatus, FieldId, load
from app.contracts.execution import JobState, JobTaskSpec
from app.contracts.f03 import ExperimentDefinition
from app.contracts.f05 import AdapterDescriptor, SweepOutput, TerminationRecord
from app.contracts.registry import ARTIFACT_TYPES, CONTRACT_VERSION, ENVELOPES
from app.contracts.registry_s1 import ALL_TYPES, S1_ARTIFACT_TYPES, schema_version_of
from app.contracts.status import SubjectStatus, aggregate_terminal, project_subject_status
from app.core.canon_s1 import CanonError, domain_hash, loads_strict
from app.core.hashing import content_hash
from app.execution import JobOutcome, JobQueue
from app.experiments.orchestrator import CreateRequest, Orchestrator
from app.identity import owner_token
from app.store import ArtifactStore, FieldWriter, capabilities
from app.syntx_adapter.protocol import AdapterResult
from app.syntx_adapter.sweep import run_sweeps
from tests.conftest import ROOT
from tests.s1._helpers import BASE, s1_experiment

S1 = pytest.mark.s1t
MATRIX = json.loads((ROOT / "contracts/coupling_matrix.json").read_text(encoding="utf-8"))
MATRIX_S1 = json.loads((ROOT / "contracts/coupling_matrix_s1.json").read_text(encoding="utf-8"))

# Git blob ids of the metric kernel at main 42f352f (S₀ baseline). MI-02: they never change in S₁.
METRIC_BLOBS = {
    "m01": "95635fdfe150ca780d3c2150f61b5b6b520f125e", "m02": "fd53782ed7ddd6eb316035a0fa2b1680e8bcab24",
    "m03": "6e52b2b3ddeca3ae73b9fd81806f2ea06e3e0205", "m04": "d2fac0d53f36a0a619983d8e86173c6680f85373",
    "m05": "46ad44ee5a4aa0b3a83c4dfb6854bebc4f5933fd", "m06": "a407f3c8b9bdf56692d84d8086dadcd88b4aadb9",
    "m07": "a3a50de11aa0d5299065eef7d6e15c001b244355", "m08": "d66482291638499ce4dceb5b2e6764f576086ea2",
    "m09": "5a70532074718a7d47af391773b941c59c9746af", "m10": "b98f6884242c7046c8f024e4c97620dabe1aa2df",
    "m11": "919ce3a15803f2679e2f129d9206215a5be80d28", "spaces": "03de4b44910a40591d0503148a7081c4cebad78e",
    "matching": "6f01257375cefe7f9059ca219e3fca91f9da5022", "aggregation": "f0ff7b5e0d1bb05419a4bcaaebfa48293014e593",
    "views": "403521b72e4225ec68aad1d9c5b20b772e200b8a", "definitions": "5fea93708e3c15eea4d539fed1282754cb527ada",
    "evaluate": "b41a2dc02d21e7c9f9a7d868175267b7a3b5b1c6",
}


def git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---- ARCH ------------------------------------------------------------------------------------------------
@S1("S1T-ARCH-01")
def test_s1_field_manifests_and_packages() -> None:
    assert MATRIX_S1["fields"] == ["F08", "F09", "F10"]
    assert {f.value for f in FieldId} >= {"F08", "F09", "F10"}
    assert MATRIX["fields"] == [f"F0{i}" for i in range(1, 8)], "S₀ matrix (and /fields) stays unchanged"
    for fid in MATRIX_S1["fields"]:
        man = json.loads((ROOT / f"contracts/fields/{fid}.field.json").read_text(encoding="utf-8"))
        assert man["package"] == MATRIX_S1["field_packages"][fid]
        importlib.import_module(man["package"])
    src = (ROOT / "backend/tests/architecture/test_boundaries.py").read_text(encoding="utf-8")
    assert "ALL_FIELDS" in src and '[f"F0{i}" for i in range(1, 8)]' not in src, "TX01 parametrised over the matrices"


@S1("S1T-ARCH-02")
def test_s1_contract_modules_type_isolation() -> None:
    # v1.1 02.3 L1: contracts/execution.py imports f05_live (P3: ModelEvidence), never the other way round
    allowed = {"common", "s1_common", "f05", "f05_live", "events", "execution", "status", "registry"}
    for mod in ("s1_common", "events", "execution", "status"):
        tree = ast.parse((ROOT / f"backend/app/contracts/{mod}.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level == 1:
                assert (node.module or "").split(".")[0] in allowed, f"{mod} imports {node.module}"
            if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                assert not node.module.startswith("app."), f"{mod} imports {node.module}"
    live = ast.parse((ROOT / "backend/app/contracts/f05_live.py").read_text(encoding="utf-8"))
    live_mods = {n.module for n in ast.walk(live) if isinstance(n, ast.ImportFrom) and n.level == 1}
    assert live_mods <= {"common", "s1_common", "f04_public", "f05"}, live_mods
    # f05 (engine boundary) never imports S₁ execution or registry types
    f05 = ast.parse((ROOT / "backend/app/contracts/f05.py").read_text(encoding="utf-8"))
    mods = {n.module for n in ast.walk(f05) if isinstance(n, ast.ImportFrom)}
    assert not mods & {"execution", "registry_s1", "events", "s1_common"}


@S1("S1T-ARCH-03")
def test_importlinter_generated_from_both_matrices_and_kept() -> None:
    text = (ROOT / "backend/.importlinter").read_text(encoding="utf-8")
    for src in MATRIX_S1["import_rules"]:
        assert f"source_modules = {src}" in text
    adapter_block = text.split("source_modules = app.syntx_adapter")[1].split("[importlinter")[0]
    for forbidden in ("app.store", "app.execution", "app.experiments"):
        assert f"    {forbidden}\n" in adapter_block
    r = subprocess.run(["lint-imports", "--config", ".importlinter"], cwd=ROOT / "backend", capture_output=True,
                       text=True)
    assert r.returncode == 0 and "0 broken" in r.stdout, r.stdout[-2000:]


@S1("S1T-ARCH-04")
def test_capabilities_cover_all_types_and_s1_never_writes_s0_types() -> None:
    caps = capabilities()
    assert set(ALL_TYPES) == set(caps), "every registered type has a capability entry"
    for t, c in MATRIX_S1["capabilities"].items():
        if t in ARTIFACT_TYPES:
            assert not c.get("W"), f"S₁ matrix adds a writer to S₀ type {t}"
    for t in S1_ARTIFACT_TYPES:
        assert len(caps[t]["W"]) == 1, f"{t} needs exactly one writer"
    pairs = [[c[0], c[1]] for c in MATRIX_S1["couplings"]]
    for fc in MATRIX_S1["forbidden_couplings"]:
        assert fc[:2] not in pairs
    assert len(MATRIX["couplings"]) + len(MATRIX_S1["couplings"]) == 38
    assert len(MATRIX["forbidden_couplings"]) + len(MATRIX_S1["forbidden_couplings"]) == 11


# ---- LEG -------------------------------------------------------------------------------------------------
@S1("S1T-LEG-01")
def test_metric_kernel_blob_identical_to_baseline() -> None:
    for name, blob in METRIC_BLOBS.items():
        assert git_blob(ROOT / f"backend/app/metrics/{name}.py") == blob, f"metrics/{name}.py changed (MI-02)"


@S1("S1T-LEG-02")
def test_s0_registry_versions_and_regression_bytes_with_s1_activity(tmp_path: Path) -> None:
    assert len(ARTIFACT_TYPES) == 27 and CONTRACT_VERSION == "1.0.2" and set(ENVELOPES) == set(ARTIFACT_TYPES)
    assert all(schema_version_of(t) == f"cira.{t}/1.0.2" for t in ARTIFACT_TYPES)
    spec = importlib.util.spec_from_file_location("fr", ROOT / "backend/scripts/freeze_regression.py")
    assert spec and spec.loader
    fr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fr)
    case = next(c for c in fr.cases() if c["name"] == "rg01_baseline")
    store = ArtifactStore(tmp_path)  # S₁ activity in the same data directory before the S₀ run
    q = JobQueue(store, start=False)
    q.submit(JobTaskSpec(kind="RUN", subject="exp:other"))
    assert fr.serialise(fr.build(case, tmp_path)) == fr.path_of(case).read_text(encoding="utf-8")


@S1("S1T-LEG-03")
def test_s0_export_ignores_s1_types_and_rejects_s1_experiments(tmp_path: Path) -> None:
    c = TestClient(create_app(tmp_path, background=False))
    e = c.post("/experiments", json={**BASE, "label": "x"}).json()["experiment_id"]
    before = c.get(f"/experiments/{e}/export").json()
    FieldWriter(ArtifactStore(tmp_path), FieldId.F08, e, "test").put(  # an S₁ type inside an S₀ index
        "job_event", load(S1_ARTIFACT_TYPES["job_event"], {"job_id": "job:x", "task": {"kind": "RUN", "subject": e},
                                                           "seq": 0, "state": "QUEUED", "at": "2026-12-01T00:00:00Z"}),
        "job:x:0", None)
    r = c.get(f"/experiments/{e}/export")
    assert r.status_code == 422
    orch, s1exp = s1_experiment(tmp_path / "s1")
    from app.experiments.bundle import build_bundle
    from app.experiments.control import Control
    ctl = Control(orch.store, background=False)
    b = build_bundle(orch.store, s1exp, ctl.definitions(s1exp))
    assert all(env.artifact_type in ARTIFACT_TYPES for env in b.artifacts)  # type: ignore[attr-defined]
    with pytest.raises(Exception):
        ctl.export(s1exp)
    assert before["bundle_hash"]


@S1("S1T-LEG-04")
def test_s0_stage_events_unchanged_and_v2_invisible(tmp_path: Path) -> None:
    orch, exp = s1_experiment(tmp_path)
    s0 = Orchestrator(ArtifactStore(tmp_path / "s0"))
    e0 = s0.create(CreateRequest(**BASE))
    s0.run(e0)
    kinds0 = [ev.stage for ev in s0.store.stage_events(e0)]
    kinds1 = [ev.stage for ev in orch.store.stage_events(exp)]
    assert kinds0 == kinds1, "S₀ stage event sequence is identical in S₁ mode"
    assert not s0.store.stage_events_v2(e0) and orch.store.stage_events_v2(exp)
    assert all(r.get("kind") != "stage_v2" for r in s0.store.index(e0))


# ---- CANON -----------------------------------------------------------------------------------------------
@S1("S1T-CAN-01")
def test_duplicate_keys_rejected() -> None:
    with pytest.raises(CanonError, match="duplicate"):
        loads_strict('{"a": 1, "b": {"c": 1, "c": 2}}')
    with pytest.raises(CanonError):
        loads_strict('{"a": NaN}')
    assert loads_strict('{"a": [1, {"b": 2}]}') == {"a": [1, {"b": 2}]}


@S1("S1T-CAN-02")
def test_nfc_key_collision_rejected() -> None:
    with pytest.raises(CanonError, match="NFC"):
        loads_strict('{"\\u00e9": 1, "e\\u0301": 2}')


@S1("S1T-CAN-03")
def test_domain_hash_separation_and_s0_hash_untouched() -> None:
    obj = {"x": [1, 2], "y": "z"}
    assert domain_hash("binding", "1", obj) != domain_hash("model_request", "1", obj)
    assert domain_hash("binding", "1", obj) != domain_hash("binding", "2", obj)
    assert domain_hash("binding", "1", obj) != content_hash(obj)
    assert domain_hash("binding", "1", obj) == domain_hash("binding", "1", {"y": "z", "x": [1, 2]})
    assert content_hash(obj) == "sha256:" + hashlib.sha256(b'{"x":[1,2],"y":"z"}').hexdigest()
    with pytest.raises(CanonError):
        domain_hash("a:b", "1", obj)


# ---- ST --------------------------------------------------------------------------------------------------
E = ExecutionStatus


@S1("S1T-ST-01")
def test_aggregate_terminal_table() -> None:
    assert aggregate_terminal([E.COMPLETED, E.COMPLETED]) is E.COMPLETED
    assert aggregate_terminal([E.COMPLETED, E.BLOCKED]) is E.PARTIAL
    assert aggregate_terminal([E.PARTIAL, E.FAILED]) is E.PARTIAL
    assert aggregate_terminal([E.FAILED, E.BLOCKED]) is E.FAILED
    assert aggregate_terminal([E.BLOCKED, E.BLOCKED]) is E.BLOCKED
    with pytest.raises(ValueError):
        aggregate_terminal([E.RUNNING])
    with pytest.raises(ValueError):
        aggregate_terminal([])


@S1("S1T-ST-02")
def test_subject_status_never_completed_with_open_slots(tmp_path: Path) -> None:
    assert project_subject_status([], {})[0] is SubjectStatus.NOT_APPLICABLE
    assert project_subject_status(["a", "b"], {"a": E.COMPLETED})[0] is SubjectStatus.QUEUED
    assert project_subject_status(["a", "b"], {"a": E.COMPLETED, "b": E.RUNNING})[0] is SubjectStatus.RUNNING
    assert project_subject_status(["a"], {"a": E.COMPLETED, "x": E.FAILED})[0] is SubjectStatus.COMPLETED
    assert project_subject_status(["a", "b"], {"a": E.COMPLETED}, interrupted=True)[0] is SubjectStatus.INTERRUPTED
    orch, exp = s1_experiment(tmp_path)
    status, counts = orch.status_s1(exp)
    assert status is SubjectStatus.COMPLETED and counts["not_started"] == 0
    plan = orch.store.slot_plans(exp)[0]["slots"]
    assert len(plan) == 2 + 2 * len(orch.sweep_ticks(exp)) + 2 + 1


@S1("S1T-ST-03")
def test_resweep_tick_check_422_and_empty_list_not_applicable(tmp_path: Path) -> None:
    c = TestClient(create_app(tmp_path, background=False))
    e = c.post("/experiments", json={**BASE, "sweep_schedule": {"mode": "EXPLICIT", "ticks": [1, 3]}}).json()[
        "experiment_id"]
    n_events = len(c.get(f"/experiments/{e}").json()["experiment"]["stage_status"])
    r = c.post(f"/experiments/{e}/sweeps", json={"ticks": [2]})
    assert r.status_code == 422 and r.json()["error"]["code"] == "SCHEMA_VIOLATION"
    r = c.post(f"/experiments/{e}/sweeps", json={"ticks": []})
    assert r.status_code == 202 and r.json()["sweep_ids"] == []
    assert len(c.get(f"/experiments/{e}").json()["experiment"]["stage_status"]) == n_events
    r = c.post(f"/experiments/{e}/sweeps", json={"ticks": [1]})  # t3 carries the S₀ stability run (a1)
    assert r.status_code == 202 and r.json()["sweep_ids"] == ["sweep:fwd:t1:a1", "sweep:inv:t1:a1"]


@S1("S1T-ST-04")
def test_cancelled_subject_counts_and_s1_resweep_attempts(tmp_path: Path) -> None:
    assert project_subject_status(["a", "b"], {}, cancelled=True)[0] is SubjectStatus.CANCELLED
    st, counts = project_subject_status(["a", "b"], {"a": E.COMPLETED}, cancelled=True)
    assert st is SubjectStatus.PARTIAL and counts == {"planned": 2, "terminal": 1, "running": 0, "not_started": 1}
    orch, exp = s1_experiment(tmp_path)
    ids = orch.resweep(exp, [2])
    assert ids == ["sweep:fwd:t2:a2", "sweep:inv:t2:a2"], "S₁ manual repetitions start at attempt 2 (C-18)"
    assert orch.status_s1(exp)[0] is SubjectStatus.COMPLETED, "slots outside the plan do not change the status"


# ---- MS --------------------------------------------------------------------------------------------------
def _report_inputs(orch: Orchestrator, exp: str) -> list[str]:
    e = orch.store.entries(exp, "evaluation_report")[-1]
    rep = orch.store.load_payload(e["artifact_id"], "evaluation_report")
    return sorted(next(x for x in orch.store.entries(exp) if x["artifact_id"] == r.artifact_id)["logical_key"]
                  for r in rep.inputs if r.artifact_type == "reconstruction_result")  # type: ignore[attr-defined]


@S1("S1T-MS-01")
def test_metric_inputs_are_exactly_the_selected_slots(tmp_path: Path) -> None:
    orch, exp = s1_experiment(tmp_path, stability_tick=5)
    keys = _report_inputs(orch, exp)
    assert keys == sorted([f"t{t}:a0" for t in orch.sweep_ticks(exp)] + ["t5:a1"])
    orch.resweep(exp, [2])  # attempt 2 exists afterwards but is not a metric input
    assert "t2:a2" in {e["logical_key"] for e in orch.store.entries(exp, "reconstruction_result")}
    assert _report_inputs(orch, exp) == keys
    s0 = Orchestrator(ArtifactStore(tmp_path / "s0"))
    e0 = s0.create(CreateRequest(**BASE))
    s0.run(e0)
    s0.resweep(e0, [2])
    assert "t2:a1" in _report_inputs(s0, e0), "S₀ keeps its provenance semantics (unchanged legacy behaviour)"


@S1("S1T-MS-02")
def test_selection_reports_expected_missing_and_origin_from_selection() -> None:
    from app.metrics.selection import select_inputs
    rec = lambda k, o: {"artifact_id": "art:" + hashlib.md5(k.encode()).hexdigest(), "artifact_type":  # noqa: E731
                        "reconstruction_result", "content_hash": "sha256:" + "0" * 64, "logical_key": k,
                        "provenance": {"data_origin": o}}
    sel = select_inputs({"reconstruction_result": [rec("t1:a0", "FIXTURE"), rec("t1:a7", "IMPORTED")]}, [1, 2], 1)
    assert sel.expected_missing == ("t2:a0", "t1:a1")
    assert sel.origins == frozenset({"FIXTURE"})


# ---- AUTH ------------------------------------------------------------------------------------------------
@S1("S1T-AUTH-01")
def test_owner_token_hash_only_rotation_and_file_mode(tmp_path: Path) -> None:
    assert not owner_token.configured(tmp_path)
    t1 = owner_token.create_or_rotate(tmp_path)
    raw = owner_token.token_path(tmp_path).read_text(encoding="utf-8")
    assert t1 not in raw and len(json.loads(raw)["sha256"]) == 64
    assert stat.S_IMODE(os.stat(owner_token.token_path(tmp_path)).st_mode) == 0o600
    assert owner_token.verify(tmp_path, t1) and not owner_token.verify(tmp_path, t1 + "x")
    t2 = owner_token.create_or_rotate(tmp_path)
    assert owner_token.verify(tmp_path, t2) and not owner_token.verify(tmp_path, t1)
    r = subprocess.run(["python3", str(ROOT / "tools/cira_admin.py"), "status"], capture_output=True, text=True,
                       env={**os.environ, "CIRA_DATA": str(tmp_path)})
    assert "configured" in r.stdout and "NOT" not in r.stdout


@S1("S1T-AUTH-02")
def test_without_owner_token_s0_is_open_and_s1_is_closed(tmp_path: Path) -> None:
    c = TestClient(create_app(tmp_path, background=False))
    assert c.post("/experiments", json=BASE).status_code == 202
    r = c.get("/s1/anything")
    assert r.status_code == 401 and r.json()["error"]["code"] == "UNAUTHENTICATED"
    assert c.get("/readiness").json()["checks"]["owner_token_configured"] is False


@S1("S1T-AUTH-03")
def test_with_owner_token_writes_need_it_reads_stay_open(tmp_path: Path) -> None:
    token = owner_token.create_or_rotate(tmp_path)
    c = TestClient(create_app(tmp_path, background=False))
    r = c.post("/experiments", json=BASE)
    assert r.status_code == 401 and r.json()["error"]["code"] == "UNAUTHENTICATED"
    assert c.post("/experiments", json=BASE, headers={"Authorization": "Bearer wrong"}).status_code == 401
    r = c.post("/experiments", json=BASE, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 202
    e = r.json()["experiment_id"]
    assert c.get(f"/experiments/{e}").status_code == 200 and c.get("/health").status_code == 200
    assert c.get("/s1/x").status_code == 401
    assert c.get("/s1/x", headers={"Authorization": f"Bearer {token}"}).status_code == 404  # authenticated, no route
    pre = c.options("/experiments", headers={"Origin": "http://127.0.0.1:5173", "Access-Control-Request-Method": "POST",
                                             "Access-Control-Request-Headers": "authorization,idempotency-key"})
    assert pre.status_code == 200 and "authorization" in pre.headers["access-control-allow-headers"].lower()


@S1("S1T-AUTH-04")
def test_recovery_decision_must_be_explicit(tmp_path: Path) -> None:
    c = TestClient(create_app(tmp_path, background=False))
    b = c.post("/experiments", json=BASE).json()["experiment_id"]
    body = {"experiment_id": b, "proposal_id": "prop:authorize_gate", "role_ref": "role:supervisor",
            "rationale": "test", "inputs": []}
    r = c.post("/recovery-variants", json=body)
    assert r.status_code == 422 and "decision" in r.json()["error"]["message"]


# ---- store transactions, configuration index -------------------------------------------------------------
@S1("S1T-STORE-01")
def test_transaction_is_all_or_nothing_for_readers(tmp_store: ArtifactStore) -> None:
    w = FieldWriter(tmp_store, FieldId.F08, None, "t")
    ev = lambda s: load(S1_ARTIFACT_TYPES["job_event"], {"job_id": "job:t", "task": {"kind": "RUN",  # noqa: E731
                        "subject": "exp:x"}, "seq": s, "state": "QUEUED", "at": "2026-12-01T00:00:00Z"})
    with tmp_store.transaction():
        w.put("job_event", ev(0), "job:t:0", None)
        w.put("job_event", ev(1), "job:t:1", None)
        assert len(tmp_store.config_entries("job_event")) == 2  # visible to the writer inside the transaction
    assert len(tmp_store.config_entries("job_event")) == 2
    idx = tmp_store.root / "config/index.jsonl"
    with idx.open("a", encoding="utf-8") as f:  # a transaction whose commit record never arrived (crash)
        f.write(json.dumps({"kind": "artifact", "txn": "txn:dead", "experiment_id": None, "artifact_id": "art:" +
                            "0" * 32, "artifact_type": "job_event", "logical_key": "job:t:9", "revision": 0,
                            "tick": None, "content_hash": "sha256:" + "0" * 64, "provenance": {}}) + "\n")
    assert len(tmp_store.config_entries("job_event")) == 2
    with pytest.raises(RuntimeError):
        with tmp_store.transaction():
            w.put("job_event", ev(2), "job:t:2", None)
            raise RuntimeError("abort")
    assert len(tmp_store.config_entries("job_event")) == 2, "aborted transaction leaves no index record"


@S1("S1T-STORE-02")
def test_experiment_free_artifacts_are_indexed_and_revisioned(tmp_store: ArtifactStore) -> None:
    w = FieldWriter(tmp_store, FieldId.F08, None, "t")
    mk = lambda st: load(S1_ARTIFACT_TYPES["job_event"], {"job_id": "job:r", "task": {"kind": "RUN",  # noqa: E731
                         "subject": "exp:x"}, "seq": 0, "state": st, "at": "2026-12-01T00:00:00Z"})
    a = w.put("job_event", mk("QUEUED"), "k", None)
    b = w.put("job_event", mk("QUEUED"), "k", None)
    c = w.put("job_event", mk("RUNNING"), "k", None)
    assert (a.revision, b.revision, c.revision) == (0, 0, 1)
    assert tmp_store.config_latest("job_event", "k")["revision"] == 1  # type: ignore[index]
    assert tmp_store.experiments() == [], "configuration index is not an experiment"
    assert a.schema_version == "cira.job_event/1.0.0"  # type: ignore[attr-defined]


# ---- jobs (FB-07 job path, v1.1 08.7) --------------------------------------------------------------------
@S1("S1T-JOB-01")
def test_job_lifecycle_events(tmp_store: ArtifactStore) -> None:
    q = JobQueue(tmp_store, workers=1)
    q.register("RUN", lambda ctx: JobOutcome(JobState.COMPLETED, counts=(("slots", 3),)))
    j = q.submit(JobTaskSpec(kind="RUN", subject="exp:a"))
    q.drain()
    time.sleep(0.05)
    assert [e.state for e in q.events(j)] == [JobState.QUEUED, JobState.RUNNING, JobState.COMPLETED]
    assert q.events(j)[-1].counts == (("slots", 3),)
    j2 = q.submit(JobTaskSpec(kind="VALIDATE", subject="exp:a"))
    q.drain()
    time.sleep(0.05)
    assert q.state(j2) is JobState.FAILED, "a task kind without a handler fails visibly"
    q.stop()


@S1("S1T-JOB-02")
def test_restart_marks_open_jobs_interrupted_and_resume_is_explicit(tmp_store: ArtifactStore) -> None:
    q1 = JobQueue(tmp_store, start=False)
    j = q1.submit(JobTaskSpec(kind="RUN", subject="exp:a"))
    q2 = JobQueue(tmp_store, workers=1)  # new process
    assert q2.recover_on_start() == [j] and q2.state(j) is JobState.INTERRUPTED
    assert q2.recover_on_start() == [], "idempotent"
    q2.register("RUN", lambda ctx: JobOutcome(JobState.COMPLETED))
    assert q2.resume(j)
    q2.drain()
    time.sleep(0.05)
    assert q2.state(j) is JobState.COMPLETED
    q2.stop()


@S1("S1T-JOB-03")
def test_cancel_queued_and_running_jobs(tmp_store: ArtifactStore) -> None:
    gate = threading.Event()
    q = JobQueue(tmp_store, workers=1)

    def slow(ctx: Any) -> JobOutcome:
        gate.wait(5)
        return JobOutcome(JobState.PARTIAL if ctx.cancelled else JobState.COMPLETED)
    q.register("RUN", slow)
    a = q.submit(JobTaskSpec(kind="RUN", subject="exp:a"))
    b = q.submit(JobTaskSpec(kind="RUN", subject="exp:b"))
    time.sleep(0.2)
    assert q.cancel(b) and q.state(b) is JobState.CANCELLED
    assert q.cancel(a)
    gate.set()
    q.drain()
    time.sleep(0.05)
    assert q.state(a) is JobState.CANCELLED and not q.cancel(a)
    q.stop()


# ---- S₀ hardening ----------------------------------------------------------------------------------------
class _MergingAdapter:
    """Adapter that returns an engine-merged output without declaring the merge capability."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        d = inner.descriptor.model_dump(mode="json")
        d["capabilities"]["merge"] = False
        self._d = load(AdapterDescriptor, d)

    @property
    def descriptor(self) -> AdapterDescriptor:
        return self._d

    def available(self) -> bool:
        return True

    def registry(self) -> None:
        return None

    def forward(self, bundle: Any, attempt: int) -> AdapterResult:
        return self.inner.forward(bundle, attempt)  # type: ignore[no-any-return]

    def inverse(self, bundle: Any, target: Any, attempt: int) -> AdapterResult:
        r = self.inner.inverse(bundle, target, attempt)
        return AdapterResult(output=r.output, steps=r.steps, termination=r.termination,
                             target_assessment=r.target_assessment, merged=r.output)


@S1("S1T-FB-20")
def test_merge_without_capability_rejects_the_direction(tmp_path: Path) -> None:
    orch = Orchestrator(ArtifactStore(tmp_path))
    e = orch.create(CreateRequest(**BASE))
    orch.run(e)
    bundle, bref = orch._bundle(e, 3)  # type: ignore[misc]
    target, tref = orch._target(e)
    oc = run_sweeps(_MergingAdapter(orch.adapter(e)), bundle, bref, target, tref, 0, orch.edef(e).adapter.merge_policy)
    assert oc.inverse_run.execution_status is ExecutionStatus.FAILED and oc.inverse is None
    assert oc.inverse_run.error is not None and oc.inverse_run.error.code.value == "CAPABILITY_VIOLATION"
    assert oc.forward_run.execution_status is ExecutionStatus.COMPLETED and oc.forward is not None
    assert oc.reconstruction is None, "no merge from a rejected output"
    ok = run_sweeps(orch.adapter(e), bundle, bref, target, tref, 0, orch.edef(e).adapter.merge_policy)
    assert ok.reconstruction is not None, "capable or non-merging adapters are unaffected"
    _ = (SweepOutput, TerminationRecord, AdapterKind)


@S1("S1T-FB-10")
def test_experiment_locks_are_released(tmp_path: Path) -> None:
    orch = Orchestrator(ArtifactStore(tmp_path))
    for _ in range(3):
        e = orch.create(CreateRequest(**BASE))
        orch.run(e)
        orch.resweep(e, [1])
    assert orch._locks == {}


@S1("S1T-FB-22")
def test_preserved_engine_replay_reads_through_the_f05_reader(tmp_path: Path) -> None:
    c = TestClient(create_app(tmp_path, background=False))
    e = c.post("/experiments", json=BASE).json()["experiment_id"]
    r = c.post(f"/experiments/{e}/replay", json={"mode": "PRESERVED_ENGINE"})
    assert r.status_code == 202
    rep = c.get(f"/experiments/{r.json()['experiment_id']}/replay-report").json()
    assert rep["report"]["verdict"] == "IDENTICAL"
    store = ArtifactStore(tmp_path)
    acc = [x for x in store.index(r.json()["experiment_id"]) if x.get("kind") == "access" and x["op"] == "R"
           and x["artifact_type"] == "sweep_run"]
    assert acc and all(x["field"] == "F05" for x in acc)
    assert not [x for x in store.index(e) if x.get("kind") == "access" and x["artifact_type"] == "sweep_run"
                and x["op"] == "R" and x["field"] == "F05"]
    _ = ExperimentDefinition
