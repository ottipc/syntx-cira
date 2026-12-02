#!/usr/bin/env python3
"""S₁.1 P6 acceptance (v1.1 18.3, S1T-ACC-01…03) — the three acceptance scenarios over the public API.

The same scenario code runs in CI (in-process client, backend/tests/s1/test_p6_acceptance.py) and against a running
staging instance over HTTP. Providers in the scenarios are the in-process `fake` family: no network, no cost, no
egress. Nothing here touches a production system; `/data` is refused as data directory.

  python3 tools/cira_acceptance.py --local [--port 8010] [--dir staging-acceptance]
        starts a fresh backend process (uvicorn, 127.0.0.1) on its own data directory and vault key, runs
        ACC-01…03 over HTTP, stops it and writes acceptance_report.json + .md into the directory
  python3 tools/cira_acceptance.py --api http://127.0.0.1:8000 --token <owner token>
        against an already running staging instance (expects a fresh CIRA_DATA)

ACC-01 names "über die Oberfläche": the S₁ configuration UI is the Gemini work package (v1.1 20). This tool
accepts the API the UI is built on (14.2/14.3); the UI walk-through itself is part of the OB release.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

# ---- client ----------------------------------------------------------------------------------------------------


class AcceptanceError(AssertionError):
    pass


def need(cond: Any, what: str) -> None:
    if not cond:
        raise AcceptanceError(what)


class Client:
    """Minimal API client: get/post return (status, json). Subclasses provide `_get` and `_post`."""

    def _get(self, path: str) -> tuple[int, Any]:
        raise NotImplementedError

    def _post(self, path: str, body: Any) -> tuple[int, Any]:
        raise NotImplementedError

    def get(self, path: str) -> Any:
        st, js = self._get(path)
        need(st < 300, f"GET {path} → {st} {json.dumps(js)[:400]}")
        return js

    def post(self, path: str, body: Any = None) -> tuple[int, Any]:
        return self._post(path, body if body is not None else {})

    def ok(self, path: str, body: Any = None) -> Any:
        st, js = self.post(path, body)
        need(st < 300, f"POST {path} → {st} {json.dumps(js)[:400]}")
        return js


class HttpClient(Client):
    def __init__(self, base: str, token: str) -> None:
        self.base, self.token = base.rstrip("/"), token

    def _req(self, method: str, path: str, body: Any = None) -> tuple[int, Any]:
        data = json.dumps(body).encode() if body is not None else None
        h = {"Authorization": f"Bearer {self.token}", "Accept": "application/json"}
        if method == "POST":
            h.update({"Content-Type": "application/json", "Idempotency-Key": uuid.uuid4().hex})
        req = urllib.request.Request(self.base + path, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310 — local staging URL given by the owner
                raw = r.read()
                return r.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, raw.decode("utf-8", "replace")

    def _get(self, path: str) -> tuple[int, Any]:
        return self._req("GET", path)

    def _post(self, path: str, body: Any) -> tuple[int, Any]:
        return self._req("POST", path, body)


class LocalClient(Client):
    """Wraps a FastAPI TestClient (CI)."""

    def __init__(self, test_client: Any, token: str) -> None:
        self.c, self.h = test_client, {"Authorization": f"Bearer {token}"}

    def _get(self, path: str) -> tuple[int, Any]:
        r = self.c.get(path, headers=self.h)
        return r.status_code, r.json()

    def _post(self, path: str, body: Any) -> tuple[int, Any]:
        r = self.c.post(path, json=body, headers={**self.h, "Idempotency-Key": uuid.uuid4().hex})
        return r.status_code, r.json()


def wait(fn: Callable[[], tuple[bool, Any]], what: str, timeout_s: float = 600.0) -> Any:
    end = time.monotonic() + timeout_s
    while True:
        done, val = fn()
        if done:
            return val
        need(time.monotonic() < end, f"{what}: not finished after {timeout_s:.0f} s ({val})")
        time.sleep(0.5)


TERMINAL = {"COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED", "INTERRUPTED"}


def wait_experiment(c: Client, exp: str) -> dict[str, Any]:
    def poll() -> tuple[bool, Any]:
        s = c.get(f"/s1/experiments/{exp}/status")
        return s["status"] in TERMINAL, s
    return wait(poll, exp)  # type: ignore[no-any-return]


def wait_series(c: Client, sid: str) -> dict[str, Any]:
    def poll() -> tuple[bool, Any]:
        s = c.get(f"/s1/experiments/series/{sid}")
        return s["status"] in TERMINAL, s
    return wait(poll, sid)  # type: ignore[no-any-return]


# ---- shared building blocks --------------------------------------------------------------------------------------
FIX = {"TOPOLOGY": "topo:fx_04_11", "GOVERNANCE": "gov:fx", "SCENARIO": "scn:fx_base", "ANNOTATIONS": "scn:fx_base",
       "OBSERVATION_CONFIG": "ocfg:fx_partial", "TARGET": "tgt:fx", "WEIGHT_SET": "ws:fx_default"}
PROFILE = {"purpose": "S1 acceptance", "forward_instructions": "Mandate: reconstruct the observed system.",
           "inverse_instructions": "Mandate: assess the target against the observations."}
ACCEPTANCE_SECRET = "sk-acceptance-dummy-not-a-real-key"


def latest(c: Client, kind: str, lid: str) -> dict[str, Any]:
    return c.get(f"/s1/data/definitions/{kind}/{lid}")["revisions"][-1]  # type: ignore[no-any-return]


def job(c: Client, out: dict[str, Any], what: str) -> dict[str, Any]:
    """Result of a 202 job answer (14.1): inline when the job already finished, else after polling the job."""
    if "result" in out:
        return {"state": out["state"], "result": out["result"], "error": out.get("error")}
    jid = out["job_id"]
    evs = wait(lambda: (lambda e: (e[-1]["state"] in TERMINAL, e))(c.get(f"/s1/exec/jobs/{jid}")), what)
    st, js = c._get(f"/s1/exec/jobs/{jid}/result")
    need(st == 200, f"{what}: job result {st} {js}")
    return {"state": evs[-1]["state"], "result": js["result"], "error": evs[-1].get("error")}


def validate(c: Client, kind: str, lid: str, bases: dict[str, Any]) -> dict[str, Any]:
    out = job(c, c.ok(f"/s1/data/definitions/{kind}/{lid}/validate", {"bases": bases}), f"validate {kind} {lid}")
    need(out["state"] == "COMPLETED" and out["result"]["report"]["status"] == "VALID",
         f"{kind} {lid} not VALID: {out}")
    return out["result"]  # type: ignore[no-any-return]


def freeze(c: Client, kind: str, lid: str, rev: int = 0) -> None:
    st, js = c.post(f"/s1/data/definitions/{kind}/{lid}/freeze", {"revision": rev})
    need(st == 200 and js["status"] == "FROZEN", f"freeze {kind} {lid}: {st} {js}")


def fixture_library(c: Client) -> dict[str, dict[str, Any]]:
    """The seven synthetic fixture definitions, validated against each other and frozen (reused when present)."""
    ids: dict[str, dict[str, Any]] = {}
    for k, fid in FIX.items():
        st, js = c._get(f"/s1/data/definitions/{k}/{fid}")
        ids[k] = js["revisions"][-1]["revision"]["id"] if st == 200 else \
            c.ok("/s1/data/definitions", {"kind": k, "derive_from_fixture": fid})["id"]
    plan = {"TOPOLOGY": {}, "GOVERNANCE": {}, "SCENARIO": {}, "ANNOTATIONS": {},
            "OBSERVATION_CONFIG": {"TOPOLOGY": ids["TOPOLOGY"], "GOVERNANCE": ids["GOVERNANCE"]},
            "TARGET": {"TOPOLOGY": ids["TOPOLOGY"], "GOVERNANCE": ids["GOVERNANCE"],
                       "OBSERVATION_CONFIG": ids["OBSERVATION_CONFIG"]},
            "WEIGHT_SET": {"TOPOLOGY": ids["TOPOLOGY"]}}
    for k, bases in plan.items():
        if latest(c, k, ids[k]["id"])["effective_status"] != "FROZEN":
            validate(c, k, ids[k]["id"], bases)
            freeze(c, k, ids[k]["id"], ids[k]["revision"])
    return ids


def snapshot(c: Client, defs: dict[str, Any], label: str) -> dict[str, Any]:
    out = job(c, c.ok("/s1/data/snapshots", {"label": label, "definitions": defs}), f"snapshot {label}")
    need(out["state"] == "COMPLETED", f"snapshot {label}: {out}")
    return out["result"]["snapshot"]  # type: ignore[no-any-return]


def fake_binding(c: Client, models: tuple[str, ...] = ("fake-model-1",), customer_allowed: bool = False
                 ) -> dict[str, Any]:
    p = c.ok("/s1/ai/providers", {"label": "fake (acceptance)", "family_id": "fake", "endpoint": "http://fake.local",
                                  "endpoint_class": "SELF_HOSTED", "auth_scheme": "NONE", "settings": {},
                                  "customer_data_allowed": customer_allowed})
    ps = c.ok("/s1/ai/parameter-sets", {"label": "acceptance", "family_id": "fake", "values": {"seed": 1}})
    pr = c.ok("/s1/ai/profiles", PROFILE)
    out: dict[str, Any] = {"provider": p, "params": ps, "profile": pr, "bindings": []}
    for mid in models:
        m = c.ok("/s1/ai/models", {"label": mid, "provider": p["id"], "model_id": mid, "pinning": "PINNED",
                                   "context_window_tokens": 200_000, "max_output_tokens": 4000,
                                   "context_bound": "LOCAL_TOKENIZER", "settings": {"behaviour": "echo_valid"}})
        out["bindings"].append(c.ok("/s1/ai/bindings", {"provider": p["id"], "model": m["id"],
                                                         "parameters": ps["id"], "profile": pr["id"]})["binding_hash"])
    return out


# ---- S1T-ACC-01 ----------------------------------------------------------------------------------------------
def acc_01(c: Client) -> dict[str, Any]:
    """Provider, model, parameters, credential, profile → sealed binding → readiness R0–R4 visible."""
    plugins = c.get("/s1/ai/plugins")
    fam = next((p for p in plugins if p["family_id"] == "openai_compatible"), None)
    need(fam is not None and any(x["preset_id"] == "openai" for x in fam["presets"]), "openai preset offered")
    pre = next(x for x in fam["presets"] if x["preset_id"] == "openai")
    for ref in ("contract/provider_config", "contract/model_config", "contract/parameter_set",
                "contract/credential", "contract/engine_profile", "contract/binding",
                "provider/openai_compatible/config", "provider/openai_compatible/model",
                "provider/openai_compatible/parameters"):
        st, _ = c._get(f"/s1/schemas/{ref}")
        need(st == 200, f"form schema {ref} served for the UI ({st})")
    prov = c.ok("/s1/ai/providers", {**pre["provider"], "label": "OpenAI (acceptance)"})
    need(prov["customer_data_allowed"] is False, "customer data off by default")
    mdl = c.ok("/s1/ai/models", {**pre["model"], "provider": prov["id"]})
    par = c.ok("/s1/ai/parameter-sets", {"label": "acceptance", "family_id": "openai_compatible",
                                         "values": pre["parameters"]})
    prof = c.ok("/s1/ai/profiles", PROFILE)
    cred = c.ok("/s1/ai/credentials", {"provider": prov["id"]["id"], "alias": "acceptance",
                                       "secret": ACCEPTANCE_SECRET})
    need(ACCEPTANCE_SECRET not in json.dumps(cred) and ACCEPTANCE_SECRET not in json.dumps(
        c.get("/s1/ai/credentials")), "the secret is never echoed")
    b = c.ok("/s1/ai/bindings", {"provider": prov["id"], "model": mdl["id"], "parameters": par["id"],
                                 "profile": prof["id"], "credential": cred["id"]})
    bh = b["binding_hash"]
    need(bh.startswith("sha256:"), "binding sealed with a content hash")
    again = c.ok("/s1/ai/bindings", {"provider": prov["id"], "model": mdl["id"], "parameters": par["id"],
                                     "profile": prof["id"], "credential": cred["id"]})
    need(again["binding_hash"] == bh, "same parts ⇒ same sealed binding")
    levels = c.get(f"/s1/ai/bindings/{bh}/readiness")["levels"]
    states = {x["level"]: x["state"] for x in levels}
    need(sorted(states) == ["R0", "R1", "R2", "R3", "R4"], f"readiness R0–R4 visible: {states}")
    return {"binding": bh, "readiness": states,
            "reasons": {x["level"]: x.get("reasons", []) for x in levels if x["state"] != "READY"}}


# ---- S1T-ACC-02 ----------------------------------------------------------------------------------------------
ASSETS = {"site": "Nord",
          "assets": [{"code": "P1", "name": "Pumpe Nord 1"}, {"code": "P2", "name": "Pumpe Nord 2"},
                     {"code": "V1", "name": "Ventil 1"}],
          "links": [{"from": "P2", "to": "P1"}, {"from": "V1", "to": "P2"}]}
CRITICALITY = {"set": "nord_criticality", "default": {"n": 1, "d": 1},
               "weights": [{"attr": "attr:n03/state", "n": 3, "d": 1}, {"attr": "attr:n05/state", "n": 2, "d": 1}]}


def _const(target: str, value: Any) -> dict[str, Any]:
    return {"target_path": target, "transform": "constant", "args": {"value": value}}


def topology_mapping() -> dict[str, Any]:
    attr = {"target_collection": "attributes", "source_iterator": "@",
            "key_rule": {"target_path": "attribute_id", "transform": "id_compose",
                         "args": {"prefix": "attr", "parts": ["@.code", "status"], "separator": "/"}},
            "fields": [_const("name", "status"), _const("domain_ref", "dom:status"),
                       _const("applicability", "APPLICABLE")]}
    return {"label": "Customer asset register", "targets": ["TOPOLOGY"],
            "scalars": [{"target_path": "topology.topology_id", "transform": "id_compose",
                         "args": {"prefix": "topo", "parts": ["$.site"]}},
                        _const("topology.version", "1.0.0"),
                        _const("topology.node_types", [{"type_id": "type:asset", "label": "Asset"}]),
                        _const("topology.value_domains", [{"domain_id": "dom:status", "version": "1.0.0",
                                                           "symbols": ["OK", "FAULT"]}])],
            "collections": [
                {"target_collection": "topology.nodes", "source_iterator": "$.assets[*]",
                 "key_rule": {"target_path": "node_id", "transform": "id_compose",
                              "args": {"prefix": "node", "parts": ["@.code"]}},
                 "fields": [_const("node_type", "type:asset"), _const("version", "1.0.0"),
                            {"target_path": "label", "source_path": "@.name"}], "children": [attr]},
                {"target_collection": "topology.relations", "source_iterator": "$.links[*]",
                 "key_rule": {"target_path": "relation_id", "transform": "id_compose",
                              "args": {"prefix": "rel", "parts": ["depends_on", "@.from", "@.to"], "separator": ":"}},
                 "fields": [_const("relation_type", "depends_on"), _const("version", "1.0.0"),
                            {"target_path": "source", "transform": "id_compose",
                             "args": {"prefix": "node", "parts": ["@.from"]}},
                            {"target_path": "target", "transform": "id_compose",
                             "args": {"prefix": "node", "parts": ["@.to"]}}]}]}


def weight_mapping() -> dict[str, Any]:
    return {"label": "Customer criticality weights", "targets": ["WEIGHT_SET"],
            "scalars": [{"target_path": "weight_set.weight_set_id", "transform": "id_compose",
                         "args": {"prefix": "ws", "parts": ["$.set"]}},
                        _const("weight_set.version", "1.0.0"),
                        {"target_path": "weight_set.default_weight.n", "source_path": "$.default.n"},
                        {"target_path": "weight_set.default_weight.d", "source_path": "$.default.d"}],
            "collections": [
                {"target_collection": "weight_set.weights", "source_iterator": "$.weights[*]",
                 "key_rule": {"target_path": "attribute_ref", "source_path": "@.attr"},
                 "fields": [{"target_path": "weight.n", "source_path": "@.n"},
                            {"target_path": "weight.d", "source_path": "@.d"}]}]}


def upload(c: Client, doc: Any, label: str) -> str:
    return c.ok("/s1/data/sources", {"label": label, "origin": "CUSTOMER",  # type: ignore[no-any-return]
                                     "body_b64": base64.b64encode(json.dumps(doc).encode()).decode()})["source"]


def intake(c: Client, src: str, mapping: dict[str, Any]) -> dict[str, Any]:
    out = c.ok("/s1/data/intakes", {"source": src, "mapping": mapping["id"]})
    res = job(c, out, "intake")
    evs = c.get(f"/s1/data/intakes/{out['intake_id']}")["events"]
    need(res["state"] == "COMPLETED" and evs[-1]["status"] == "VALIDATED", f"intake: {res} {evs[-1]}")
    return {"intake_id": out["intake_id"], "events": [e["status"] for e in evs]}


def acc_02(c: Client) -> dict[str, Any]:
    """Customer JSON → mapping + preview → intake → validate, freeze → snapshot; origin CUSTOMER everywhere."""
    lib = fixture_library(c)
    # (a) customer asset register → topology
    src_a = upload(c, ASSETS, "customer asset register")
    m_a = c.ok("/s1/data/mappings", topology_mapping())
    prev = c.ok(f"/s1/data/mappings/{m_a['id']['id']}/preview", {"source": src_a})
    need(prev["preview"] is True and len(prev["canonical"]["topology"]["nodes"]) == 3, "preview shows 3 nodes")
    in_a = intake(c, src_a, m_a)
    topo = latest(c, "TOPOLOGY", "topo:nord")
    need(topo["revision"]["origin"] == "CUSTOMER" and topo["revision"]["derivation"] == "FROM_MAPPING",
         f"customer topology from the mapping: {topo['revision']}")
    validate(c, "TOPOLOGY", "topo:nord", {})
    freeze(c, "TOPOLOGY", "topo:nord", topo["revision"]["id"]["revision"])
    need(latest(c, "TOPOLOGY", "topo:nord")["effective_status"] == "FROZEN", "customer topology FROZEN")
    # (b) customer criticality weights for the synthetic system → weight set → customer snapshot
    src_w = upload(c, CRITICALITY, "customer criticality weights")
    m_w = c.ok("/s1/data/mappings", weight_mapping())
    prev_w = c.ok(f"/s1/data/mappings/{m_w['id']['id']}/preview", {"source": src_w})
    need(len(prev_w["canonical"]["weight_set"]["weights"]) == 2, "preview shows 2 weights")
    in_w = intake(c, src_w, m_w)
    ws = latest(c, "WEIGHT_SET", "ws:nord_criticality")
    need(ws["revision"]["origin"] == "CUSTOMER", "customer weight set")
    validate(c, "WEIGHT_SET", "ws:nord_criticality", {"TOPOLOGY": lib["TOPOLOGY"]})
    freeze(c, "WEIGHT_SET", "ws:nord_criticality", ws["revision"]["id"]["revision"])
    defs = {**lib, "WEIGHT_SET": ws["revision"]["id"]}
    snap = snapshot(c, defs, "customer weights on the synthetic system")
    need(snap["definitions"]["origin"] == "CUSTOMER" and snap["definitions"]["closure"] == "CLOSED",
         f"snapshot origin CUSTOMER, closed: {snap['definitions']}")
    use = c.get(f"/s1/data/snapshots/{snap['snapshot_hash']}")["use_view"]
    need(use["origin"] == "CUSTOMER" and use["definition_status_ok"] is True, f"use view: {use}")
    return {"topology": "topo:nord", "intake_topology": in_a, "weight_set": "ws:nord_criticality",
            "intake_weights": in_w, "customer_snapshot": snap["snapshot_hash"],
            "origin": {"sources": "CUSTOMER", "topology": topo["revision"]["origin"],
                       "weight_set": ws["revision"]["origin"], "snapshot": snap["definitions"]["origin"],
                       "use_view": use["origin"]}}


# ---- S1T-ACC-03 ----------------------------------------------------------------------------------------------
def acc_03(c: Client, customer_snapshot: str | None) -> dict[str, Any]:
    """Series MODEL × THETA × REPLICATE on a synthetic snapshot: preflight → estimate → approval → run →
    comparison with state and numeric comparison apart; a customer snapshot to an endpoint without release is
    blocked before sending."""
    lib = fixture_library(c)
    snap = snapshot(c, lib, "synthetic fixture set")
    need(snap["definitions"]["origin"] == "SYNTHETIC", "synthetic snapshot")
    t = c.ok("/s1/data/definitions", {"kind": "OBSERVATION_CONFIG", "derive_from_fixture": "ocfg:fx_tight"}) \
        if c._get("/s1/data/definitions/OBSERVATION_CONFIG/ocfg:fx_tight")[0] != 200 else \
        {"id": latest(c, "OBSERVATION_CONFIG", "ocfg:fx_tight")["revision"]["id"]}
    if latest(c, "OBSERVATION_CONFIG", "ocfg:fx_tight")["effective_status"] != "FROZEN":
        validate(c, "OBSERVATION_CONFIG", "ocfg:fx_tight",
                 {"TOPOLOGY": lib["TOPOLOGY"], "GOVERNANCE": lib["GOVERNANCE"]})
        freeze(c, "OBSERVATION_CONFIG", "ocfg:fx_tight", t["id"]["revision"])
    fb = fake_binding(c, ("fake-model-1", "fake-model-2"))
    b1, b2 = fb["bindings"]
    cfg = c.ok("/s1/experiments/configs", {"label": "acceptance", "snapshot": snap["snapshot_hash"],
                                           "adapter": "LIVE", "binding": b1, "sweep_ticks": [2, 3],
                                           "stability_tick": 3})["config"]["config_hash"]
    s = c.ok("/s1/experiments/series", {"label": "ACC-03", "base": cfg, "axes": [
        {"axis": "MODEL", "values": [b1, b2]},
        {"axis": "THETA", "values": [lib["OBSERVATION_CONFIG"], t["id"]]},
        {"axis": "REPLICATE", "values": [0, 1]}]})
    vid = s["series"]["id"]
    need(len(s["plan"]["cells"]) == 8, "2 × 2 × 2 cells")
    pf = c.ok(f"/s1/experiments/series/{vid['id']}/preflight", {})
    need(pf["valid"] is True and pf["send_permitted"] is False and pf["kind"] == "PREVIEW", f"preflight: {pf}")
    est = pf["estimate"]
    need(est["kind"] == "BOUNDED" and est["planned_calls"] == 8 * 6, f"estimate: {est}")
    need(set(est) >= {"planned_calls", "input_tokens_upper", "output_tokens_upper"} and
         not any(k for k in est if "cost" in k or "price" in k), "estimate in calls and tokens only")
    appr = c.ok("/s1/experiments/approvals", {"subject_kind": "series_definition", "series": vid,
                                              "limits": {"max_calls": est["planned_calls"],
                                                         "max_output_tokens_total": est["output_tokens_upper"]},
                                              "rationale": "S1T-ACC-03"})["approval"]["id"]
    st = c.ok("/s1/experiments/start", {"series": vid, "approval": appr})
    done = wait_series(c, vid["id"])
    need(done["status"] == "COMPLETED", f"series COMPLETED: {done['status']} {done.get('counts')}")
    rep = c.get(f"/s1/experiments/series/{vid['id']}/comparison")
    need(rep["cell_counts"] == {"COMPLETED": 8}, f"cells: {rep['cell_counts']}")
    axes = {g["axis"] for g in rep["groups"]}
    need(axes == {"MODEL", "THETA", "REPLICATE"}, f"groups per axis: {axes}")
    evs = [x for g in rep["groups"] for x in g["evidence"]]
    need(evs and all("state_comparison" in x and "numeric_comparison" in x for x in evs),
         "every pair carries a state comparison and a numeric comparison, separately")
    need(all((x["numeric_comparison"] == "EVALUABLE") == (x.get("difference") is not None) for x in evs),
         "a difference only where the numeric comparison is EVALUABLE")
    by_axis: dict[str, dict[str, set[str]]] = {}
    for g in rep["groups"]:
        a = by_axis.setdefault(g["axis"], {"state": set(), "numeric": set()})
        a["state"].update(x["state_comparison"] for x in g["evidence"])
        a["numeric"].update(x["numeric_comparison"] for x in g["evidence"])
    usage = c.ok(f"/s1/experiments/approvals/{appr}/revoke", {})["usage"]
    need(usage["calls_used"] <= est["planned_calls"], f"calls within the approval: {usage}")
    out: dict[str, Any] = {"series": vid, "cells": 8, "estimate": {k: est[k] for k in (
        "planned_calls", "input_tokens_upper", "output_tokens_upper")}, "calls_used": usage["calls_used"],
        "comparison": {k: {"state": sorted(v["state"]), "numeric": sorted(v["numeric"])} for k, v in by_axis.items()},
        "experiments": [x["experiment_id"] for x in st["cells"]]}
    # customer snapshot to an endpoint without release ⇒ blocked before sending
    if customer_snapshot is not None:
        ccfg = c.ok("/s1/experiments/configs", {"label": "customer", "snapshot": customer_snapshot,
                                                "adapter": "LIVE", "binding": b1, "sweep_ticks": [0],
                                                "stability_tick": "DISABLED"})["config"]["config_hash"]
        ca = c.ok("/s1/experiments/approvals", {"subject": ccfg, "rationale": "S1T-ACC-03 customer",
                                                "limits": {"max_calls": 2, "max_output_tokens_total": 10_000},
                                                "customer_data": False})["approval"]["id"]
        cs = c.ok("/s1/experiments/start", {"config": ccfg, "approval": ca})
        cst = wait_experiment(c, cs["experiment_id"])
        calls = c.get(f"/s1/exec/calls?experiment_id={cs['experiment_id']}")
        reasons = {x["events"][-1].get("reason") for x in calls}
        need(calls and reasons == {"CUSTOMER_DATA_NOT_ALLOWED"}, f"customer data blocked: {reasons}")
        need(not any(e["state"] == "DISPATCH_INTENT" for x in calls for e in x["events"]),
             "nothing was dispatched")
        # 11.1: the subject status aggregates every planned slot. Local stages (emulation, observation) run, so a run
        # whose model slots are all blocked is PARTIAL by contract — the slots say what was blocked.
        slots = {f"{s['slot']['stage']}" + (f"/t{s['slot']['tick']}" if s["slot"]["tick"] is not None else ""):
                 (s["status"], (s.get("error") or {}).get("code")) for s in cst["slots"]}
        model = {k: v for k, v in slots.items() if k.split("/")[0] in ("FORWARD", "INVERSE", "STABILITY")}
        need(model and all(v == ("BLOCKED", "CUSTOMER_DATA_NOT_ALLOWED") for v in model.values()),
             f"every model slot BLOCKED (CUSTOMER_DATA_NOT_ALLOWED): {model}")
        need(slots.get("EMULATION", ("",))[0] == "COMPLETED" and slots.get("OBSERVATION", ("",))[0] == "COMPLETED",
             f"local stages ran: {slots}")
        need(cst["status"] == "PARTIAL", f"subject status by 11.1 (local stages done, model slots blocked): {cst}")
        out["customer_block"] = {"experiment": cs["experiment_id"], "status": cst["status"],
                                 "status_reason": "11.1: local stages COMPLETED, every model slot BLOCKED",
                                 "model_slots": {k: v[0] for k, v in sorted(model.items())},
                                 "local_slots": {k: v[0] for k, v in sorted(slots.items()) if k not in model},
                                 "reasons": sorted(r for r in reasons if r), "dispatched": 0}
    return out


SCENARIOS = (("S1T-ACC-01", "AI configuration → sealed binding → readiness R0–R4"),
             ("S1T-ACC-02", "customer JSON → mapping/preview → intake → validate/freeze → snapshot (CUSTOMER)"),
             ("S1T-ACC-03", "series MODEL × THETA × REPLICATE → comparison; customer snapshot blocked before send"))


def run_all(c: Client, log: Callable[[str], None] = print) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    customer: str | None = None
    for sid, title in SCENARIOS:
        t0 = time.monotonic()
        try:
            if sid == "S1T-ACC-01":
                ev = acc_01(c)
            elif sid == "S1T-ACC-02":
                ev = acc_02(c)
                customer = ev["customer_snapshot"]
            else:
                ev = acc_03(c, customer)
            results.append({"id": sid, "title": title, "result": "PASS", "evidence": ev,
                            "seconds": round(time.monotonic() - t0, 1)})
            log(f"PASS {sid}  {title}")
        except AcceptanceError as e:
            results.append({"id": sid, "title": title, "result": "FAIL", "failure": str(e),
                            "seconds": round(time.monotonic() - t0, 1)})
            log(f"FAIL {sid}  {title}\n     {e}")
    return results


# ---- staging run -------------------------------------------------------------------------------------------------
def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _report_md(results: list[dict[str, Any]], meta: dict[str, Any]) -> str:
    lines = ["# S₁.1 P6 · Abnahme S1T-ACC-01…03", "",
             f"Stand {meta['when']} · Commit `{meta['commit']}` · API {meta['api']} · Daten `{meta['data']}`", "",
             "| Szenario | Ergebnis | Dauer |", "|---|---|---|"]
    lines += [f"| {r['id']} {r['title']} | **{r['result']}** | {r['seconds']} s |" for r in results]
    for r in results:
        lines += ["", f"## {r['id']}", "", "```json",
                  json.dumps(r.get("evidence") or {"failure": r.get("failure")}, indent=2, ensure_ascii=False), "```"]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="cira_acceptance.py", description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--local", action="store_true", help="start a fresh local staging backend and run against it")
    g.add_argument("--api", help="base URL of a running staging instance")
    ap.add_argument("--token", default=os.environ.get("CIRA_OWNER_TOKEN"), help="owner token (with --api)")
    ap.add_argument("--port", type=int, default=0, help="port for --local (default: a free port)")
    ap.add_argument("--dir", default="staging-acceptance", help="working directory for --local and the report")
    a = ap.parse_args(argv[1:])
    work = Path(a.dir).resolve()
    if str(work).startswith("/data"):
        print("refused: /data is the production data path", file=sys.stderr)
        return 2
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip() or "?"
    proc = None
    try:
        if a.local:
            if work.exists():
                shutil.rmtree(work)
            data, key = work / "data", work / "vault.key"
            data.mkdir(parents=True)
            sys.path.insert(0, str(ROOT / "backend"))
            from app.execution.vault import Vault
            from app.identity import owner_token
            key.write_text(Vault.new_key_b64())
            os.chmod(key, 0o600)
            token = owner_token.create_or_rotate(data)
            port = a.port or _free_port()
            env = {**os.environ, "CIRA_DATA": str(data), "CIRA_VAULT_KEY_FILE": str(key),
                   "CIRA_EGRESS_ALLOWLIST": "", "PYTHONDONTWRITEBYTECODE": "1"}
            env.pop("OPENAI_API_KEY", None)
            log = (work / "server.log").open("w")
            proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "--factory", "app.api.main:create_app",
                                     "--host", "127.0.0.1", "--port", str(port)], cwd=ROOT / "backend", env=env,
                                    stdout=log, stderr=subprocess.STDOUT)
            base = f"http://127.0.0.1:{port}"
            end = time.monotonic() + 60
            while True:
                try:
                    with urllib.request.urlopen(base + "/health", timeout=2) as r:  # noqa: S310
                        if json.loads(r.read())["status"] == "ok":
                            break
                except (OSError, ValueError):
                    pass
                if proc.poll() is not None or time.monotonic() > end:
                    print(f"backend did not start, see {work / 'server.log'}", file=sys.stderr)
                    return 1
                time.sleep(0.3)
            print(f"staging backend {base} (data {data}, fake provider only, no egress)")
        else:
            if not a.token:
                print("--api needs --token or CIRA_OWNER_TOKEN", file=sys.stderr)
                return 2
            base, token, data = a.api, a.token, Path("(server)")
            work.mkdir(parents=True, exist_ok=True)
        results = run_all(HttpClient(base, token))
        meta = {"when": time.strftime("%Y-%m-%d %H:%M"), "commit": commit, "api": base, "data": str(data)}
        (work / "acceptance_report.json").write_text(json.dumps({"meta": meta, "results": results}, indent=2,
                                                                ensure_ascii=False))
        (work / "acceptance_report.md").write_text(_report_md(results, meta))
        passed = sum(r["result"] == "PASS" for r in results)
        print(f"{passed}/{len(results)} PASS · report {work / 'acceptance_report.md'}")
        return 0 if passed == len(results) else 1
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
