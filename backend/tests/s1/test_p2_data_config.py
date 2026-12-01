"""S₁.1 P2 — Dynamic Data Configuration (v1.1 09, 14.2 #18–35; tests MAP, DATA, DEF, TH, ACC-02 path)."""

from __future__ import annotations

import base64
import json
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.contracts.common import FieldId, load
from app.contracts.data import MappingSpec
from app.contracts.f06 import WeightSet
from app.data.mapping import apply_mapping
from app.execution.vault import Vault
from app.experiments.orchestrator import CreateRequest, Orchestrator
from app.identity import owner_token
from app.metrics.weights import validate_weights
from app.plugins import MappingContext, TransformError, default_registry
from app.plugins.transforms import EnumMap, IdCompose, Pseudonymize, TickMap, UnitScale, escape_local
from app.store import AccessViolation, ArtifactStore, FieldWriter
from app.topology import seal

S1 = pytest.mark.s1t
FIX = {"TOPOLOGY": "topo:fx_04_11", "GOVERNANCE": "gov:fx", "SCENARIO": "scn:fx_base", "ANNOTATIONS": "scn:fx_base",
       "OBSERVATION_CONFIG": "ocfg:fx_partial", "TARGET": "tgt:fx", "WEIGHT_SET": "ws:fx_default"}

CUSTOMER = {
    "site": "Nord",
    "assets": [
        {"code": "P1", "name": "Pumpe Nord 1", "lat": 52.52001, "lon": 13.40495},
        {"code": "P2", "name": "Pumpe Nord 2", "lat": 52.52002, "lon": 13.40496},
        {"code": "V1", "name": "Ventil 1", "lat": 52.52003, "lon": 13.40497},
    ],
    "links": [{"from": "P2", "to": "P1"}, {"from": "V1", "to": "P2"}],
}


def _const(target: str, value: Any) -> dict[str, Any]:
    return {"target_path": target, "transform": "constant", "args": {"value": value}}


def topo_mapping(**kw: Any) -> dict[str, Any]:
    node_fields = [_const("node_type", "type:asset"), _const("version", "1.0.0"),
                   {"target_path": "label", "source_path": "@.name"}]
    attr = {"target_collection": "attributes", "source_iterator": "@",
            "key_rule": {"target_path": "attribute_id", "transform": "id_compose",
                         "args": {"prefix": "attr", "parts": ["@.code", "status"], "separator": "/"}},
            "fields": [_const("name", "status"), _const("domain_ref", "dom:status"),
                       _const("applicability", "APPLICABLE")]}
    return {"label": "Customer assets", "targets": ["TOPOLOGY"],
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
                 "fields": node_fields, "children": [attr]},
                {"target_collection": "topology.relations", "source_iterator": "$.links[*]",
                 "key_rule": {"target_path": "relation_id", "transform": "id_compose",
                              "args": {"prefix": "rel", "parts": ["depends_on", "@.from", "@.to"], "separator": ":"}},
                 "fields": [_const("relation_type", "depends_on"), _const("version", "1.0.0"),
                            {"target_path": "source", "transform": "id_compose",
                             "args": {"prefix": "node", "parts": ["@.from"]}},
                            {"target_path": "target", "transform": "id_compose",
                             "args": {"prefix": "node", "parts": ["@.to"]}}]}],
            **kw}


class Api:
    def __init__(self, client: TestClient, token: str, root: Path) -> None:
        self.c, self.root = client, root
        self.h = {"Authorization": f"Bearer {token}"}

    def post(self, path: str, body: Any = None, key: str | None = None) -> Any:
        return self.c.post(path, json=body, headers={**self.h, "Idempotency-Key": key or uuid.uuid4().hex})

    def ok(self, path: str, body: Any = None, status: int | None = None) -> Any:
        r = self.post(path, body)
        assert r.status_code < 300 and (status is None or r.status_code == status), (path, r.status_code, r.text)
        return r.json()

    def get(self, path: str) -> Any:
        return self.c.get(path, headers=self.h)

    def source(self, doc: Any, origin: str = "CUSTOMER", raw: bytes | None = None) -> str:
        body = raw if raw is not None else json.dumps(doc).encode()
        return self.ok("/s1/data/sources", {"label": "src", "origin": origin,  # type: ignore[no-any-return]
                                            "body_b64": base64.b64encode(body).decode()})["source"]

    def fixture(self, kind: str) -> dict[str, Any]:
        return self.ok("/s1/data/definitions", {"kind": kind, "derive_from_fixture": FIX[kind]})  # type: ignore[no-any-return]

    def validate(self, kind: str, lid: str, bases: dict[str, Any] | None = None, rev: int | None = None) -> Any:
        body: dict[str, Any] = {"bases": bases or {}}
        if rev is not None:
            body["revision"] = rev
        out = self.ok(f"/s1/data/definitions/{kind}/{lid}/validate", body, 202)
        assert out["state"] == "COMPLETED", out
        return out["result"]

    def freeze(self, kind: str, lid: str, rev: int = 0, note: str | None = None) -> Any:
        return self.post(f"/s1/data/definitions/{kind}/{lid}/freeze", {"revision": rev, "note": note})


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Api]:
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    data = tmp_path / "data"
    token = owner_token.create_or_rotate(data)
    yield Api(TestClient(create_app(data, background=False)), token, data)


def fixture_library(api: Api, freeze: bool = True) -> dict[str, dict[str, Any]]:
    """All seven fixture definitions, validated against each other and (optionally) frozen."""
    d = {k: api.fixture(k) for k in FIX}
    vid = {k: v["id"] for k, v in d.items()}
    plan = {"TOPOLOGY": {}, "GOVERNANCE": {}, "SCENARIO": {}, "ANNOTATIONS": {},
            "OBSERVATION_CONFIG": {"TOPOLOGY": vid["TOPOLOGY"], "GOVERNANCE": vid["GOVERNANCE"]},
            "TARGET": {"TOPOLOGY": vid["TOPOLOGY"], "GOVERNANCE": vid["GOVERNANCE"],
                       "OBSERVATION_CONFIG": vid["OBSERVATION_CONFIG"]},
            "WEIGHT_SET": {"TOPOLOGY": vid["TOPOLOGY"]}}
    for k, bases in plan.items():
        res = api.validate(k, vid[k]["id"], bases)
        assert res["report"]["status"] == "VALID", (k, res["report"])
        if freeze:
            r = api.freeze(k, vid[k]["id"])
            assert r.status_code == 200 and r.json()["status"] == "FROZEN", r.text
    return d


# ---- MAP --------------------------------------------------------------------------------------------------
@S1("S1T-MAP-01")
def test_mapping_is_deterministic(api: Api) -> None:
    src = api.source(CUSTOMER)
    m = api.ok("/s1/data/mappings", topo_mapping())
    r1 = api.ok(f"/s1/data/mappings/{m['id']['id']}/preview", {"source": src, "sample": 1000})
    r2 = api.ok(f"/s1/data/mappings/{m['id']['id']}/preview", {"source": src, "sample": 1000})
    assert r1["canonical"] == r2["canonical"] and not r1["errors"]
    topo = r1["canonical"]["topology"]
    assert [n["node_id"] for n in topo["nodes"]] == ["node:p1", "node:p2", "node:v1"]
    assert topo["nodes"][0]["attributes"][0]["attribute_id"] == "attr:p1/status"
    assert [r["relation_id"] for r in topo["relations"]] == ["rel:depends_on:p2:p1", "rel:depends_on:v1:p2"]
    seal(load(__import__("app.contracts.f01", fromlist=["TopologyDefinition"]).TopologyDefinition, topo))
    i1 = api.ok("/s1/data/intakes", {"source": src, "mapping": m["id"]}, 202)
    i2 = api.ok("/s1/data/intakes", {"source": src, "mapping": m["id"]}, 202)
    d1 = i1["result"]["intake"]["result_definitions"]
    assert d1 == i2["result"]["intake"]["result_definitions"], "same source + mapping ⇒ same definition hashes"
    entry = api.get("/s1/data/definitions/TOPOLOGY/topo:nord").json()
    assert len(entry["revisions"]) == 1, "identical content creates no second revision"


@S1("S1T-MAP-02")
def test_transforms_individually() -> None:
    ctx = MappingContext(root={})
    em = EnumMap()
    assert em.apply("a", em.Args(table={"a": "OK"}), ctx) == "OK"
    with pytest.raises(TransformError):
        em.apply("b", em.Args(table={"a": "OK"}), ctx)
    assert escape_local("Pumpe Nord/3") == "pumpe~20nord~2f3" and escape_local("_x") == "x_x"
    ic = IdCompose()
    c2 = MappingContext(root={}, read=lambda p: {"@.a": "X 1", "@.b": None}.get(p))
    assert ic.apply(None, ic.Args(prefix="node", parts=["@.a", "lit"]), c2) == "node:x~201_lit"
    with pytest.raises(TransformError):
        ic.apply(None, ic.Args(prefix="node", parts=["@.b"]), c2)
    tm = TickMap()
    a = tm.Args(origin="2026-01-01T00:00:00Z", step_seconds=3600)
    assert tm.apply("2026-01-01T03:00:00Z", a, ctx) == 3
    with pytest.raises(TransformError):
        tm.apply("2026-01-01T03:30:00Z", a, ctx)
    assert tm.apply("2026-01-01T03:30:00Z", tm.Args(origin="2026-01-01T00:00:00Z", step_seconds=3600,
                                                     rounding="floor"), ctx) == 3
    with pytest.raises(TransformError):
        tm.apply("2025-12-31T23:00:00Z", a, ctx)
    us = UnitScale()
    assert us.apply("1.5", us.Args(numerator=2, denominator=3), ctx) == {"n": 1, "d": 1}
    assert us.apply(3, us.Args(numerator=1, denominator=4), ctx) == {"n": 3, "d": 4}
    for bad in (0.1, True, "-1", "x"):
        with pytest.raises(TransformError):
            us.apply(bad, us.Args(numerator=1), ctx)
    reg = default_registry()
    assert reg.transform("rename").apply({"a": 1, "b": 2}, reg.transform("rename").Args(keys={"a": "x"}), ctx) == \
        {"x": 1, "b": 2}
    assert reg.transform("constant").apply("ignored", reg.transform("constant").Args(value=[1]), ctx) == [1]
    ps = Pseudonymize()
    with pytest.raises(TransformError):
        ps.apply("x", ps.Args(prefix="node", namespace="n"), ctx)


@S1("S1T-MAP-03")
def test_null_policies() -> None:
    reg = default_registry()
    base = {"label": "n", "targets": ["WEIGHT_SET"], "id": {"id": "map:n", "revision": 0}, "source_format": "json"}

    def run(rule: dict[str, Any]) -> Any:
        spec = load(MappingSpec, {**base, "scalars": [_const("weight_set.weight_set_id", "ws:n"),
                                                       _const("weight_set.version", "1.0.0"), rule]})
        return apply_mapping({"w": None}, spec, reg)
    r = run({"target_path": "weight_set.default_weight", "source_path": "$.w"})
    assert ("weight_set.default_weight", "UNMAPPED") in r.dispositions and r.errors
    r = run({"target_path": "weight_set.default_weight", "source_path": "$.w", "required": False})
    assert ("weight_set.default_weight", "EXCLUDED") in r.dispositions and not r.errors
    assert r.canonical["weight_set"]["default_weight"] == {"n": 1, "d": 1}, "absent ⇒ S₀ contract default"
    r = run({"target_path": "weight_set.default_weight", "source_path": "$.w", "null_policy": "EXPLICIT_UNKNOWN"})
    assert ("weight_set.default_weight", "LOSSY_DECLARED") in r.dispositions
    assert r.errors, "an explicit null that the S₀ contract does not accept is reported, not repaired"
    r = run({"target_path": "weight_set.default_weight", "source_path": "$.missing",
             "null_policy": "NOT_APPLICABLE_IF_DECLARED"})
    assert ("weight_set.default_weight", "EXCLUDED") in r.dispositions and not r.errors


@S1("S1T-MAP-04")
def test_unmapped_and_ambiguous(api: Api) -> None:
    src = api.source(CUSTOMER)
    m = api.ok("/s1/data/mappings", topo_mapping())
    res = apply_mapping(CUSTOMER, load(MappingSpec, m), default_registry())
    unmapped = sorted(p for p, d in res.dispositions if d == "UNMAPPED")
    assert unmapped == [f"$.assets[{i}].{k}" for i in range(3) for k in ("lat", "lon")]
    strict = api.ok("/s1/data/mappings", topo_mapping(unmapped_policy="REJECT", label="strict"))
    out = api.ok("/s1/data/intakes", {"source": src, "mapping": strict["id"]}, 202)
    assert out["state"] == "FAILED" and out["result"]["intake"]["status"] == "FAILED"
    assert "unmapped_policy REJECT" in out["result"]["intake"]["errors"][0]["message"]
    dup = {**CUSTOMER, "assets": CUSTOMER["assets"] + [{"code": "p1", "name": "dup"}]}
    res = apply_mapping(dup, load(MappingSpec, m), default_registry())
    assert any(d == "AMBIGUOUS" for _, d in res.dispositions) and any("duplicate key" in e.message for e in res.errors)
    bad = api.post("/s1/data/mappings", {**topo_mapping(), "scalars": [{"target_path": "governance.x",
                                                                        "source_path": "$.x"}]})
    assert bad.status_code == 422 and "outside the declared targets" in bad.text
    bad = api.post("/s1/data/mappings", {**topo_mapping(), "scalars": [{"target_path": "topology.x",
                                                                        "transform": "nope"}]})
    assert bad.status_code == 422


@S1("S1T-MAP-05")
def test_pseudonyms_stable_and_table_only_in_vault(api: Api) -> None:
    spec = topo_mapping()
    spec["collections"][0]["fields"][2] = {"target_path": "label", "source_path": "@.name", "transform": "pseudonymize",
                                           "args": {"prefix": "lbl", "namespace": "assets"}}
    m = api.ok("/s1/data/mappings", spec)
    src = api.source(CUSTOMER)
    a = api.ok(f"/s1/data/mappings/{m['id']['id']}/preview", {"source": src})
    b = api.ok(f"/s1/data/mappings/{m['id']['id']}/preview", {"source": src})
    labels = [n["label"] for n in a["canonical"]["topology"]["nodes"]]
    assert labels == [n["label"] for n in b["canonical"]["topology"]["nodes"]]
    assert all(x.startswith("lbl:p") for x in labels) and len(set(labels)) == 3
    for p in api.root.rglob("*"):
        if p.is_file() and "_vault" not in p.parts:
            assert b"Pumpe Nord 1" not in p.read_bytes() or "objects" in p.parts, p  # only the raw source holds it
    vault_files = b"".join(p.read_bytes() for p in (api.root / "_vault").rglob("*") if p.is_file())
    assert b"Pumpe Nord" not in vault_files, "reverse table encrypted"


@S1("S1T-MAP-06")
def test_mapping_preview_is_not_persisted_and_sampled(api: Api) -> None:
    src = api.source(CUSTOMER)
    m = api.ok("/s1/data/mappings", topo_mapping())
    before = (api.root / "config" / "index.jsonl").read_text().count('"kind": "artifact"')
    r = api.ok(f"/s1/data/mappings/{m['id']['id']}/preview", {"source": src, "sample": 1})
    assert r["preview"] is True and len(r["canonical"]["topology"]["nodes"]) == 1
    after = (api.root / "config" / "index.jsonl").read_text().count('"kind": "artifact"')
    assert before == after, "preview writes no artifact"


# ---- DATA -------------------------------------------------------------------------------------------------
@S1("S1T-DATA-01")
def test_source_parser_limits_and_input_canon(api: Api) -> None:
    for raw, needle in ((b'{"a": 1, "a": 2}', "DR-07"), (b"\xff\xfe", "UTF-8"), (b"{not json", "not JSON"),
                        (json.dumps({"a": [[[[1]]]]}).encode() * 1, None)):
        r = api.post("/s1/data/sources", {"label": "x", "body_b64": base64.b64encode(raw).decode()})
        if needle is None:
            assert r.status_code == 201
        else:
            assert r.status_code == 422 and needle in r.text, (raw, r.text)
    deep = "[" * 70 + "]" * 70
    r = api.post("/s1/data/sources", {"label": "x", "body_b64": base64.b64encode(deep.encode()).decode()})
    assert r.status_code == 422 and "deeper" in r.text
    r = api.post("/s1/data/sources", {"label": "x", "body_b64": "%%%"})
    assert r.status_code == 422
    a = api.source(CUSTOMER)
    assert a == api.source(CUSTOMER), "same bytes ⇒ same source"
    assert len([x for x in api.get("/s1/data/parsers").json() if x["format_id"] == "json"]) == 1
    assert {t["transform_id"] for t in api.get("/s1/data/transforms").json()} == {
        "identity", "rename", "enum_map", "id_compose", "pseudonymize", "constant", "tick_map", "unit_scale"}


@S1("S1T-DATA-02")
def test_intake_chain_creates_customer_definitions(api: Api) -> None:
    src = api.source(CUSTOMER)
    m = api.ok("/s1/data/mappings", topo_mapping())
    out = api.ok("/s1/data/intakes", {"source": src, "mapping": m["id"]}, 202)
    assert out["state"] == "COMPLETED"
    evs = api.get(f"/s1/data/intakes/{out['intake_id']}").json()["events"]
    assert [e["status"] for e in evs] == ["CREATED", "UPLOADED", "PARSED", "MAPPED", "DEFINITIONS_CREATED",
                                          "VALIDATED"]
    d = api.get("/s1/data/definitions/TOPOLOGY/topo:nord").json()["revisions"][0]
    assert d["revision"]["derivation"] == "FROM_MAPPING" and d["revision"]["origin"] == "CUSTOMER"
    assert d["effective_status"] == "VALID" and d["report"]["status"] == "VALID"
    assert {r["rule_id"]: r["result"] for r in d["report"]["data_results"]}["DR-05"] == "PASS"
    broken = {**CUSTOMER, "links": [{"from": "P2"}]}
    out = api.ok("/s1/data/intakes", {"source": api.source(broken), "mapping": m["id"]}, 202)
    assert out["state"] == "FAILED"


@S1("S1T-DATA-03")
def test_data_rules(api: Api) -> None:
    from app.contracts.data import DefinitionKind
    from app.data.rules import data_rules
    topo = json.loads(json.dumps(api.ok(f"/s1/data/mappings/{api.ok('/s1/data/mappings', topo_mapping())['id']['id']}"
                                        f"/preview", {"source": api.source(CUSTOMER)})["canonical"]["topology"]))
    res = {r.rule_id: r.result for r in data_rules(DefinitionKind.TOPOLOGY, topo, True)}
    assert res == {"DR-01": "PASS", "DR-02": "PASS", "DR-03": "PASS", "DR-04": "PASS", "DR-05": "PASS",
                   "DR-06": "NOT_APPLICABLE", "DR-07": "PASS"}
    topo["nodes"][0]["label"] = "Pumpe am 52.52001, 13.40495"
    topo["nodes"][1]["label"] = "Kaiser-Friedrich-Str. 8"
    topo["relations"][0]["relation_type"] = "powers"
    topo["nodes"][2]["label"] = "Ventil é"
    res = {r.rule_id: r.result for r in data_rules(DefinitionKind.TOPOLOGY, topo, False)}
    assert res["DR-01"] == "REVIEW" and res["DR-02"] == "REVIEW" and res["DR-04"] == "FAIL"
    assert res["DR-05"] == "NOT_APPLICABLE" and res["DR-07"] == "FAIL"
    topo["nodes"][0]["node_id"] = "Node P1"
    assert {r.rule_id: r.result for r in data_rules(DefinitionKind.TOPOLOGY, topo, False)}["DR-03"] == "FAIL"


@S1("S1T-DATA-04")
def test_origin_inheritance_customer_to_snapshot(api: Api) -> None:
    lib = fixture_library(api, freeze=False)
    topo_ref = lib["TOPOLOGY"]["native_ref"]
    gov = api.get("/s1/data/definitions/GOVERNANCE/gov:fx").json()["revisions"][0]["native"]
    t = api.ok("/s1/data/definitions", {"kind": "TOPOLOGY", "origin": "CUSTOMER",
                                         "payload": {**api.get("/s1/data/definitions/TOPOLOGY/topo:fx_04_11").json()[
                                             "revisions"][0]["native"], "topology_id": "topo:cust"}})
    assert t["origin"] == "CUSTOMER"
    ref = {"artifact_id": t["native_ref"]["locator"], "artifact_type": "topology_definition",
           "content_hash": t["native_ref"]["content_hash"]}
    g = api.ok("/s1/data/definitions", {"kind": "GOVERNANCE", "origin": "SYNTHETIC",
                                         "payload": {**gov, "governance_id": "gov:cust", "topology_ref": ref}})
    assert g["origin"] == "CUSTOMER", "a content reference to customer data makes the dependent customer data"
    assert topo_ref["content_hash"] != t["native_ref"]["content_hash"]
    r = api.post("/s1/data/definitions", {"kind": "TOPOLOGY", "payload": {"topology_id": "topo:x"}})
    assert r.status_code == 422


@S1("S1T-DATA-05")
def test_weight_validation() -> None:
    from app.contracts.f01 import TopologyDefinition
    from app.experiments import catalog
    topo = catalog.get("topology_definition", "topo:fx_04_11")
    assert isinstance(topo, TopologyDefinition)
    it = seal(topo)
    attrs = [a.attribute_id for n in topo.nodes for a in n.attributes]
    ok = validate_weights(it, load(WeightSet, {"weight_set_id": "ws:a", "version": "1.0.0"}))
    assert ok.structure == "VALID" and ok.mass == "POSITIVE"
    sparse = validate_weights(it, load(WeightSet, {"weight_set_id": "ws:a", "version": "1.0.0",
                                                   "default_weight": {"n": 0, "d": 1},
                                                   "weights": [{"attribute_ref": attrs[0], "weight": {"n": 2, "d": 1}}]}))
    assert sparse.structure == "VALID" and sparse.mass == "POSITIVE" and (sparse.total_mass_n, sparse.total_mass_d) == (2, 1)
    zero = validate_weights(it, load(WeightSet, {"weight_set_id": "ws:a", "version": "1.0.0",
                                                 "default_weight": {"n": 0, "d": 1}}))
    assert zero.mass == "ZERO"
    bad = validate_weights(it, load(WeightSet, {"weight_set_id": "ws:a", "version": "1.0.0", "weights": [
        {"attribute_ref": "attr:nope/x", "weight": {"n": 1, "d": 1}},
        {"attribute_ref": attrs[0], "weight": {"n": 1, "d": 1}}, {"attribute_ref": attrs[0], "weight": {"n": 1, "d": 2}}]}))
    assert bad.structure == "INVALID" and len(bad.problems) == 2


# ---- DEF --------------------------------------------------------------------------------------------------
@S1("S1T-DEF-01")
def test_freeze_rules(api: Api) -> None:
    t = api.fixture("TOPOLOGY")
    r = api.freeze("TOPOLOGY", "topo:fx_04_11")
    assert r.status_code == 422 and "DRAFT" in r.text
    api.validate("TOPOLOGY", "topo:fx_04_11")
    assert api.freeze("TOPOLOGY", "topo:fx_04_11").json()["status"] == "FROZEN"
    assert api.post("/s1/data/definitions/TOPOLOGY/topo:fx_04_11/validate", {}).status_code == 409
    src = api.source(CUSTOMER)
    api.ok("/s1/data/intakes", {"source": src, "mapping": api.ok("/s1/data/mappings", topo_mapping())["id"]}, 202)
    topo = api.get("/s1/data/definitions/TOPOLOGY/topo:nord").json()["revisions"][0]["native"]
    topo["nodes"][0]["label"] = "Hauptstraße 12"
    rv = api.ok("/s1/data/definitions", {"kind": "TOPOLOGY", "origin": "CUSTOMER", "payload": topo})
    assert rv["id"]["revision"] == 1 and rv["parent_revision"] == 0
    rep = api.validate("TOPOLOGY", "topo:nord", rev=1)["report"]
    assert rep["status"] == "REVIEW"
    assert api.freeze("TOPOLOGY", "topo:nord", 1).status_code == 422, "REVIEW needs a note"
    assert api.freeze("TOPOLOGY", "topo:nord", 1, "address checked: plant name, not a postal address").json()[
        "status"] == "FROZEN"
    _ = t


@S1("S1T-DEF-02")
def test_snapshot_needs_closed_frozen_set(api: Api) -> None:
    lib = fixture_library(api, freeze=False)
    defs = {k: v["id"] for k, v in lib.items()}
    r = api.post("/s1/data/snapshots", {"label": "s", "definitions": defs})
    assert r.status_code == 422 and r.json()["error"]["code"] == "DEFINITION_NOT_FROZEN"
    for k, v in lib.items():
        assert api.freeze(k, v["id"]["id"]).status_code == 200
    s = api.ok("/s1/data/snapshots", {"label": "fixture set", "definitions": defs}, 202)
    assert s["state"] == "COMPLETED"
    snap = s["result"]["snapshot"]
    assert snap["definitions"]["closure"] == "CLOSED" and snap["definitions"]["origin"] == "SYNTHETIC"
    assert snap["fixture_basis"] and snap["baseline_pin"] == "main@42f352f"
    again = api.ok("/s1/data/snapshots", {"label": "fixture set", "definitions": defs}, 202)
    assert again["result"]["snapshot"]["snapshot_hash"] == snap["snapshot_hash"]
    got = api.get(f"/s1/data/snapshots/{snap['snapshot_hash']}").json()
    assert got["use_view"] == {"snapshot_hash": snap["snapshot_hash"], "origin": "SYNTHETIC",
                               "definition_status_ok": True}
    no_target = {k: v for k, v in defs.items() if k != "TARGET"}
    assert api.post("/s1/data/snapshots", {"label": "s", "definitions": no_target}).status_code == 422


@S1("S1T-DEF-03")
def test_dependencies_ref_and_val(api: Api) -> None:
    gov = api.fixture("GOVERNANCE")
    res = api.validate("GOVERNANCE", gov["id"]["id"])
    assert res["report"]["status"] == "INVALID" and "not in the library" in json.dumps(res["report"])
    api.fixture("TOPOLOGY")
    res = api.validate("GOVERNANCE", gov["id"]["id"])
    assert res["report"]["status"] == "VALID"
    assert res["definition"]["bases"][0]["binding"] == "REF"
    cfg = api.fixture("OBSERVATION_CONFIG")
    res = api.validate("OBSERVATION_CONFIG", cfg["id"]["id"], {"TOPOLOGY": {"id": "topo:fx_04_11", "revision": 0}})
    assert res["report"]["status"] == "INVALID" and "GOVERNANCE: base required" in json.dumps(res["report"])
    res = api.validate("OBSERVATION_CONFIG", cfg["id"]["id"], {"TOPOLOGY": {"id": "topo:fx_04_11", "revision": 0},
                                                                "GOVERNANCE": gov["id"]})
    assert res["report"]["status"] == "VALID" and {b["base_kind"] for b in res["definition"]["bases"]} == {
        "TOPOLOGY", "GOVERNANCE"}, "Θ depends on topology and governance (v1.1 09.6)"
    kinds = {k["kind"]: k for k in api.get("/s1/data/definitions/kinds").json()}
    assert kinds["OBSERVATION_CONFIG"]["depends_on"] == [{"kind": "TOPOLOGY", "binding": "VAL"},
                                                         {"kind": "GOVERNANCE", "binding": "VAL"}]
    assert kinds["ANNOTATIONS"]["native_type"] == "consistency_annotation_set"


@S1("S1T-DEF-04")
def test_retired_base_makes_dependents_stale(api: Api) -> None:
    lib = fixture_library(api)
    defs = {k: v["id"] for k, v in lib.items()}
    snap = api.ok("/s1/data/snapshots", {"label": "s", "definitions": defs}, 202)["result"]["snapshot"]
    assert api.post("/s1/data/definitions/TOPOLOGY/topo:fx_04_11/retire", {"revision": 0}).status_code == 200
    g = api.get("/s1/data/definitions/GOVERNANCE/gov:fx").json()["revisions"][0]
    assert g["effective_status"] == "STALE_BASE" and g["revision"]["status"] == "FROZEN"
    r = api.post("/s1/data/snapshots", {"label": "s2", "definitions": defs})
    assert r.status_code == 422 and "STALE" in r.text
    assert api.get(f"/s1/data/snapshots/{snap['snapshot_hash']}").json()["use_view"]["definition_status_ok"] is False
    deps = api.get("/s1/data/definitions/TOPOLOGY/topo:fx_04_11").json()["revisions"][0]["dependents"]
    assert {d["kind"] for d in deps} >= {"GOVERNANCE", "SCENARIO", "OBSERVATION_CONFIG", "TARGET", "WEIGHT_SET"}


@S1("S1T-DEF-05")
def test_native_writers_and_f10_capabilities(api: Api) -> None:
    fixture_library(api, freeze=False)
    idx = [json.loads(x) for x in (api.root / "config" / "index.jsonl").read_text().splitlines() if x]
    writer = {r["artifact_type"]: r["provenance"]["source_field"] for r in idx if r.get("kind") == "artifact"}
    assert writer["topology_definition"] == "F01" and writer["governance_definition"] == "F02"
    assert writer["scenario_definition"] == "F03" and writer["consistency_annotation_set"] == "F03"
    assert writer["observation_config"] == "F04" and writer["target_definition"] == "F04"
    assert writer["weight_set"] == "F06" and writer["definition_revision"] == "F10"
    from app.contracts.f01 import TopologyDefinition
    from app.experiments import catalog
    topo = catalog.get("topology_definition", "topo:fx_04_11")
    assert isinstance(topo, TopologyDefinition)
    with pytest.raises(AccessViolation):
        FieldWriter(ArtifactStore(api.root), FieldId.F10, None, "t").put("topology_definition", topo, "k", None)


@S1("S1T-DEF-06")
def test_fixture_and_revision_derivation(api: Api) -> None:
    from app.experiments import catalog
    t = api.fixture("TOPOLOGY")
    assert t["derivation"] == "FROM_FIXTURE" and t["origin"] == "SYNTHETIC" and t["status"] == "DRAFT"
    native = api.get("/s1/data/definitions/TOPOLOGY/topo:fx_04_11").json()["revisions"][0]["native"]
    assert native == catalog.get("topology_definition", "topo:fx_04_11").model_dump(mode="json")
    assert api.fixture("TOPOLOGY")["id"] == t["id"], "identical content ⇒ same revision"
    d = api.ok("/s1/data/definitions", {"kind": "TOPOLOGY", "derive_from_revision": t["id"]})
    assert d["id"] == t["id"], "deriving without change is the same content"
    a = api.fixture("ANNOTATIONS")
    assert a["id"]["id"].startswith("ann:")
    assert api.post("/s1/data/definitions", {"kind": "TOPOLOGY", "payload": native}).status_code == 422, \
        "authored definitions need an explicit origin"


# ---- Θ preview --------------------------------------------------------------------------------------------
@S1("S1T-TH-01")
def test_theta_preview_matches_s0_observation_and_writes_nothing(api: Api, tmp_path: Path) -> None:
    lib = fixture_library(api, freeze=False)
    defs = {k: lib[k]["id"] for k in ("TOPOLOGY", "GOVERNANCE", "SCENARIO", "OBSERVATION_CONFIG", "TARGET",
                                       "WEIGHT_SET")}
    before = (api.root / "config" / "index.jsonl").read_text()
    pv = api.ok("/s1/data/theta-preview", {"definitions": defs})
    assert (api.root / "config" / "index.jsonl").read_text().count('"kind": "artifact"') == \
        before.count('"kind": "artifact"')
    assert pv["kind"] == "PREVIEW" and pv["target_validity"] == "VALID"
    orch = Orchestrator(ArtifactStore(tmp_path / "s0"))
    e = orch.create(CreateRequest(scenario_id="scn:fx_base", observation_config_id="ocfg:fx_partial",
                                  target_definition_id="tgt:fx"))
    orch.run(e)
    bundles = {x["tick"] for x in orch.store.entries(e, "observation_bundle")}
    assert {t["tick"] for t in pv["ticks"] if t["bundle"] == "AVAILABLE"} == bundles
    for t in pv["ticks"]:
        got = orch.store.latest(e, "observation_bundle", f"t{t['tick']}")
        assert got is not None
        b = orch.store.load_payload(got["artifact_id"], "observation_bundle")
        assert t["observations_used"] == b.budget_usage.observations  # type: ignore[attr-defined]
        assert t["m06_projection_d"] is not None


@S1("S1T-TH-02")
def test_theta_preview_target_validity_and_limits(api: Api, monkeypatch: pytest.MonkeyPatch) -> None:
    lib = fixture_library(api, freeze=False)
    tgt = api.get("/s1/data/definitions/TARGET/tgt:fx").json()["revisions"][0]["native"]
    tgt["target_id"] = "tgt:hidden"
    tgt["goals"] = [{"goal_id": "goal:x", "subject_ref": "node:n10", "property": "GAP_CLOSED"}]
    bad = api.ok("/s1/data/definitions", {"kind": "TARGET", "origin": "SYNTHETIC", "payload": tgt})
    defs = {k: lib[k]["id"] for k in ("TOPOLOGY", "GOVERNANCE", "SCENARIO", "OBSERVATION_CONFIG")}
    pv = api.ok("/s1/data/theta-preview", {"definitions": {**defs, "TARGET": bad["id"]}})
    assert pv["target_validity"] == "INVALID" and pv["target_problems"]
    assert api.ok("/s1/data/theta-preview", {"definitions": defs})["target_validity"] == "NOT_APPLICABLE"
    api.c.app.state.settings = api.c.app.state.settings.__class__(  # type: ignore[attr-defined]
        **{**api.c.app.state.settings.__dict__, "preview_max_nodes": 3})  # type: ignore[attr-defined]
    r = api.post("/s1/data/theta-preview", {"definitions": defs})
    assert r.status_code == 413 and r.json()["error"]["code"] == "PREVIEW_LIMIT_EXCEEDED"
