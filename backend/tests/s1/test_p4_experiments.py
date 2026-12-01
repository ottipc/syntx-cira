"""S₁.1 P4 — Dynamic Experiment Configuration (v1.1 10, 14.2 #38–#48; tests EXP, CMP, STAT, M10, TIME).

Series run LIVE with the in-process `fake` provider (no network) or with FIXTURE; comparisons are judged pair by pair.
"""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from app.contracts.common import Rational
from app.contracts.eligibility import EligibilityStatus, MetricKey, MetricPoint
from app.contracts.experiment import AXIS_CLAIMS, Axis
from app.contracts.f05_live import ModelEvidence
from app.contracts.f06 import (Aggregation, EvaluatedRelation, MetricId, MetricResult, MetricStatus,
                               UndefinedReason)
from app.metrics.eligibility import StabilityFacts, m10_status, stability_evidence
from app.study.comparison import CellView, assess, identity, statistic

from .test_p2_data_config import Api
from .test_p3_live_execution import (api, approve, binding, calls, config, entries, payload, snapshot,  # noqa: F401
                                     state, sweeps)

S1 = pytest.mark.s1t
ROOT = Path(__file__).resolve().parents[3]


def second_model(api: Api, b: dict[str, Any], model_id: str = "fake-model-2", pinning: str = "PINNED",
                 behaviour: str = "echo_valid") -> str:
    """A binding with the same provider, parameters and profile as `b` but another model (MODEL axis value)."""
    m = api.ok("/s1/ai/models", {"label": model_id, "provider": b["provider"]["id"], "model_id": model_id,
                                 "pinning": pinning, "context_window_tokens": 200_000, "max_output_tokens": 4000,
                                 "context_bound": "LOCAL_TOKENIZER", "settings": {"behaviour": behaviour}})
    return api.ok("/s1/ai/bindings", {"provider": b["provider"]["id"], "model": m["id"],  # type: ignore[no-any-return]
                                      "parameters": b["params"]["id"], "profile": b["profile"]["id"]})["binding_hash"]


def series(api: Api, base: str, axes: list[dict[str, Any]], **kw: Any) -> dict[str, Any]:
    return api.ok("/s1/experiments/series", {"label": "S", "base": base, "axes": axes, **kw})  # type: ignore[no-any-return]


def approve_series(api: Api, vid: dict[str, Any], **limits: Any) -> str:
    lim = {"max_calls": 500, "max_output_tokens_total": 10**8, **limits}
    a = api.ok("/s1/experiments/approvals", {"subject_kind": "series_definition", "series": vid, "limits": lim,
                                             "rationale": "P4 test"})
    return a["approval"]["id"]  # type: ignore[no-any-return]


def tight_theta(api: Api) -> dict[str, Any]:
    t = api.ok("/s1/data/definitions", {"kind": "OBSERVATION_CONFIG", "derive_from_fixture": "ocfg:fx_tight"})
    lib = {"TOPOLOGY": api.get("/s1/data/definitions/TOPOLOGY/topo:fx_04_11").json()["revisions"][0]["revision"]["id"],
           "GOVERNANCE": api.get("/s1/data/definitions/GOVERNANCE/gov:fx").json()["revisions"][0]["revision"]["id"]}
    assert api.validate("OBSERVATION_CONFIG", t["id"]["id"], lib)["report"]["status"] == "VALID"
    assert api.freeze("OBSERVATION_CONFIG", t["id"]["id"]).status_code == 200
    return t["id"]  # type: ignore[no-any-return]


def key(mid: str = "M01", agg: str = "POOLED") -> MetricKey:
    return MetricKey(metric_id=mid, relation="A_R", subset="", series_key="space:attribute", aggregation=agg,
                     planned_ticks="0,1", hypothesis_policy="include", weight_set_hash="sha256:" + "1" * 64,
                     selection_rule="rule")


def point(k: MetricKey, value: Fraction | None = Fraction(1, 2), state: str = "EVALUATED",
          elig: EligibilityStatus = EligibilityStatus.ELIGIBLE) -> MetricPoint:
    if value is None:
        return MetricPoint(metric_key=k, state=state, eligibility=elig)  # type: ignore[arg-type]
    return MetricPoint(metric_key=k, state="EVALUATED", numerator=Rational(n=value.numerator, d=1),
                       denominator=Rational(n=value.denominator, d=1),
                       value=Rational(n=value.numerator, d=value.denominator), eligibility=elig)


PROJ = {p: "x" for p in AXIS_CLAIMS[Axis.MODEL].fixed_paths} | {"binding.model": "m1", "replicate_index": "0"}


def ev(kind: str = "PINNED_ATTESTED", rep: str = "m1", req: str = "m1") -> ModelEvidence:
    return ModelEvidence(requested_model_id=req, reported_model_id=rep, evidence_kind=kind)  # type: ignore[arg-type]


def cell(name: str, proj: dict[str, str] | None = None, status: str = "COMPLETE",
         evidence: list[ModelEvidence | None] | None = None, points: dict[str, MetricPoint] | None = None) -> CellView:
    return CellView(f"cell:{name}", proj or dict(PROJ), status, evidence if evidence is not None else [ev()],
                    points if points is not None else {key().key(): point(key())})


# ---- EXP ---------------------------------------------------------------------------------------------------
@S1("S1T-EXP-01")
def test_configuration_only_from_frozen_closed_snapshots(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"])
    r = api.post("/s1/data/definitions/WEIGHT_SET/ws:fx_default/retire", {"revision": 0})
    assert r.status_code == 200, r.text
    again = api.post("/s1/experiments/configs", {"label": "x", "snapshot": snap, "adapter": "LIVE",
                                                 "binding": b["binding"]["binding_hash"], "sweep_ticks": [0, 1],
                                                 "stability_tick": "DISABLED"})
    assert again.status_code == 422 and again.json()["error"]["code"] == "DEFINITION_NOT_FROZEN"
    appr = approve(api, cfg)
    st = api.post("/s1/experiments/start", {"config": cfg, "approval": appr})
    assert st.status_code == 422 and st.json()["error"]["code"] == "DEFINITION_NOT_FROZEN"
    assert api.post("/s1/experiments/series", {"label": "S", "base": cfg, "axes": [
        {"axis": "REPLICATE", "values": [0, 1]}]}).status_code == 422


@S1("S1T-EXP-02")
def test_groups_and_group_size(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    b2 = second_model(api, b)
    cfg = config(api, snap, b["binding"]["binding_hash"])
    s = series(api, cfg, [{"axis": "MODEL", "values": [b["binding"]["binding_hash"], b2]},
                          {"axis": "REPLICATE", "values": [0, 1, 2]}])
    plan = s["plan"]
    assert len(plan["cells"]) == 6 and s["series"]["replicates"] == 3
    sizes = Counter((g["axis"], len(g["cells"])) for g in plan["groups"])
    assert sizes == {("MODEL", 2): 3, ("REPLICATE", 3): 2}
    for c in plan["cells"]:
        mine = [g["axis"] for g in plan["groups"] if c["cell_key"] in g["cells"]]
        assert sorted(mine) == ["MODEL", "REPLICATE"], "every cell is in exactly one group per axis"
    assert len({c["config_hash"] for c in plan["cells"]}) == 2, "replicates share their configuration"
    big = api.post("/s1/experiments/series", {"label": "S", "base": cfg, "axes": [
        {"axis": "REPLICATE", "values": list(range(9))}]})
    assert big.status_code == 422 and big.json()["error"]["code"] == "AXIS_VIOLATION"
    assert "> 8" in json.dumps(big.json())


@S1("S1T-EXP-03")
def test_axis_rules(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    bh = b["binding"]["binding_hash"]
    cfg = config(api, snap, bh)
    other_profile = binding(api, text_policy="FULL_PUBLIC_DECLARATION")["binding"]["binding_hash"]

    def bad(axes: list[dict[str, Any]], base: str = cfg) -> str:
        r = api.post("/s1/experiments/series", {"label": "S", "base": base, "axes": axes})
        assert r.status_code == 422, r.text
        return json.dumps(r.json(), ensure_ascii=False)
    assert "profile and parameter values" in bad([{"axis": "MODEL", "values": [bh, other_profile]}])
    assert "only the profile may differ" in bad([{"axis": "PROFILE", "values": [bh, second_model(api, b)]}])
    assert "both choose the binding" in bad([{"axis": "MODEL", "values": [bh]}, {"axis": "PROFILE", "values": [bh]}])
    assert "0, 1, …, n−1" in bad([{"axis": "REPLICATE", "values": [0, 2]}])
    assert "twice" in bad([{"axis": "REPLICATE", "values": [0]}, {"axis": "REPLICATE", "values": [0]}])
    fx = api.ok("/s1/experiments/configs", {"label": "fx", "snapshot": snap, "adapter": "FIXTURE",
                                            "sweep_ticks": "ALL", "stability_tick": "DISABLED"})["config"]["config_hash"]
    assert "needs a LIVE base" in bad([{"axis": "MODEL", "values": [bh]}], fx)
    raw = api.ok("/s1/data/definitions", {"kind": "OBSERVATION_CONFIG", "derive_from_fixture": "ocfg:fx_tight"})
    assert "not FROZEN" in bad([{"axis": "THETA", "values": [raw["id"]]}])
    tight = tight_theta(api)
    ok = series(api, cfg, [{"axis": "THETA", "values": [api.get("/s1/data/definitions/OBSERVATION_CONFIG/"
                                                                 "ocfg:fx_partial").json()["revisions"][0]["revision"]["id"],
                                                         tight]}])
    hashes = [c["config_hash"] for c in ok["plan"]["cells"]]
    assert len(set(hashes)) == 2
    tcfg = api.get(f"/s1/experiments/configs/{hashes[1]}").json()["config"]
    assert tcfg["theta_override"] is not None and tcfg["forward_binding"] == bh
    axes = api.get("/s1/experiments/axes").json()
    assert {a["axis"]: a["identity_claim"] for a in axes} == {"MODEL": "EACH_SIDE_PLANNED_IDENTITY",
                                                              "PROFILE": "SAME_ACTUAL_IDENTITY",
                                                              "THETA": "SAME_ACTUAL_IDENTITY",
                                                              "REPLICATE": "SAME_ACTUAL_IDENTITY"}
    theta = next(a for a in axes if a["axis"] == "THETA")
    assert "definitions.OBSERVATION_CONFIG" not in theta["fixed_paths"] and "realized.bundles" not in theta["fixed_paths"]
    assert "definitions.TARGET" in theta["fixed_paths"] and "realized.actual_states" in theta["fixed_paths"]


@S1("S1T-EXP-04")
def test_cell_plan_hash(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"])
    body = {"label": "S", "base": cfg, "axes": [{"axis": "REPLICATE", "values": [0, 1]}]}
    a = api.ok("/s1/experiments/series", body)
    again = api.ok("/s1/experiments/series", {**body, "id": a["series"]["id"]["id"]})
    assert again["series"]["id"] == a["series"]["id"], "identical content ⇒ same revision"
    assert again["plan"]["cell_plan_hash"] == a["plan"]["cell_plan_hash"]
    r1 = api.ok("/s1/experiments/series", {**body, "id": a["series"]["id"]["id"],
                                           "axes": [{"axis": "REPLICATE", "values": [0, 1, 2]}]})
    assert r1["series"]["id"]["revision"] == 1 and r1["plan"]["cell_plan_hash"] != a["plan"]["cell_plan_hash"]
    keys0 = [c["cell_key"] for c in a["plan"]["cells"]]
    assert keys0 == [c["cell_key"] for c in r1["plan"]["cells"]][:2], "cell keys are coordinates, not positions"
    got = api.get(f"/s1/experiments/series/{a['series']['id']['id']}").json()
    assert got["series"]["id"]["revision"] == 1 and got["revisions"] == [0, 1] and got["status"] == "NOT_STARTED"


@S1("S1T-EXP-05")
def test_one_approval_per_plan_with_shared_limits(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1), stability=1)
    s = series(api, cfg, [{"axis": "REPLICATE", "values": [0, 1, 2]}])
    vid = s["series"]["id"]
    assert api.post("/s1/experiments/start", {"series": vid}).status_code == 403
    cfg_appr = approve(api, cfg)
    assert api.post("/s1/experiments/start", {"series": vid, "approval": cfg_appr}).status_code == 403
    r1 = api.ok("/s1/experiments/series", {"label": "S", "base": cfg, "id": vid["id"],
                                           "axes": [{"axis": "REPLICATE", "values": [0, 1, 2]}], "schedule": "PARALLEL"})
    old = approve_series(api, vid, max_calls=15)
    assert api.post("/s1/experiments/start", {"series": r1["series"]["id"], "approval": old}).status_code == 403, \
        "a new revision is a new plan and needs a new approval"
    st = api.ok("/s1/experiments/start", {"series": vid, "approval": old}, 202)
    assert st["counts"] == {"COMPLETED": 2, "PARTIAL": 1} and st["status"] == "PARTIAL"
    exps = [c["experiment_id"] for c in st["cells"]]
    sent = [sum(1 for c in calls(api, e) if any(x["state"] == "DISPATCH_INTENT" for x in c["events"])) for e in exps]
    assert sent == [6, 6, 3], "15 calls across the whole series, in plan order"
    v = api.post(f"/s1/experiments/approvals/{old}/revoke", {}).json()
    assert v["usage"]["calls_used"] == 15 and sorted(v["experiments"]) == sorted(exps)
    assert api.post("/s1/experiments/start", {"series": vid, "approval": old}).status_code in (403, 409)
    got = api.get(f"/s1/experiments/series/{vid['id']}?revision=0").json()
    assert [c["state"] for c in got["cells"]] == ["COMPLETED", "COMPLETED", "PARTIAL"]
    cell_events = state(api).live.series.events(vid["id"])
    seq = [e.state for e in cell_events if e.cell_key == got["cells"][0]["cell_key"]]
    assert seq == ["PLANNED", "QUEUED", "RUNNING", "COMPLETED"]
    corr = {c["call_key"]["cell_id"] for c in calls(api, exps[0])}
    assert corr == {got["cells"][0]["cell_key"]}, "calls carry the cell"


@S1("S1T-EXP-06")
def test_preflight(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    alias = second_model(api, b, "fake-alias", pinning="ALIAS")
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1, 2), stability=2)
    tight = tight_theta(api)
    partial = api.get("/s1/data/definitions/OBSERVATION_CONFIG/ocfg:fx_partial").json()["revisions"][0]["revision"]["id"]
    s = series(api, cfg, [{"axis": "MODEL", "values": [b["binding"]["binding_hash"], alias]},
                          {"axis": "THETA", "values": [partial, tight]}])
    sid = s["series"]["id"]["id"]
    before = len(state(api).control.store.config_entries())
    pf = api.ok(f"/s1/experiments/series/{sid}/preflight", {})
    assert len(state(api).control.store.config_entries()) == before, "a preview is never persisted"
    assert pf["kind"] == "PREVIEW" and pf["realization"] == "UNVERIFIED" and pf["send_permitted"] is False
    assert pf["valid"] is True and pf["cells"] == 4
    by_axis = {(g["axis"], g["identity_upper_bound"]) for g in pf["groups"]}
    assert ("MODEL", "DESCRIPTIVE_ONLY") in by_axis, "ALIAS ⇒ at most DESCRIPTIVE_ONLY"
    assert all(g["fixed_paths_equal"] and g["size_ok"] for g in pf["groups"])
    assert [v for _, v in pf["target_validity"]] == ["VALID", "VALID"]
    assert {x[0]: x[1] for x in pf["structural_eligibility"]} == {"W(A_app) > 0": "ELIGIBLE", "M10": "ELIGIBLE"}
    est = pf["estimate"]
    assert est["kind"] == "BOUNDED" and est["planned_calls"] == 4 * 4 * 2
    assert est["max_calls_with_retries"] == 3 * est["planned_calls"] and est["output_tokens_upper"] == 32 * 4000
    one = api.ok("/s1/experiments/estimate", {"config": cfg})
    assert one["planned_calls"] == 8 and one["input_tokens_upper"] > 0
    unknown = binding(api, family="openai_compatible", context_bound="DECLARED_BY_PROVIDER",
                      params={"max_tokens": 100})
    ucfg = config(api, snap, unknown["binding"]["binding_hash"])
    assert api.ok("/s1/experiments/estimate", {"config": ucfg})["kind"] == "UNKNOWN", "no local token count"
    fx = api.ok("/s1/experiments/configs", {"label": "fx", "snapshot": snap, "adapter": "FIXTURE",
                                            "sweep_ticks": "ALL", "stability_tick": "DISABLED"})["config"]["config_hash"]
    assert api.ok("/s1/experiments/estimate", {"config": fx})["planned_calls"] == 0


# ---- CMP ---------------------------------------------------------------------------------------------------
@S1("S1T-CMP-01")
def test_unverified_without_complete_manifests(api: Api) -> None:
    claim = AXIS_CLAIMS[Axis.REPLICATE]
    e = assess(cell("a"), cell("b", status="INCOMPLETE"), key(), claim, "grp:t")
    assert (e.controlled, e.state_comparison, e.numeric_comparison, e.difference) == \
        ("UNVERIFIED", "UNVERIFIED", "UNVERIFIED", None)
    same = assess(cell("a", status="INCOMPLETE"), cell("b", status="INCOMPLETE"), key(), claim, "grp:t")
    assert same.controlled == "UNVERIFIED", "equal hashes of incomplete manifests are no evidence"
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"])
    s = series(api, cfg, [{"axis": "REPLICATE", "values": [0, 1]}])
    rep = api.get(f"/s1/experiments/series/{s['series']['id']['id']}/comparison").json()
    assert rep["cell_counts"] == {"NOT_STARTED": 2}
    assert all(x["controlled"] == "UNVERIFIED" for g in rep["groups"] for x in g["evidence"])


@S1("S1T-CMP-02")
def test_match_and_mismatch(api: Api) -> None:
    claim = AXIS_CLAIMS[Axis.MODEL]
    assert assess(cell("a"), cell("b", proj=PROJ | {"binding.model": "m2"}), key(), claim, "grp:g").controlled == "MATCH"
    e = assess(cell("a"), cell("b", proj=PROJ | {"definitions.TARGET": "other"}), key(), claim, "grp:g")
    assert (e.controlled, e.state_comparison, e.numeric_comparison) == ("MISMATCH", "NOT_COMPARABLE", "NOT_COMPARABLE")
    assert "fixed path differs: definitions.TARGET" in e.reasons and e.difference is None
    snap = snapshot(api)
    b = binding(api)
    b2 = second_model(api, b)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1, 2), stability=2)
    tight = tight_theta(api)
    partial = api.get("/s1/data/definitions/OBSERVATION_CONFIG/ocfg:fx_partial").json()["revisions"][0]["revision"]["id"]
    s = series(api, cfg, [{"axis": "MODEL", "values": [b["binding"]["binding_hash"], b2]},
                          {"axis": "THETA", "values": [partial, tight]}])
    vid = s["series"]["id"]
    st = api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid)}, 202)
    assert st["status"] == "COMPLETED"
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    for g in rep["groups"]:
        assert {x["controlled"] for x in g["evidence"]} == {"MATCH"}, g["axis"]
        assert {x["identity"] for x in g["evidence"]} == {"SUFFICIENT"}
        n_pairs = len(g["cells"]) * (len(g["cells"]) - 1) // 2
        assert len(g["evidence"]) % n_pairs == 0
    numeric = Counter(x["numeric_comparison"] for g in rep["groups"] for x in g["evidence"])
    assert numeric["EVALUABLE"] > 0
    for x in (x for g in rep["groups"] for x in g["evidence"] if x["numeric_comparison"] == "EVALUABLE"):
        lv, rv = x["left_point"]["value"], x["right_point"]["value"]
        d = Fraction(rv["n"], rv["d"]) - Fraction(lv["n"], lv["d"])
        got = x["difference"]
        assert Fraction(got["sign"] * got["magnitude"]["n"], got["magnitude"]["d"]) == d, "difference = right − left"
    att = api.get(f"/s1/experiments/{st['cells'][0]['experiment_id']}/attestation").json()
    assert att["manifest"]["status"] == "COMPLETE" and "bundle_hash_by_tick" not in json.dumps(att), \
        "the manifest itself is never projected"
    assert att["attestation"]["actual_stability_tick"] == 2


@S1("S1T-CMP-03")
def test_identity_levels(api: Api) -> None:
    same, each = AXIS_CLAIMS[Axis.REPLICATE], AXIS_CLAIMS[Axis.MODEL]
    assert identity(cell("a"), cell("b"), same) == "SUFFICIENT"
    assert identity(cell("a", evidence=[ev("CLAIM_REPORTED")]), cell("b"), same) == "REPORTED_ONLY"
    assert identity(cell("a"), cell("b", evidence=[ev(rep="m9", req="m1")]), same) == "MISMATCH"
    assert identity(cell("a", evidence=[ev("NOT_REPORTED", rep="UNKNOWN")]), cell("b"), same) == "UNKNOWN"
    assert identity(cell("a", evidence=[None]), cell("b"), same) == "UNKNOWN"
    assert identity(cell("a"), cell("b", evidence=[ev(rep="m2", req="m2")]), each) == "SUFFICIENT"
    assert identity(cell("a"), cell("b", evidence=[ev(rep="m3", req="m2")]), each) == "MISMATCH"
    rep_only = assess(cell("a", evidence=[ev("CLAIM_REPORTED")]), cell("b"), key(), same, "grp:g")
    assert (rep_only.state_comparison, rep_only.numeric_comparison) == ("DESCRIPTIVE_ONLY", "DESCRIPTIVE_ONLY")
    snap = snapshot(api)
    b = binding(api)
    alias = second_model(api, b, "fake-alias", pinning="ALIAS")
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(1,))
    s = series(api, cfg, [{"axis": "MODEL", "values": [b["binding"]["binding_hash"], alias]}])
    vid = s["series"]["id"]
    api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid)}, 202)
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    ev_ = rep["groups"][0]["evidence"]
    assert {x["identity"] for x in ev_} == {"REPORTED_ONLY"}
    assert {x["state_comparison"] for x in ev_} == {"DESCRIPTIVE_ONLY"} and not any(x["difference"] for x in ev_)


@S1("S1T-CMP-04")
def test_zero_denominator_and_input_missing_are_distinct_and_never_zero(api: Api) -> None:
    claim = AXIS_CLAIMS[Axis.REPLICATE]
    k = key()
    zd = cell("a", points={k.key(): point(k, None, "ZERO_DENOMINATOR", EligibilityStatus.UNDEFINED)})
    im = cell("b", points={k.key(): point(k, None, "INPUT_MISSING", EligibilityStatus.UNDEFINED)})
    ok = cell("c")
    e1 = assess(zd, ok, k, claim, "grp:g")
    assert (e1.state_comparison, e1.numeric_comparison, e1.difference) == ("COMPARABLE", "NOT_EVALUABLE", None)
    e2 = assess(im, ok, k, claim, "grp:g")
    assert (e2.state_comparison, e2.numeric_comparison, e2.difference) == ("DESCRIPTIVE_ONLY", "DESCRIPTIVE_ONLY", None)
    assert e1.left_point.value is None and e2.left_point.value is None, "never 0"
    absent = assess(cell("d", points={}), ok, k, claim, "grp:g")
    assert absent.left_point.state == "ABSENT" and absent.state_comparison == "DESCRIPTIVE_ONLY"
    legacy = cell("e", points={k.key(): point(k, elig=EligibilityStatus.LEGACY_ARITHMETIC_RESULT)})
    assert assess(legacy, ok, k, claim, "grp:g").numeric_comparison == "NOT_EVALUABLE", "only ELIGIBLE points contrast"
    with pytest.raises(ValueError):
        MetricPoint(metric_key=k, state="ZERO_DENOMINATOR", value=Rational(n=0, d=1),
                    eligibility=EligibilityStatus.UNDEFINED)
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1))
    s = series(api, cfg, [{"axis": "REPLICATE", "values": [0, 1]}])
    vid = s["series"]["id"]
    api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid)}, 202)
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    m08 = [x for g in rep["groups"] for x in g["evidence"] if x["left_point"]["metric_key"]["metric_id"] == "M08"]
    assert m08 and all(x["left_point"]["state"] == "ZERO_DENOMINATOR" and x["difference"] is None
                       and x["numeric_comparison"] == "NOT_EVALUABLE" for x in m08)


@S1("S1T-CMP-05")
def test_no_transitivity(api: Api) -> None:
    claim = AXIS_CLAIMS[Axis.REPLICATE]
    a, b, c = cell("a"), cell("b"), cell("c")
    ab = assess(a, b, key(), claim, "grp:g")
    c_changed = cell("c", proj=PROJ | {"definitions.SCENARIO": "other"})
    assert assess(a, b, key(), claim, "grp:g") == ab, "a pair depends only on its two cells"
    assert assess(b, c, key(), claim, "grp:g").state_comparison == "COMPARABLE"
    assert assess(a, c_changed, key(), claim, "grp:g").state_comparison == "NOT_COMPARABLE"
    assert assess(b, c_changed, key(), claim, "grp:g").state_comparison == "NOT_COMPARABLE"
    snap = snapshot(api)
    bd = binding(api)
    cfg = config(api, snap, bd["binding"]["binding_hash"], ticks=(1,))
    s = series(api, cfg, [{"axis": "REPLICATE", "values": [0, 1, 2]}])
    vid = s["series"]["id"]
    api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid)}, 202)
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    g = rep["groups"][0]
    pairs = {(x["left"], x["right"]) for x in g["evidence"]}
    assert len(pairs) == 3, "every pair judged on its own (3 of 3 cells)"
    assert set(rep) == {"series", "revision", "groups", "replicate_statistics", "cell_counts"}, \
        "no rank, no overall index, no group verdict"


# ---- STAT --------------------------------------------------------------------------------------------------
@S1("S1T-STAT-01")
def test_exact_mean_and_variance() -> None:
    st = statistic([Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)], 3, key())
    assert (st.mean.value, st.sample_variance.value) == (Rational(n=1, d=2), Rational(n=1, d=36))
    assert (st.minimum.value, st.maximum.value) == (Rational(n=1, d=3), Rational(n=2, d=3))
    assert st.sd_display == "0.1667" and st.n == 3 and st.planned == 3


@S1("S1T-STAT-02")
def test_status_per_statistic() -> None:
    none = statistic([], 3, key())
    assert none.n == 0 and {none.mean.status, none.sample_variance.status, none.minimum.status} == \
        {"NO_EVALUABLE_REPLICATES"}
    one = statistic([Fraction(1, 4)], 3, key())
    assert one.mean.status == "DEFINED" and one.sample_variance.status == "INSUFFICIENT_REPLICATES"
    assert one.sd_display is None


@S1("S1T-STAT-03")
def test_failed_replicates_counted_never_imputed(api: Api) -> None:
    snap = snapshot(api)
    b = binding(api)
    cfg = config(api, snap, b["binding"]["binding_hash"], ticks=(0, 1), stability=1)
    s = series(api, cfg, [{"axis": "REPLICATE", "values": [0, 1, 2]}])
    vid = s["series"]["id"]
    api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid, max_calls=15)}, 202)
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    assert sum(rep["cell_counts"].values()) == 3 and rep["cell_counts"] == {"COMPLETED": 2, "PARTIAL": 1}
    stats = rep["replicate_statistics"][0][1]
    r_keys = [x for x in stats if x["metric_key"]["relation"] in ("A_R", "R", "ANNOTATION_R")
              and x["metric_key"]["metric_id"] in ("M01", "M05", "M11")]
    assert r_keys and all(x["n"] == 2 and x["planned"] == 3 for x in r_keys), "the third replicate is not imputed"
    a_keys = [x for x in stats if x["metric_key"]["relation"] == "A"]
    assert a_keys and all(x["n"] == 3 for x in a_keys if x["mean"]["status"] == "DEFINED")


# ---- M10 ---------------------------------------------------------------------------------------------------
def _m10(status: MetricStatus = MetricStatus.EVALUATED) -> MetricResult:
    ok = status is MetricStatus.EVALUATED
    return MetricResult(metric_id=MetricId.M10, value=1.0 if ok else None, status=status,
                        undefined_reason=None if ok else UndefinedReason.ZERO_DENOMINATOR, version="1.0.0",
                        reference_space="space:attribute:stability", numerator=Rational(n=9 if ok else 0, d=1),
                        denominator=Rational(n=9 if ok else 0, d=1), relation=EvaluatedRelation.R1_R2,
                        aggregation=Aggregation.POOLED)


def _facts(kind: str, **kw: Any) -> StabilityFacts:
    base = dict(tick=2, adapter_kind=kind, recon_a0=True, recon_a1=True, bundle_a0="art:b", bundle_a1="art:b",
                target_a0="art:t", target_a1="art:t", binding_a0=("sha256:x", "sha256:x"),
                binding_a1=("sha256:x", "sha256:x"), evidence_a0=ev(), evidence_a1=ev())
    return StabilityFacts(**{**base, **kw})  # type: ignore[arg-type]


@S1("S1T-M10-01")
def test_m10_eligibility_per_adapter(api: Api) -> None:
    def status(f: StabilityFacts) -> tuple[EligibilityStatus, str]:
        e = stability_evidence(f)
        return m10_status(_m10(), f, e)[0], e.claim
    assert status(_facts("FIXTURE")) == (EligibilityStatus.ELIGIBLE, "STATIC_REPRODUCTION")
    assert status(_facts("IMPORT")) == (EligibilityStatus.LEGACY_ARITHMETIC_RESULT, "PRESERVED_COPY")
    assert status(_facts("LIVE")) == (EligibilityStatus.ELIGIBLE, "INDEPENDENT_EXECUTION")
    assert status(_facts("LIVE", binding_a1=("sha256:y", "sha256:y")))[0] is EligibilityStatus.LEGACY_ARITHMETIC_RESULT
    assert status(_facts("LIVE", evidence_a1=ev("NOT_REPORTED", rep="UNKNOWN")))[0] is \
        EligibilityStatus.LEGACY_ARITHMETIC_RESULT
    assert status(_facts("FIXTURE", bundle_a1="art:c"))[0] is EligibilityStatus.LEGACY_ARITHMETIC_RESULT
    assert status(_facts("FIXTURE", recon_a1=False))[0] is EligibilityStatus.LEGACY_ARITHMETIC_RESULT
    assert status(_facts("FIXTURE", preserved_copy=True))[0] is EligibilityStatus.LEGACY_ARITHMETIC_RESULT
    snap = snapshot(api)
    fx = api.ok("/s1/experiments/configs", {"label": "fx", "snapshot": snap, "adapter": "FIXTURE",
                                            "sweep_ticks": "ALL", "stability_tick": 5})["config"]["config_hash"]
    live_ok = config(api, snap, binding(api)["binding"]["binding_hash"], ticks=(0, 1, 2), stability=2)
    live_nr = config(api, snap, binding(api, "unreported_model")["binding"]["binding_hash"], ticks=(0, 1, 2),
                     stability=2)
    expect = {fx: ("ELIGIBLE", "STATIC_REPRODUCTION"), live_ok: ("ELIGIBLE", "INDEPENDENT_EXECUTION"),
              live_nr: ("LEGACY_ARITHMETIC_RESULT", "NONE")}
    for cfg, (status_, claim) in expect.items():
        body: dict[str, Any] = {"config": cfg}
        if cfg != fx:
            body["approval"] = approve(api, cfg)
        exp = api.ok("/s1/experiments/start", body, 202)["experiment_id"]
        el = payload(api, entries(api, exp, "measurement_eligibility")[-1], "measurement_eligibility")
        m10 = [(s.value, why) for k, s, why in el.entries if k.metric_id == "M10"]
        assert m10 and {s for s, _ in m10} == {status_}, (cfg, m10)
        se = payload(api, entries(api, exp, "stability_evidence")[-1], "stability_evidence")
        assert se.claim == claim and se.repetition == "RESWEEP_SAME_BUNDLE" and se.same_bundle


@S1("S1T-M10-02")
def test_legacy_arithmetic_result_keeps_the_value(api: Api) -> None:
    f = _facts("IMPORT")
    st, why = m10_status(_m10(), f, stability_evidence(f))
    assert st is EligibilityStatus.LEGACY_ARITHMETIC_RESULT and any("PRESERVED_COPY" in w for w in why)
    st, why = m10_status(_m10(MetricStatus.UNDEFINED), _facts("LIVE"), stability_evidence(_facts("LIVE")))
    assert st is EligibilityStatus.UNDEFINED and "W(S_shared) = 0" in why[0]
    assert m10_status(_m10(), None, None)[0] is EligibilityStatus.NOT_APPLICABLE
    snap = snapshot(api)
    cfg = config(api, snap, binding(api, "unreported_model")["binding"]["binding_hash"], ticks=(0, 1, 2), stability=2)
    exp = api.ok("/s1/experiments/start", {"config": cfg, "approval": approve(api, cfg)}, 202)["experiment_id"]
    rep = payload(api, entries(api, exp, "evaluation_report")[-1], "evaluation_report")
    cov = payload(api, entries(api, exp, "metric_coverage_record")[-1], "metric_coverage_record")
    for p in (p for p in cov.points if p.metric_key.metric_id == "M10"):
        r = next(r for r in rep.results if r.metric_id.value == "M10" and r.aggregation.value == p.metric_key.aggregation)
        assert p.eligibility is EligibilityStatus.LEGACY_ARITHMETIC_RESULT
        assert (p.numerator, p.denominator) == (r.numerator, r.denominator), "m10.py's value is shown unchanged"
    assert cov.reference_mass is not None
    _, c, e, u = cov.reference_mass[0]
    assert Fraction(c.n, c.d) + Fraction(e.n, e.d) + Fraction(u.n, u.d) > 0


# ---- TIME --------------------------------------------------------------------------------------------------
@S1("S1T-TIME-01")
def test_time_domains_in_schemas_and_hashes(api: Api) -> None:
    schemas = ROOT / "contracts" / "schemas_s1"
    for p in schemas.glob("*.schema.json"):
        text = p.read_text(encoding="utf-8")
        s = json.loads(text)

        def walk(node: Any, path: str) -> None:
            if isinstance(node, dict):
                for k, v in node.get("properties", {}).items():
                    if k.endswith("_at") or k == "at":
                        assert "x-cira-time-domain" in json.dumps(v) or "$ref" in v, f"{p.name}:{path}.{k}"
                for k, v in node.items():
                    walk(v, f"{path}.{k}")
            elif isinstance(node, list):
                for i, v in enumerate(node):
                    walk(v, f"{path}[{i}]")
        walk(s, "$")
    for t in ("condition_manifest", "realization_attestation", "series_comparison_report", "series_definition",
              "experiment_config", "measurement_eligibility", "stability_evidence", "metric_coverage_record",
              "live_sweep_record", "provider_request"):
        assert "x-cira-time-domain" not in (schemas / f"{t}.schema.json").read_text(encoding="utf-8"), \
            f"{t}: no wall clock in scientific artifacts (SR-06)"
    assert "T_exec" in (schemas / "series_cell_event.schema.json").read_text(encoding="utf-8")
    snap = snapshot(api)
    b = binding(api)
    c1 = config(api, snap, b["binding"]["binding_hash"])
    c2 = config(api, snap, b["binding"]["binding_hash"])
    assert c1 == c2, "configuration hashes carry no time"
    body = {"label": "S", "base": c1, "axes": [{"axis": "REPLICATE", "values": [0, 1]}]}
    s1 = api.ok("/s1/experiments/series", body)
    s2 = api.ok("/s1/experiments/series", {**body, "id": s1["series"]["id"]["id"]})
    assert s1["plan"]["cell_plan_hash"] == s2["plan"]["cell_plan_hash"]
    vid = s1["series"]["id"]
    st = api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid)}, 202)
    for c in st["cells"]:
        m = state(api).live.evidence.manifest(c["experiment_id"])
        assert m is not None and m.status == "COMPLETE"
    fps = {state(api).live.evidence.manifest(c["experiment_id"]).fingerprint for c in st["cells"]}  # type: ignore[union-attr]
    assert len(fps) == 1, "replicates under equal conditions have equal manifest fingerprints — time never enters"
