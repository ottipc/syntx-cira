"""S₁.1 P3 — LIVE path with the `fake` provider (v1.1 07, 08, 10.1, 13.5; tests EIP, L5/L6, F05, EXEC).

CI never touches a network: every LIVE call goes through the fake provider's in-process transport, which simulates
each wire outcome the call protocol distinguishes.
"""

from __future__ import annotations

import json
import re
import threading
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.contracts.common import ErrorCodeC, ExecutionStatus, FieldId, load
from app.contracts.data import DatasetUseView
from app.contracts.execution import CallRecord, DispatchState, ExecutionLimits
from app.contracts.f05 import SweepDirection
from app.contracts.f05_live import (CallCorrelation, CompilerBindingView, DirectionResultDocument, EngineProfile,
                                    ProviderRequestRecord, TextPolicy)
from app.contracts.s1_common import ContentRef, DatasetOrigin, VersionedId
from app.core.errors import CiraError
from app.emulator import run_scenario
from app.execution.calls import make_key
from app.execution.ratelimit import RateLimiter
from app.execution.service import RunContext
from app.execution.vault import Vault
from app.experiments.orchestrator import CreateRequest, Orchestrator
from app.identity import owner_token
from app.observation import observe
from app.plugins.providers.fake import echo_document
from app.store import ArtifactStore, FieldWriter
from app.syntx_adapter.compiler import PromptCompiler, request_hash
from app.syntx_adapter.evidence import EvidenceValidator
from app.syntx_adapter.projection import EipError, _predicate, engine_input_projection
from app.syntx_adapter.transducer import OutputTransducer, TransduceError

from .test_p2_data_config import Api, fixture_library

S1 = pytest.mark.s1t
PROFILE = {"purpose": "P3 test profile", "forward_instructions": "Mandate: reconstruct the observed system.",
           "inverse_instructions": "Mandate: assess the target against the observations."}
SECRET = "sk-p3-never-stored-9f8e7d"
BASE = dict(scenario_id="scn:fx_base", observation_config_id="ocfg:fx_partial", target_definition_id="tgt:fx")
ISO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Api]:
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    data = tmp_path / "data"
    token = owner_token.create_or_rotate(data)
    yield Api(TestClient(create_app(data, background=False)), token, data)


def state(api: Api) -> Any:
    return api.c.app.state  # type: ignore[attr-defined]


_SNAP: dict[str, str] = {}


def snapshot(api: Api, weight_origin: str | None = None) -> str:
    lib = fixture_library(api)
    defs = {k: v["id"] for k, v in lib.items()}
    if weight_origin == "CUSTOMER":  # an authored customer weight set makes the whole snapshot CUSTOMER data
        ws = api.get("/s1/data/definitions/WEIGHT_SET/ws:fx_default").json()["revisions"][0]["native"]
        w = api.ok("/s1/data/definitions", {"kind": "WEIGHT_SET", "origin": "CUSTOMER",
                                             "payload": {**ws, "weight_set_id": "ws:cust"}})
        assert api.validate("WEIGHT_SET", w["id"]["id"], {"TOPOLOGY": defs["TOPOLOGY"]})["report"]["status"] == "VALID"
        assert api.freeze("WEIGHT_SET", w["id"]["id"]).status_code == 200
        defs["WEIGHT_SET"] = w["id"]
    s = api.ok("/s1/data/snapshots", {"label": "fx", "definitions": defs}, 202)["result"]["snapshot"]
    return s["snapshot_hash"]  # type: ignore[no-any-return]


def binding(api: Api, behaviour: str = "echo_valid", *, merge: bool = False, pinning: str = "PINNED",
            context_bound: str = "LOCAL_TOKENIZER", window: int | str = 200_000, max_out: int | str = 4000,
            params: dict[str, Any] | None = None, auth: str = "NONE", text_policy: str | None = None,
            customer_allowed: bool = False, family: str = "fake", rpm: int | None = None,
            model_id: str = "fake-model-1") -> dict[str, Any]:
    prov = {"label": "fake", "family_id": family, "endpoint": "http://fake.local" if family == "fake"
            else "http://127.0.0.1:9", "endpoint_class": "SELF_HOSTED", "auth_scheme": auth, "settings": {},
            "customer_data_allowed": customer_allowed}
    if rpm is not None:
        prov["rate_limit_rpm"] = rpm
    p = api.ok("/s1/ai/providers", prov)
    m = api.ok("/s1/ai/models", {"label": "M", "provider": p["id"], "model_id": model_id, "pinning": pinning,
                                 "context_window_tokens": window, "max_output_tokens": max_out,
                                 "context_bound": context_bound,
                                 "settings": {"behaviour": behaviour} if family == "fake" else {}})
    ps = api.ok("/s1/ai/parameter-sets", {"label": "P", "family_id": family,
                                          "values": params if params is not None else {"seed": 1}})
    prof = {**PROFILE, "merge_capability": merge}
    if text_policy is not None:
        prof["text_policy"] = text_policy
    pr = api.ok("/s1/ai/profiles", prof)
    cred = None
    if auth != "NONE":
        cred = api.ok("/s1/ai/credentials", {"provider": p["id"]["id"], "alias": "main", "secret": SECRET})
    b = api.ok("/s1/ai/bindings", {"provider": p["id"], "model": m["id"], "parameters": ps["id"], "profile": pr["id"],
                                   "credential": cred["id"] if cred else None})
    return {"binding": b, "provider": p, "model": m, "params": ps, "profile": pr, "cred": cred}


def config(api: Api, snap: str, bh: str, ticks: Any = (0, 1), stability: Any = "DISABLED") -> str:
    c = api.ok("/s1/experiments/configs", {"label": "live", "snapshot": snap, "adapter": "LIVE", "binding": bh,
                                           "sweep_ticks": list(ticks) if ticks != "ALL" else "ALL",
                                           "stability_tick": stability})
    return c["config"]["config_hash"]  # type: ignore[no-any-return]


def approve(api: Api, cfg: str, customer_data: bool = False, **limits: Any) -> str:
    lim = {"max_calls": 50, "max_output_tokens_total": 1_000_000, **limits}
    a = api.ok("/s1/experiments/approvals", {"subject": cfg, "limits": lim, "customer_data": customer_data,
                                             "rationale": "P3 test"})
    return a["approval"]["id"]  # type: ignore[no-any-return]


def live_run(api: Api, behaviour: str = "echo_valid", ticks: Any = (0, 1), stability: Any = "DISABLED",
             snap: str | None = None, limits: dict[str, Any] | None = None, **bkw: Any) -> dict[str, Any]:
    snap = snap or snapshot(api)
    b = binding(api, behaviour, **bkw)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks, stability)
    appr = approve(api, cfg, **(limits or {}))
    st = api.ok("/s1/experiments/start", {"config": cfg, "approval": appr}, 202)
    return {**st, "config": cfg, "approval": appr, "snapshot": snap, **b}


def prepared(api: Api, snap: str, b: dict[str, Any], cfg: str, appr: str) -> str:
    """An S₁ experiment created exactly like /s1/experiments/start does it, but not run yet (slot plan written)."""
    st = state(api)
    c = st.configs.get(cfg)
    defs, edef = st.configs.materialize(c, lambda s: "adcfg:none", lambda: None)
    exp = st.control.orch.create_from(defs, edef, s1=True)
    st.control.store.meta(exp, {"config_hash": cfg, "subject_hash": st.configs.ref(cfg).content_hash,
                                "approval": appr, "snapshot": snap, "dataset_origin": "SYNTHETIC",
                                "binding": b["binding"]["binding_hash"]})
    return exp  # type: ignore[no-any-return]


def calls(api: Api, exp: str) -> list[dict[str, Any]]:
    return api.get(f"/s1/exec/calls?experiment_id={exp}").json()  # type: ignore[no-any-return]


def slots(api: Api, exp: str) -> dict[tuple[str, Any], dict[str, Any]]:
    s = api.get(f"/s1/experiments/{exp}/status").json()
    return {(x["slot"]["stage"], x["slot"]["tick"]): x for x in s["slots"] if x["slot"]["direction"] != "INVERSE"} | \
        {(x["slot"]["stage"] + ":INV", x["slot"]["tick"]): x for x in s["slots"] if x["slot"]["direction"] == "INVERSE"}


def sweeps(api: Api, exp: str) -> set[str]:
    """Statuses of the sweep slots (the subject status aggregates emulation/observation/evaluation too, 11.1)."""
    s = api.get(f"/s1/experiments/{exp}/status").json()
    return {x["status"] for x in s["slots"] if x["slot"]["stage"] in ("FORWARD", "INVERSE", "STABILITY")}


def entries(api: Api, exp: str, t: str) -> list[dict[str, Any]]:
    return state(api).control.store.entries(exp, t)  # type: ignore[no-any-return]


def payload(api: Api, e: dict[str, Any], t: str) -> Any:
    return state(api).control.store.load_payload(e["artifact_id"], t)


def s0_world(scenario_patch: dict[str, str] | None = None) -> tuple[Any, Any, list[Any]]:
    """Pure S₀ pipeline (emulation + observation) for the fixture world, optionally with a patched Ω_A start."""
    import tempfile
    o = Orchestrator(ArtifactStore(Path(tempfile.mkdtemp())))
    defs, _ = o.build_definition(CreateRequest(**BASE))
    scn, it, gov, cfg = (defs["scenario_definition"], defs["immutable_topology"], defs["governance_definition"],
                         defs["observation_config"])
    if scenario_patch:
        init = tuple(x.model_copy(update={"value": scenario_patch[x.attribute_ref]})
                     if x.attribute_ref in scenario_patch else x for x in scn.initial_state)  # type: ignore[attr-defined]
        scn = scn.model_copy(update={"initial_state": init})
    emu = run_scenario(scn, it, gov)  # type: ignore[arg-type]
    run = observe(cfg, it, gov, emu.states)  # type: ignore[arg-type]
    return emu, defs["target_definition"], [x.bundle for x in run.ticks]


def profile(policy: TextPolicy = TextPolicy.OMIT_OPTIONAL_DISPLAY_LABELS) -> EngineProfile:
    return EngineProfile(id=VersionedId(id="eprof:t", revision=0), purpose="t", forward_instructions="fwd",
                         inverse_instructions="inv", text_policy=policy)


VIEW = CompilerBindingView(binding_hash="sha256:" + "0" * 64, family_id="fake", model_id="fake-model-1",
                           parameters={"seed": 1}, profile=ContentRef(artifact_type="engine_profile",
                                                                      schema_version="cira.engine_profile/1.0.0",
                                                                      content_hash="sha256:" + "1" * 64,
                                                                      locator="art:" + "2" * 64))


# ---- EIP ---------------------------------------------------------------------------------------------------
@S1("S1T-EIP-01")
def test_eip_is_a_typed_whitelist() -> None:
    _, tgt, bundles = s0_world()
    b = bundles[3]
    eip = engine_input_projection(b, None, SweepDirection.FORWARD, profile())
    assert set(eip) == {"eip_version", "direction", "up_to_tick", "topology", "rules", "contexts", "source_register"}
    assert set(eip["topology"]) == {"nodes", "relations", "value_domains"}
    assert all(set(n) == {"node_id", "node_type", "version", "attributes"} for n in eip["topology"]["nodes"])
    assert all(set(a) == {"attribute_id", "name", "domain_ref", "applicability"}
               for n in eip["topology"]["nodes"] for a in n["attributes"])
    assert all(set(c) == {"sequence", "tick", "observations"} for c in eip["contexts"])
    assert all(set(o) == {"observation_id", "source_id", "tick", "observed_at_tick", "attribute_ref", "status",
                          "value", "references"} for c in eip["contexts"] for o in c["observations"])
    assert [c["sequence"] for c in eip["contexts"]] == [c.sequence for c in b.contexts], "ordered as F04 serialised"
    obs_b = [o.observation_id for c in b.contexts for o in c.observations]
    assert [o["observation_id"] for c in eip["contexts"] for o in c["observations"]] == obs_b, "F05 reduces nothing"
    inv = engine_input_projection(b, tgt, SweepDirection.INVERSE, profile())
    assert set(inv) - set(eip) == {"target"}
    assert all(set(g) == {"goal_id", "subject_ref", "property", "rule_ref", "value"} for g in inv["target"]["goals"])
    with pytest.raises(EipError):
        engine_input_projection(b, tgt, SweepDirection.FORWARD, profile())
    with pytest.raises(EipError):
        _predicate(object())  # an unknown predicate variant is a rejection, never a silent drop


@S1("S1T-EIP-02")
def test_model_request_excludes_ids_hashes_and_secrets(api: Api) -> None:
    r = live_run(api, auth="BEARER")
    exp = r["experiment_id"]
    reqs = [payload(api, e, "provider_request") for e in entries(api, exp, "provider_request")]
    assert reqs
    store = state(api).control.store
    forbidden = [exp, r["binding"]["binding_hash"], r["approval"], r["config"], SECRET, "sha256:", "art:", "exp:",
                 "bundle_key", "budget_usage", "serialization_profile", "context_version", "authored_by", "cred:",
                 "runappr:", "job:"]
    fake = state(api).plugins.provider("fake")
    for p in reqs:
        text = json.dumps(p.model_request.model_dump(mode="json"), ensure_ascii=False)
        wire = fake.to_wire(p.model_request, store.load_payload(store.config_entries("provider_config")[-1][
            "artifact_id"], "provider_config"), store.load_payload(store.config_entries("model_config")[-1][
                "artifact_id"], "model_config"))
        for f in forbidden:
            assert f not in text, f
            assert f.encode() not in wire.body
            assert all(f not in v for _, v in wire.headers), f
        kinds = [(m.role, m.kind) for m in p.model_request.messages]
        assert kinds == [("system", "INSTRUCTION"), ("user", "DATA_JSON")]
        data = json.loads(p.model_request.messages[1].content)
        assert data["eip_version"] == "eip/1"
        assert "obs:" not in p.model_request.messages[0].content, "data never interpolated into instructions"


@S1("S1T-EIP-03")
def test_text_policy_is_a_profile_condition_in_the_binding_hash(api: Api) -> None:
    _, tgt, bundles = s0_world()
    full = engine_input_projection(bundles[2], tgt, SweepDirection.INVERSE, profile(TextPolicy.FULL_PUBLIC_DECLARATION))
    omit = engine_input_projection(bundles[2], tgt, SweepDirection.INVERSE, profile())
    assert all("label" in n for n in full["topology"]["nodes"]) and all("label" not in n for n in omit["topology"]["nodes"])
    assert any("description" in r for r in full["rules"]) and all("description" not in r for r in omit["rules"])
    assert {n["node_id"] for n in full["topology"]["nodes"]} == {n["node_id"] for n in omit["topology"]["nodes"]}
    c = PromptCompiler()
    assert request_hash(c.compile(full, SweepDirection.INVERSE, profile(TextPolicy.FULL_PUBLIC_DECLARATION), VIEW)) \
        != request_hash(c.compile(omit, SweepDirection.INVERSE, profile(), VIEW))
    a = binding(api, text_policy="FULL_PUBLIC_DECLARATION")["binding"]["binding_hash"]
    b = binding(api, text_policy="OMIT_OPTIONAL_DISPLAY_LABELS")["binding"]["binding_hash"]
    assert a != b, "INV-12: the text policy is part of the binding hash (via the profile revision)"


# ---- L5 / L6 -----------------------------------------------------------------------------------------------
@S1("S1T-L5-01")
def test_noninterference_unobserved_ground_truth_change_keeps_request_hash() -> None:
    emu, tgt, bundles = s0_world()
    emu2, _, bundles2 = s0_world({"attr:n10/state": "NOMINAL"})
    assert emu.states != emu2.states, "Ω_A differs"
    c = PromptCompiler()
    for b1, b2 in zip(bundles, bundles2):
        assert b1 == b2, "precondition A ~obs A′: equal public bundles"
        for d, t in ((SweepDirection.FORWARD, None), (SweepDirection.INVERSE, tgt)):
            e1, e2 = engine_input_projection(b1, t, d, profile()), engine_input_projection(b2, t, d, profile())
            assert request_hash(c.compile(e1, d, profile(), VIEW)) == request_hash(c.compile(e2, d, profile(), VIEW))


@S1("S1T-L6-01")
def test_forward_and_inverse_are_separate_requests(api: Api) -> None:
    r = live_run(api, ticks=(1,))
    reqs = {payload(api, e, "provider_request").correlation.direction: payload(api, e, "provider_request")
            for e in entries(api, r["experiment_id"], "provider_request")}
    f, i = reqs[SweepDirection.FORWARD], reqs[SweepDirection.INVERSE]
    fe, ie = (json.loads(x.model_request.messages[1].content) for x in (f, i))
    assert "target" not in fe and "target" in ie and fe["direction"] == "FORWARD" and ie["direction"] == "INVERSE"
    assert f.request_hash != i.request_hash and f.engine_input_hash != i.engine_input_hash
    assert f.model_request.messages[0].content != i.model_request.messages[0].content
    cs = calls(api, r["experiment_id"])
    assert len(cs) == 2 and {c["call_key"]["direction"] for c in cs} == {"FORWARD", "INVERSE"}


@S1("S1T-L6-02")
def test_adapter_and_compiler_are_stateless() -> None:
    _, tgt, bundles = s0_world()
    c = PromptCompiler()

    def h(d: SweepDirection, t: Any, b: Any) -> str:
        return request_hash(c.compile(engine_input_projection(b, t, d, profile()), d, profile(), VIEW))
    first = [h(SweepDirection.INVERSE, tgt, bundles[2]), h(SweepDirection.FORWARD, None, bundles[2])]
    again = [h(SweepDirection.INVERSE, tgt, bundles[2]), h(SweepDirection.FORWARD, None, bundles[2])]
    other_order = [h(SweepDirection.FORWARD, None, bundles[2]), h(SweepDirection.INVERSE, tgt, bundles[2])]
    assert first == again == other_order[::-1]
    assert h(SweepDirection.FORWARD, None, bundles[1]) != first[1], "each request carries only its own bundle"


# ---- F05 ---------------------------------------------------------------------------------------------------
def _echo(d: SweepDirection, tick: int = 3) -> tuple[dict[str, Any], dict[str, Any]]:
    _, tgt, bundles = s0_world()
    eip = engine_input_projection(bundles[tick], tgt if d is SweepDirection.INVERSE else None, d, profile())
    return eip, echo_document(eip)


def _corr(d: SweepDirection, tick: int = 3) -> CallCorrelation:
    return CallCorrelation(experiment_id="exp:t", direction=d, tick=tick, attempt=0)


@S1("S1T-F05-01")
def test_direction_document_is_strict() -> None:
    tr = OutputTransducer()
    _, doc = _echo(SweepDirection.FORWARD)
    assert isinstance(tr.to_document(json.dumps(doc), SweepDirection.FORWARD), DirectionResultDocument)
    for bad in ({**doc, "extra": 1},
                {**doc, "termination": {**doc["termination"], "steps_executed": "1"}},
                {**doc, "trace": [{k: v for k, v in s.items() if k != "step_id"} for s in doc["trace"]]},
                {**doc, "target_assessment": []}):
        out = tr.to_document(json.dumps(bad), SweepDirection.FORWARD)
        assert isinstance(out, TransduceError) and out.kind == "SCHEMA", bad
    _, inv = _echo(SweepDirection.INVERSE)
    no_ta = {k: v for k, v in inv.items() if k != "target_assessment"}
    assert tr.to_document(json.dumps(no_ta), SweepDirection.INVERSE).kind == "SCHEMA"  # type: ignore[union-attr]
    assert tr.to_document(json.dumps(inv), SweepDirection.FORWARD).kind == "DIRECTION"  # type: ignore[union-attr]


@S1("S1T-F05-02")
def test_evidence_validation() -> None:
    v = EvidenceValidator()
    tr = OutputTransducer()
    eip, doc = _echo(SweepDirection.INVERSE)
    ok = tr.to_document(json.dumps(doc), SweepDirection.INVERSE)
    assert isinstance(ok, DirectionResultDocument)
    assert v.validate(ok, eip, _corr(SweepDirection.INVERSE)) == ("VALID", ())
    det = next(i for i, x in enumerate(doc["output"]["values"]) if x["status"] == "DETERMINED")

    def mutate(fn: Any) -> tuple[str, tuple[tuple[str, str], ...]]:
        d = json.loads(json.dumps(doc))
        fn(d)
        parsed = tr.to_document(json.dumps(d), SweepDirection.INVERSE)
        assert isinstance(parsed, DirectionResultDocument), parsed
        return v.validate(parsed, eip, _corr(SweepDirection.INVERSE))
    other = next(s for s in json.loads(json.dumps(eip))["topology"]["value_domains"][0]["symbols"])
    cases = {
        "unknown reference": lambda d: d["output"]["values"][det].update(derived_from=["obs:invented"]),
        "observed value differs": lambda d: d["output"]["values"][det].update(
            value=next(s for dom in eip["topology"]["value_domains"] for s in dom["symbols"]
                       if s != d["output"]["values"][det]["value"]) or other),
        "unobservable attribute": lambda d: d["output"]["values"].append({"attribute_ref": "attr:n10/state",
                                                                         "status": "UNDETERMINED"}),
        "foreign goal": lambda d: d["target_assessment"].append({"goal_id": "goal:invented", "status": "MET"}),
        "execution-only termination": lambda d: d["termination"].update(reason="TRUNCATED"),
        "trace input not public": lambda d: d["trace"][0].update(input_refs=["exp:secret"]),
    }
    for name, fn in cases.items():
        status, vio = mutate(fn)
        assert status == "EVIDENCE_INVALID" and vio, name
    assert v.validate(ok, eip, _corr(SweepDirection.FORWARD))[0] == "EVIDENCE_INVALID", "correlation decides"


@S1("S1T-F05-03")
def test_transducer_never_repairs() -> None:
    tr = OutputTransducer()
    _, doc = _echo(SweepDirection.FORWARD)
    text = json.dumps(doc)
    assert tr.to_document("no json here", SweepDirection.FORWARD).kind == "NO_JSON"  # type: ignore[union-attr]
    assert tr.to_document(text + "\n" + text, SweepDirection.FORWARD).kind == "MULTIPLE_JSON"  # type: ignore[union-attr]
    assert tr.to_document(text[:-1] + ",}", SweepDirection.FORWARD).kind == "NO_JSON"  # type: ignore[union-attr]
    dup = text[:-1] + ', "direction": "FORWARD"}'
    assert tr.to_document(dup, SweepDirection.FORWARD).kind == "SCHEMA"  # type: ignore[union-attr]
    fenced = tr.to_document("Here it is:\n```json\n" + text + "\n```", SweepDirection.FORWARD)
    plain = tr.to_document(text, SweepDirection.FORWARD)
    assert isinstance(fenced, DirectionResultDocument) and fenced == plain, "located, not altered"
    lower = json.loads(text)
    lower["output"]["values"][0]["status"] = lower["output"]["values"][0]["status"].lower()
    assert tr.to_document(json.dumps(lower), SweepDirection.FORWARD).kind == "SCHEMA"  # type: ignore[union-attr]


@S1("S1T-F05-04")
def test_merge_guard_live(api: Api) -> None:
    snap = snapshot(api)
    r = live_run(api, "merged_output", ticks=(2,), snap=snap)
    exp = r["experiment_id"]
    runs = {payload(api, e, "sweep_run").direction: payload(api, e, "sweep_run") for e in entries(api, exp, "sweep_run")}
    assert runs[SweepDirection.FORWARD].execution_status is ExecutionStatus.COMPLETED
    inv = runs[SweepDirection.INVERSE]
    assert inv.execution_status is ExecutionStatus.FAILED and inv.error.code is ErrorCodeC.CAPABILITY_VIOLATION
    assert not entries(api, exp, "inverse_result") and not entries(api, exp, "reconstruction_result")
    lsr = [payload(api, e, "live_sweep_record") for e in entries(api, exp, "live_sweep_record")]
    assert {x.disposition for x in lsr} == {"ACCEPTED", "REJECTED_CAPABILITY"}
    r2 = live_run(api, "merged_output", ticks=(2,), snap=snap, merge=True)
    rec = [payload(api, e, "reconstruction_result") for e in entries(api, r2["experiment_id"], "reconstruction_result")]
    assert len(rec) == 1 and rec[0].merge.engine_merged is True


@S1("S1T-F05-05")
def test_model_evidence_per_attempt_and_one_live_sweep_record(api: Api) -> None:
    snap = snapshot(api)
    r = live_run(api, ticks=(0, 1), stability=1, snap=snap)
    exp = r["experiment_id"]
    lsr = [payload(api, e, "live_sweep_record") for e in entries(api, exp, "live_sweep_record")]
    runs = [payload(api, e, "sweep_run") for e in entries(api, exp, "sweep_run")]
    assert len(lsr) == len(runs) == 6, "two ticks × two directions + stability attempt 1 × two directions"
    assert {x.sweep_id for x in lsr} == {x.sweep_id for x in runs}
    assert {(x.correlation.attempt, x.correlation.tick) for x in lsr} == {(0, 0), (0, 1), (1, 1)}
    assert all(x.model_evidence.evidence_kind == "PINNED_ATTESTED" for x in lsr)  # type: ignore[union-attr]
    assert all(x.adapter.engine_version is None and x.adapter.kind.value == "LIVE" for x in runs)
    alias = live_run(api, ticks=(0,), snap=snap, pinning="ALIAS")
    assert {payload(api, e, "live_sweep_record").model_evidence.evidence_kind
            for e in entries(api, alias["experiment_id"], "live_sweep_record")} == {"CLAIM_REPORTED"}
    nor = live_run(api, "unreported_model", ticks=(0,), snap=snap)
    ev = [payload(api, e, "live_sweep_record").model_evidence for e in entries(api, nor["experiment_id"],
                                                                               "live_sweep_record")]
    assert {(x.evidence_kind, x.reported_model_id) for x in ev} == {("NOT_REPORTED", "UNKNOWN")}
    for t in ("live_sweep_record", "provider_request", "sweep_run", "reconstruction_result"):
        for e in entries(api, exp, t):
            assert not ISO.search(json.dumps(payload(api, e, t).model_dump(mode="json"))), f"wall clock in {t} (INV-11)"


@S1("S1T-F05-06")
def test_failed_branch_for_rejected_live_output(api: Api) -> None:
    snap = snapshot(api)
    for behaviour, code, disp in (("invalid_output", ErrorCodeC.OUTPUT_INVALID, "REJECTED_OUTPUT"),
                                  ("evidence_invalid", ErrorCodeC.EVIDENCE_INVALID, "REJECTED_EVIDENCE"),
                                  ("refuse", ErrorCodeC.MODEL_REFUSED, "REFUSED")):
        r = live_run(api, behaviour, ticks=(3,), snap=snap)
        exp = r["experiment_id"]
        runs = [payload(api, e, "sweep_run") for e in entries(api, exp, "sweep_run")]
        failed = [x for x in runs if x.execution_status is ExecutionStatus.FAILED]
        assert failed, behaviour
        for x in failed:
            assert x.termination.reason.value == "ERROR" and x.error.code is code, behaviour
        assert not entries(api, exp, "reconstruction_result"), "no result from a rejected output (INV-07)"
        assert entries(api, exp, "raw_response"), "the raw response stays"
        assert disp in {payload(api, e, "live_sweep_record").disposition
                        for e in entries(api, exp, "live_sweep_record")}
        assert r["status"] in ("FAILED", "PARTIAL")
    # S₀ adapters: an error without termination stays BLOCKED (unchanged S₀ branch)
    from tests.s1._helpers import s1_experiment
    import tempfile
    orch, exp0 = s1_experiment(Path(tempfile.mkdtemp()), adapter="LOCAL")
    assert {orch.store.load_payload(e["artifact_id"], "sweep_run").execution_status
            for e in orch.store.entries(exp0, "sweep_run")} == {ExecutionStatus.BLOCKED}


# ---- EXEC --------------------------------------------------------------------------------------------------
@S1("S1T-EXEC-01")
def test_no_send_without_approval_for_exactly_subject_plan_binding_credential(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api, auth="BEARER")
    cfg = config(api, snap, b["binding"]["binding_hash"])
    other = config(api, snap, b["binding"]["binding_hash"], ticks=(1,))
    r = api.post("/s1/experiments/start", {"config": cfg})
    assert r.status_code == 403 and r.json()["error"]["code"] == "NOT_APPROVED"
    appr_other = approve(api, other)
    r = api.post("/s1/experiments/start", {"config": cfg, "approval": appr_other})
    assert r.status_code == 403, "an approval covers exactly one plan hash"
    appr = approve(api, cfg)
    api.ok(f"/s1/experiments/approvals/{appr}/revoke", {})
    assert api.post("/s1/experiments/start", {"config": cfg, "approval": appr}).status_code == 403
    rejected = api.ok("/s1/experiments/approvals", {"subject": cfg, "limits": {"max_calls": 5,
                      "max_output_tokens_total": 9999}, "decision": "REJECTED", "rationale": "no"})
    assert rejected["effective_status"] == "REVOKED"
    # credential rotation after the approval: unsent calls are refused (13.1, 08.3 (2))
    appr = approve(api, cfg)
    api.ok(f"/s1/ai/credentials/{b['cred']['id']}/rotate", {"secret": SECRET + "-2"})
    api.ok("/s1/ai/bindings", {"provider": b["provider"]["id"], "model": b["model"]["id"],
                               "parameters": b["params"]["id"], "profile": b["profile"]["id"],
                               "credential": b["cred"]["id"]})  # re-sealed: same hash, new credential version
    st = api.ok("/s1/experiments/start", {"config": cfg, "approval": appr}, 202)
    assert sweeps(api, st["experiment_id"]) == {"BLOCKED"} and st["status"] == "PARTIAL"
    cs = calls(api, st["experiment_id"])
    assert cs and all(c["state"] == "NOT_SENT_GUARD" and c["events"][-1]["reason"] == "NOT_APPROVED" for c in cs)
    assert not any(e["state"] == "DISPATCH_INTENT" for c in cs for e in c["events"])
    appr2 = approve(api, cfg)
    assert sweeps(api, api.ok("/s1/experiments/start", {"config": cfg, "approval": appr2}, 202)["experiment_id"]) \
        == {"COMPLETED"}
    # FIXTURE plans start without approval and are refused an approval
    fx = api.ok("/s1/experiments/configs", {"label": "fx", "snapshot": snap, "adapter": "FIXTURE",
                                            "sweep_ticks": "ALL", "stability_tick": "DISABLED"})["config"]["config_hash"]
    assert api.post("/s1/experiments/approvals", {"subject": fx, "limits": {"max_calls": 1,
                    "max_output_tokens_total": 1}, "rationale": "x"}).status_code == 422
    assert sweeps(api, api.ok("/s1/experiments/start", {"config": fx}, 202)["experiment_id"]) == {"COMPLETED"}
    assert api.post("/experiments", {**BASE, "adapter": "LIVE"}, key=None).status_code == 422, "LIVE never at S₀"


@S1("S1T-EXEC-02")
def test_customer_data_only_to_released_endpoints_with_customer_approval(api: Api) -> None:
    snap = snapshot(api, weight_origin="CUSTOMER")
    assert api.get(f"/s1/data/snapshots/{snap}").json()["use_view"]["origin"] == "CUSTOMER"
    blocked = live_run(api, ticks=(0,), snap=snap)
    assert sweeps(api, blocked["experiment_id"]) == {"BLOCKED"}
    cs = calls(api, blocked["experiment_id"])
    assert {c["events"][-1]["reason"] for c in cs} == {"CUSTOMER_DATA_NOT_ALLOWED"}
    assert not any(e["state"] == "DISPATCH_INTENT" for c in cs for e in c["events"])
    still = live_run(api, ticks=(0,), snap=snap, customer_allowed=True)  # endpoint released, approval not
    assert sweeps(api, still["experiment_id"]) == {"BLOCKED"}
    ok = live_run(api, ticks=(0,), snap=snap, customer_allowed=True, limits={"customer_data": True})
    assert sweeps(api, ok["experiment_id"]) == {"COMPLETED"}


@S1("S1T-EXEC-03")
def test_limits_hold_under_concurrency(api: Api) -> None:
    snap = snapshot(api)
    r = live_run(api, ticks="ALL", snap=snap, limits={"max_calls": 5})
    cs = calls(api, r["experiment_id"])
    sent = [c for c in cs if any(e["state"] == "DISPATCH_INTENT" for e in c["events"])]
    assert len(sent) == 5 and r["status"] == "PARTIAL"
    assert {c["events"][-1]["reason"] for c in cs if c not in sent} == {"LIMIT_REACHED"}
    v = api.post(f"/s1/experiments/approvals/{r['approval']}/revoke", {}).json()
    assert v["usage"]["calls_used"] == 5
    # concurrent slots against one approval: never more reservations than the limit (INV-15)
    st = state(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks="ALL")
    appr = approve(api, cfg, max_calls=3, max_output_tokens_total=10**6)
    exp = prepared(api, snap, b, cfg, appr)
    _, tgt, bundles = s0_world()
    adapter = st.live.adapter(exp, "bind:" + b["binding"]["binding_hash"].split(":")[1])
    out: list[Any] = []
    threads = [threading.Thread(target=lambda t=t: out.append(adapter.forward(bundles[t], 0))) for t in range(6)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    cs = calls(api, exp)
    assert sum(1 for c in cs if any(e["state"] == "DISPATCH_INTENT" for e in c["events"])) == 3
    assert sum(1 for x in out if x.error is None) == 3
    u = st.approvals.usage(appr)
    assert u.calls_used + u.calls_reserved == 3
    # output tokens: a reservation larger than the remaining budget is refused before the send
    small = live_run(api, ticks=(0,), snap=snap, limits={"max_output_tokens_total": 100})
    assert {c["events"][-1]["reason"] for c in calls(api, small["experiment_id"])} == {"LIMIT_REACHED"}


@S1("S1T-EXEC-04")
def test_uncertain_sends_are_never_retried_automatically(api: Api) -> None:
    snap = snapshot(api)
    for behaviour in ("send_unknown", "timeout"):
        r = live_run(api, behaviour, ticks=(0,), snap=snap)
        cs = calls(api, r["experiment_id"])
        assert len(cs) == 2 and {c["state"] for c in cs} == {"SENT_UNKNOWN"}
        assert {s["error"]["code"] for k, s in slots(api, r["experiment_id"]).items()
                if k[0] in ("FORWARD", "FORWARD:INV", "INVERSE:INV")} == {"DISPATCH_UNCERTAIN"}
        st = state(api)
        st.live.rerun(r["experiment_id"])  # a re-run never resends an uncertain call
        assert len(calls(api, r["experiment_id"])) == 2
    nc = live_run(api, "connect_error", ticks=(0,), snap=snap)
    cs = calls(api, nc["experiment_id"])
    fwd = [c for c in cs if c["call_key"]["direction"] == "FORWARD"]
    assert [c["state"] for c in fwd] == ["NOT_SENT_CONFIRMED"] * 3, "auto-retry only when nothing was sent, " \
                                                                       "within transport_max_sends"
    rl = live_run(api, "rate_limited_once", ticks=(0,), snap=snap)
    fwd = [c for c in calls(api, rl["experiment_id"]) if c["call_key"]["direction"] == "FORWARD"]
    assert [c["state"] for c in fwd] == ["TERMINAL_ERROR", "RESPONSE_CAPTURED"]
    assert fwd[0]["events"][-1]["reservation"] == "RELEASED" and sweeps(api, rl["experiment_id"]) == {"COMPLETED"}


@S1("S1T-EXEC-05")
def test_error_mapping_onto_sweep_runs(api: Api) -> None:
    snap = snapshot(api)
    expect = {"echo_valid": ("COMPLETED", None, True), "length": ("PARTIAL", None, True),
              "invalid_output": ("FAILED", "OUTPUT_INVALID", False), "refuse": ("FAILED", "MODEL_REFUSED", False),
              "server_error": ("BLOCKED", "PROVIDER_ERROR", False), "auth_failed": ("BLOCKED", "CREDENTIAL_INVALID", False),
              "send_unknown": ("BLOCKED", "DISPATCH_UNCERTAIN", False), "body_too_large": ("BLOCKED", "PROVIDER_ERROR",
                                                                                          False)}
    for behaviour, (status, code, result) in expect.items():
        r = live_run(api, behaviour, ticks=(2,), snap=snap)
        exp = r["experiment_id"]
        fwd = next(payload(api, e, "sweep_run") for e in entries(api, exp, "sweep_run")
                   if e["logical_key"].startswith("fwd:"))
        assert fwd.execution_status.value == status, behaviour
        assert (fwd.error.code.value if fwd.error else None) == code, behaviour
        assert bool(entries(api, exp, "forward_result")) is result, behaviour
        if behaviour == "length":
            assert fwd.termination.reason.value == "TRUNCATED"
        for e in entries(api, exp, "reconstruction_result"):  # INV-07: errors never become UNDETERMINED values
            assert behaviour in ("echo_valid", "length")
    blocked = live_run(api, ticks=(2,), snap=snap, context_bound="NONE")
    assert sweeps(api, blocked["experiment_id"]) == {"BLOCKED"}


@S1("S1T-EXEC-06")
def test_call_events_sequence_and_idempotency(api: Api) -> None:
    r = live_run(api, ticks=(0,))
    exp = r["experiment_id"]
    for c in calls(api, exp):
        assert [e["state"] for e in c["events"]] == ["PREPARED", "DISPATCH_INTENT", "SENT_CONFIRMED",
                                                     "RESPONSE_CAPTURED"]
        assert [e["event_seq"] for e in c["events"]] == [0, 1, 2, 3]
        assert [e["previous_seq"] for e in c["events"]] == [None, 0, 1, 2]
        assert len(c["t_exec"]) == 4 and all("observed_at" not in e for e in c["events"])
    revs = [e["revision"] for e in entries(api, exp, "call_record")]
    assert sorted(revs) == sorted([0, 1, 2, 3] * 2), "revision = event_seq"
    proto = state(api).execution.calls
    cid = calls(api, exp)[0]["call_event_id"]
    evs = proto.events(exp, cid)
    last = evs[-1]
    assert proto.append_call_event(last.call_key, last.previous_seq, last.event_id, last) == last, "idempotent"
    with pytest.raises(CiraError):
        proto.append_call_event(last.call_key, last.previous_seq, last.event_id, last.model_copy(update={"finish": "X"}))
    with pytest.raises(CiraError):  # stale expected sequence
        nxt = last.model_copy(update={"event_id": "cev:other", "event_seq": 4, "previous_seq": 3})
        proto.append_call_event(last.call_key, 2, nxt.event_id, nxt)
    with pytest.raises(CiraError):  # RESPONSE_CAPTURED is terminal (13.5)
        proto.next(last, DispatchState.SENT_CONFIRMED)


@S1("S1T-EXEC-07")
def test_crash_matrix_and_resume(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1, 2))
    appr = approve(api, cfg)
    exp = prepared(api, snap, b, cfg, appr)
    st = state(api)
    _, _, bundles = s0_world()
    adapter = st.live.adapter(exp, "bind:" + b["binding"]["binding_hash"].split(":")[1])
    adapter.forward(bundles[0], 0)  # the process dies after RESPONSE_CAPTURED, before any F05 result is stored
    assert not entries(api, exp, "sweep_run")
    proto = st.execution.calls
    req_e = entries(api, exp, "provider_request")[0]
    req = payload(api, req_e, "provider_request")
    ref = ContentRef(artifact_type="provider_request", schema_version="cira.provider_request/1.0.0",
                     content_hash=req_e["content_hash"], locator=req_e["artifact_id"])
    crashed = {}
    for i, last in enumerate((DispatchState.PREPARED, DispatchState.DISPATCH_INTENT, DispatchState.SENT_CONFIRMED)):
        c = CallCorrelation(experiment_id=exp, direction=SweepDirection.FORWARD, tick=1, attempt=10 + i)
        rec = proto.first(make_key(c, 0), request_ref=ref, request_hash=req.request_hash, binding_hash=req.binding_hash)
        if last is not DispatchState.PREPARED:
            rec = proto.next(rec, DispatchState.DISPATCH_INTENT, reservation="RESERVED", reserved_output_tokens=10)
        if last is DispatchState.SENT_CONFIRMED:
            rec = proto.next(rec, DispatchState.SENT_CONFIRMED)
        crashed[last] = rec.call_key.call_event_id
    from app.contracts.execution import JobState, JobTaskSpec
    jid = "job:" + uuid.uuid4().hex
    task = JobTaskSpec(kind="RUN", subject=exp)
    st.jobs._event(jid, task, JobState.QUEUED)
    st.jobs._event(jid, task, JobState.RUNNING)
    # restart: a new app over the same data
    api2 = Api(TestClient(create_app(api.root, background=False)), api.h["Authorization"].split()[1], api.root)
    st2 = state(api2)
    assert st2.calls_recovered == {"prepared_to_not_sent": 1, "intent_to_sent_unknown": 1,
                                   "sent_confirmed_to_terminal": 1}
    p2 = st2.execution.calls
    a = p2.events(exp, crashed[DispatchState.PREPARED])[-1]
    assert a.state is DispatchState.NOT_SENT_GUARD and a.reason is ErrorCodeC.INTERRUPTED
    assert p2.events(exp, crashed[DispatchState.DISPATCH_INTENT])[-1].state is DispatchState.SENT_UNKNOWN
    t = p2.events(exp, crashed[DispatchState.SENT_CONFIRMED])[-1]
    assert t.state is DispatchState.TERMINAL_ERROR and t.outcome == "UNKNOWN" and t.reservation == "CONSUMED"
    assert jid in st2.jobs_interrupted and exp in st2.live_interrupted
    assert api2.get(f"/s1/experiments/{exp}/status").json()["status"] == "INTERRUPTED"
    res = api2.ok(f"/s1/exec/jobs/{jid}/resume", {})
    assert res["state"] == "PARTIAL" and sweeps(api2, exp) == {"COMPLETED"}
    assert api2.get(f"/s1/experiments/{exp}/status").json()["status"] == "PARTIAL"  # evaluation without stability
    t0 = [c for c in calls(api2, exp) if c["call_key"]["tick"] == 0 and c["call_key"]["direction"] == "FORWARD"
          and c["call_key"]["attempt"] == 0]
    assert len(t0) == 1 and sum(e["state"] == "DISPATCH_INTENT" for e in t0[0]["events"]) == 1, \
        "the captured response is translated on resume, never re-sent"
    assert entries(api2, exp, "forward_result")
    assert api2.post(f"/s1/exec/jobs/{jid}/resume", {}).status_code == 409


@S1("S1T-EXEC-08")
def test_owner_reconciliation_of_uncertain_sends(api: Api, monkeypatch: pytest.MonkeyPatch) -> None:
    snap = snapshot(api)
    fake = state(api).plugins.provider("fake")
    r = live_run(api, "send_unknown", ticks=(0,), snap=snap)
    exp = r["experiment_id"]
    fwd, inv = sorted(calls(api, exp), key=lambda c: c["call_key"]["direction"])
    assert api.post(f"/s1/exec/calls/{fwd['call_event_id']}/reconcile", {"action": "FLY", "note": "x"}).status_code == 422
    from app.plugins.providers import fake as fake_mod
    real_send = fake_mod.FakeTransport.send

    def healed(self: Any, wire: Any, *a: Any) -> Any:  # the provider is reachable again
        headers = tuple((k, "echo_valid") if k == "x-fake-behaviour" else (k, v) for k, v in wire.headers)
        return real_send(self, type(wire)(wire.url, headers, wire.body), *a)
    monkeypatch.setattr(fake_mod.FakeTransport, "send", healed)
    out = api.ok(f"/s1/exec/calls/{fwd['call_event_id']}/reconcile", {"action": "MARK_NOT_SENT", "note": "provider "
                                                                      "log shows no request"})
    assert out["call"]["state"] == "NOT_SENT_CONFIRMED" and out["job_id"]
    out = api.ok(f"/s1/exec/calls/{inv['call_event_id']}/reconcile", {"action": "AUTHORIZE_RESEND", "note": "resend"})
    assert out["call"]["resolution"] == "AUTHORIZE_RESEND"
    cs = calls(api, exp)
    by_dir = {d: [c for c in cs if c["call_key"]["direction"] == d] for d in ("FORWARD", "INVERSE")}
    assert [c["state"] for c in by_dir["FORWARD"]] == ["NOT_SENT_CONFIRMED", "RESPONSE_CAPTURED"]
    assert [c["state"] for c in by_dir["INVERSE"]] == ["TERMINAL_ERROR", "RESPONSE_CAPTURED"]
    assert by_dir["INVERSE"][1]["call_key"]["transport_try"] == 1
    assert sweeps(api, exp) == {"COMPLETED"}
    again = api.post(f"/s1/exec/calls/{inv['call_event_id']}/reconcile", {"action": "AUTHORIZE_RESEND", "note": "x"})
    assert again.status_code == 409
    monkeypatch.setattr(fake_mod.FakeTransport, "send", real_send)
    ab = live_run(api, "send_unknown", ticks=(0,), snap=snap)
    c0 = calls(api, ab["experiment_id"])[0]
    out = api.ok(f"/s1/exec/calls/{c0['call_event_id']}/reconcile", {"action": "ABANDON", "note": "give up"})
    assert out["call"]["state"] == "TERMINAL_ERROR" and out["job_id"] is None
    assert api.post(f"/s1/exec/calls/{c0['call_event_id']}/reconcile",
                    {"action": "MARK_NOT_SENT", "note": "x"}).status_code == 409
    assert fake is state(api).plugins.provider("fake")


@S1("S1T-EXEC-09")
def test_context_check_before_every_send(api: Api) -> None:
    snap = snapshot(api)
    cases = [({"context_bound": "NONE"}, "CONTEXT_UNVERIFIED"),
             ({"window": 500, "context_bound": "LOCAL_TOKENIZER"}, "CONTEXT_EXCEEDS_ENGINE"),
             ({"max_out": "UNKNOWN", "params": {"seed": 1}}, "CONTEXT_UNVERIFIED"),
             ({"family": "openai_compatible", "context_bound": "DECLARED_BY_PROVIDER", "params": {"max_tokens": 100}},
              "CONTEXT_UNVERIFIED")]
    state(api).execution.egress = ("127.0.0.1",)
    for kw, code in cases:
        r = live_run(api, ticks=(0,), snap=snap, **kw)
        cs = calls(api, r["experiment_id"])
        assert {c["events"][-1]["reason"] for c in cs} == {code}, kw
        assert not any(e["state"] == "DISPATCH_INTENT" for c in cs for e in c["events"]), kw
        assert sweeps(api, r["experiment_id"]) == {"BLOCKED"}
    ok = live_run(api, ticks=(0,), snap=snap, params={"seed": 1, "max_tokens": 1000}, max_out="UNKNOWN")
    assert sweeps(api, ok["experiment_id"]) == {"COMPLETED"}, "max_tokens of the parameter set bounds the output"


@S1("S1T-EXEC-10")
def test_rate_limiting_per_endpoint_and_credential(api: Api) -> None:
    now = [0.0]
    slept: list[float] = []

    def sleep(s: float) -> None:
        slept.append(s)
        now[0] += s
    rl = RateLimiter(clock=lambda: now[0], sleep=sleep)
    k = ("http://x", "cred:a")
    assert rl.acquire(k, 2, None, 0, 1.0) and rl.acquire(k, 2, None, 0, 1.0)
    assert not rl.acquire(k, 2, None, 0, 1.0), "third request within a minute needs 30 s > 1 s"
    assert rl.acquire(k, 2, None, 0, 60.0) and slept == [30.0]
    assert rl.acquire(("http://x", "cred:b"), 2, None, 0, 0.0), "buckets per credential"
    assert not rl.acquire(("http://y", "-"), None, 100, 101, 999.0), "a request larger than the bucket never fits"
    assert rl.acquire(("http://y", "-"), None, 100, 60, 0.0) and not rl.acquire(("http://y", "-"), None, 100, 60, 1.0)
    r = live_run(api, ticks=(0,), rpm=1, limits={"timeout_s": 1})
    cs = calls(api, r["experiment_id"])
    assert sorted(c["events"][-1]["reason"] or c["state"] for c in cs) == ["RATE_LIMITED", "RESPONSE_CAPTURED"]
    assert r["status"] == "PARTIAL"


# ---- secrets, feed, S₀ boundaries ---------------------------------------------------------------------------
@S1("S1T-SEC-01")
def test_live_path_keeps_secrets_in_the_vault(api: Api) -> None:
    r = live_run(api, auth="BEARER", ticks=(0,))
    assert sweeps(api, r["experiment_id"]) == {"COMPLETED"}
    for p in api.root.rglob("*"):
        if p.is_file() and "_vault" not in p.parts:
            assert SECRET.encode() not in p.read_bytes(), p
    raw = api.get(f"/s1/exec/calls/{calls(api, r['experiment_id'])[0]['call_event_id']}/raw").json()
    assert all(k != "authorization" for k, _ in raw["headers"]) and raw["status_code"] == 200


def test_event_feed_and_job_listing(api: Api) -> None:
    r = live_run(api, ticks=(0,))
    exp = r["experiment_id"]
    feed = api.get(f"/s1/events?experiment_id={exp}").json()
    kinds = [e["kind"] for e in feed["events"]]
    assert kinds.count("call") == 8 and "stage_v2" in kinds
    assert [e["seq"] for e in feed["events"]] == list(range(len(kinds)))
    later = api.get(f"/s1/events?experiment_id={exp}&after_seq={feed['last_seq'] - 2}").json()
    assert [e["seq"] for e in later["events"]] == [feed["last_seq"] - 1, feed["last_seq"]]
    assert feed["job_events"][-1]["state"] == r["state"] == "PARTIAL", "evaluation without stability run: PARTIAL"
    jobs = api.get("/s1/exec/jobs").json()
    assert any(j["job_id"] == r["job_id"] and j["kind"] == "RUN" for j in jobs)
    assert api.get(f"/s1/exec/jobs/{r['job_id']}").json()[-1]["state"] == "PARTIAL"
    assert api.post(f"/s1/experiments/{exp}/cancel", {}).status_code == 409, "a finished run cannot be cancelled"
    rep = [state(api).control.store.load_payload(e["artifact_id"], "evaluation_report")
           for e in entries(api, exp, "evaluation_report")]
    assert rep and rep[-1].execution_status.value in ("COMPLETED", "PARTIAL")
    assert {e["provenance"]["data_origin"] for e in entries(api, exp, "reconstruction_result")} == {"ENGINE"}
    h = api.get("/health").json()
    assert [a["descriptor"]["kind"] for a in h["adapters"]] == ["FIXTURE", "IMPORT", "LOCAL", "API"], "/health unchanged"


def test_service_guards_cancel_and_data_release_directly(api: Api) -> None:
    """RunContext judged before every send: cancel, foreign subject, customer origin (service level)."""
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"])
    appr = approve(api, cfg)
    st = state(api)
    cref = st.configs.ref(cfg)
    _, _, bundles = s0_world()
    eip = engine_input_projection(bundles[0], None, SweepDirection.FORWARD, profile())
    prof = st.ai._resolve(st.ai.binding(b["binding"]["binding_hash"]).profile)
    view = st.ai.compiler_view(st.ai.binding(b["binding"]["binding_hash"]))
    mreq = PromptCompiler().compile(eip, SweepDirection.FORWARD, prof, view)
    exp = prepared(api, snap, b, cfg, appr)

    def ctx(**kw: Any) -> RunContext:
        base = dict(experiment_id=exp, approval_id=appr, subject_hash=cref.content_hash, plan_hash=cfg,
                    binding_hash=b["binding"]["binding_hash"],
                    use_view=lambda: DatasetUseView(snapshot_hash=snap, origin=DatasetOrigin.SYNTHETIC,
                                                    definition_status_ok=True))
        return RunContext(**{**base, **kw})

    def inv(attempt: int, run: RunContext) -> Any:
        c = CallCorrelation(experiment_id=exp, direction=SweepDirection.FORWARD, tick=0, attempt=attempt)
        req = ProviderRequestRecord(correlation=c, binding_hash=b["binding"]["binding_hash"], profile=view.profile,
                                    engine_input_hash="sha256:" + "3" * 64, model_request=mreq,
                                    request_hash=request_hash(mreq))
        env = FieldWriter(st.control.store, FieldId.F05, exp, "test", "1.0.0").put("provider_request", req,
                                                                               f"req:t{attempt}", 0)
        ref = ContentRef(artifact_type="provider_request", schema_version="cira.provider_request/1.0.0",
                         content_hash=env.content_hash, locator=env.artifact_id)
        return st.execution.invoke(req, ref, run)
    cancelled = ctx()
    cancelled.cancel.set()
    assert inv(20, cancelled).semantic_error.code is ErrorCodeC.INTERRUPTED
    assert inv(21, ctx(plan_hash="sha256:" + "9" * 64)).semantic_error.code is ErrorCodeC.NOT_APPROVED
    cust = ctx(use_view=lambda: DatasetUseView(snapshot_hash=snap, origin=DatasetOrigin.CUSTOMER,
                                               definition_status_ok=True))
    assert inv(22, cust).semantic_error.code is ErrorCodeC.CUSTOMER_DATA_NOT_ALLOWED
    stale = ctx(use_view=lambda: DatasetUseView(snapshot_hash=snap, origin=DatasetOrigin.SYNTHETIC,
                                                definition_status_ok=False))
    assert inv(23, stale).semantic_error.code is ErrorCodeC.DEFINITION_NOT_FROZEN
    ok = inv(24, ctx())
    assert ok.response_kind == "RECEIVED" and ok.model_evidence.evidence_kind == "PINNED_ATTESTED"
    assert inv(24, ctx()) == ok, "same slot again: the captured response is reused, nothing is sent twice"
    assert sum(1 for c in calls(api, exp) for e in c["events"] if e["state"] == "DISPATCH_INTENT") == 1
    assert ExecutionLimits(max_calls=1, max_output_tokens_total=1).timeout_s == 120
    assert isinstance(load(CallRecord, calls(api, exp)[-1]["events"][-1] | {"observed_at": "2026-01-01T00:00:00Z"}),
                      CallRecord)
