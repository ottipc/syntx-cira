"""S₁.1 P1 — Dynamic AI Configuration (v1.1 06, 14.2 #1–17, 14.3; tests AI, SEC, UI, IDEM)."""

from __future__ import annotations

import http.server
import json
import threading
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.contracts.s1_common import REF_KINDS, UI_KEY, WIDGETS
from app.execution import egress
from app.execution.vault import Vault
from app.identity import owner_token
from app.plugins import PluginRegistry, default_registry
from app.plugins.providers.fake import Fake

S1 = pytest.mark.s1t
SECRET = "sk-test-" + "A1b2C3d4" * 4
PROFILE = {"purpose": "Test profile", "forward_instructions": "Mandat: … Gesetze: … Falsifier: …",
           "inverse_instructions": "Mandat: … Gesetze: … Falsifier: …"}


class Api:
    def __init__(self, client: TestClient, token: str, root: Path) -> None:
        self.c, self.root = client, root
        self.h = {"Authorization": f"Bearer {token}"}

    def post(self, path: str, body: Any = None, key: str | None = None) -> Any:
        hdr = {**self.h, "Idempotency-Key": key or uuid.uuid4().hex}
        return self.c.post(path, json=body, headers=hdr)

    def get(self, path: str) -> Any:
        return self.c.get(path, headers=self.h)


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Api]:
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    monkeypatch.setenv("CIRA_EGRESS_ALLOWLIST", "127.0.0.1")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    data = tmp_path / "data"
    token = owner_token.create_or_rotate(data)
    yield Api(TestClient(create_app(data, background=False)), token, data)


def provider(api: Api, **kw: Any) -> dict[str, Any]:
    body = {"label": "Local test server", "family_id": "openai_compatible", "endpoint": "http://127.0.0.1:9",
            "endpoint_class": "SELF_HOSTED", "auth_scheme": "BEARER", "settings": {}, **kw}
    r = api.post("/s1/ai/providers", body)
    assert r.status_code == 201, r.text
    return r.json()  # type: ignore[no-any-return]


def full_binding(api: Api, family: str = "openai_compatible", params: dict[str, Any] | None = None,
                 context_bound: str = "DECLARED_BY_PROVIDER", endpoint: str = "http://127.0.0.1:9"
                 ) -> dict[str, Any]:
    p = provider(api, family_id=family, endpoint=endpoint,
                 auth_scheme="NONE" if family == "fake" else "BEARER")
    m = api.post("/s1/ai/models", {"label": "M", "provider": p["id"], "model_id": "model-x@2026-01",
                                   "pinning": "PINNED", "context_window_tokens": 128000, "max_output_tokens": 4096,
                                   "context_bound": context_bound, "settings": {}}).json()
    ps = api.post("/s1/ai/parameter-sets", {"label": "P", "family_id": family,
                                            "values": params if params is not None else {"seed": 7}}).json()
    pr = api.post("/s1/ai/profiles", PROFILE).json()
    cred = None
    if family != "fake":
        cred = api.post("/s1/ai/credentials", {"provider": p["id"]["id"], "alias": "main", "secret": SECRET}).json()
    body = {"provider": p["id"], "model": m["id"], "parameters": ps["id"], "profile": pr["id"],
            "credential": cred["id"] if cred else None}
    r = api.post("/s1/ai/bindings", body)
    assert r.status_code == 201, r.text
    return {"binding": r.json(), "provider": p, "model": m, "params": ps, "profile": pr, "cred": cred, "body": body}


# ---- AI ---------------------------------------------------------------------------------------------------
@S1("S1T-AI-01")
def test_plugin_registry_and_unknown_family(api: Api) -> None:
    fams = {p["family_id"]: p for p in api.get("/s1/ai/plugins").json()}
    assert set(fams) == {"openai_compatible", "fake"}
    assert fams["fake"]["schemas"]["parameters"] == "provider/fake/parameters"
    r = api.post("/s1/ai/providers", {"label": "x", "family_id": "nope", "endpoint": "https://a.example",
                                      "endpoint_class": "PUBLIC_API", "auth_scheme": "NONE"})
    assert r.status_code == 400 and r.json()["error"]["code"] == "PLUGIN_UNKNOWN"
    reg = PluginRegistry()
    reg.register_provider(Fake())
    with pytest.raises(ValueError):
        reg.register_provider(Fake())


@S1("S1T-AI-02")
def test_revisions_are_immutable_and_identical_content_creates_none(api: Api) -> None:
    p0 = provider(api, id="prov:local")
    assert p0["id"] == {"id": "prov:local", "revision": 0} and p0["plugin_version"] == "1.1.0"
    p1 = provider(api, id="prov:local", label="Local test server v2")
    assert p1["id"]["revision"] == 1
    again = provider(api, id="prov:local", label="Local test server v2")
    assert again["id"]["revision"] == 1, "identical content ⇒ no new revision"
    entry = next(x for x in api.get("/s1/ai/providers").json() if x["id"] == "prov:local")
    assert entry["revisions"] == [0, 1] and entry["latest"]["label"] == "Local test server v2"
    r = api.post("/s1/ai/providers", {"label": "x", "family_id": "openai_compatible", "endpoint": "http://a.example",
                                      "endpoint_class": "PUBLIC_API", "auth_scheme": "NONE"})
    assert r.status_code == 422, "public APIs need https"


@S1("S1T-AI-03")
def test_schema_validation_per_family(api: Api) -> None:
    bad = [{"temperature": 3}, {"temperature": "0.5"}, {"unknown": 1}, {"stop": ["a", "b", "c", "d", "e"]}]
    for values in bad:
        r = api.post("/s1/ai/parameter-sets", {"label": "p", "family_id": "openai_compatible", "values": values})
        assert r.status_code == 422, values
        assert r.json()["error"]["details"], "problems are reported per field"
    ok = api.post("/s1/ai/parameter-sets", {"label": "p", "family_id": "openai_compatible",
                                            "values": {"temperature": 0, "max_tokens": 512}})
    assert ok.status_code == 201 and ok.json()["values"] == {"temperature": 0, "max_tokens": 512}, \
        "unset parameters stay absent — no hidden defaults"
    r = api.post("/s1/ai/providers", {"label": "f", "family_id": "fake", "endpoint": "http://127.0.0.1:1",
                                      "endpoint_class": "SELF_HOSTED", "auth_scheme": "NONE",
                                      "settings": {"recording_set": "NOT VALID"}})
    assert r.status_code == 422


@S1("S1T-AI-04")
def test_binding_hash_is_deterministic_and_bound_to_revisions(api: Api) -> None:
    a = full_binding(api)
    h = a["binding"]["binding_hash"]
    again = api.post("/s1/ai/bindings", a["body"])
    assert again.json()["binding_hash"] == h
    ps2 = api.post("/s1/ai/parameter-sets", {"id": a["params"]["id"]["id"], "label": "P",
                                             "family_id": "openai_compatible", "values": {"seed": 8}}).json()
    b2 = api.post("/s1/ai/bindings", {**a["body"], "parameters": ps2["id"]}).json()
    assert b2["binding_hash"] != h
    old = api.get(f"/s1/ai/bindings/{h}").json()
    assert old["binding"]["parameters"]["content_hash"] != b2["parameters"]["content_hash"]
    assert old["compiler_view"] == {"binding_hash": h, "family_id": "openai_compatible", "model_id": "model-x@2026-01",
                                    "parameters": {"seed": 7}, "profile": old["binding"]["profile"]}
    assert "endpoint" not in json.dumps(old["compiler_view"]) and SECRET not in json.dumps(old)
    too_many = api.post("/s1/ai/parameter-sets", {"label": "P", "family_id": "openai_compatible",
                                                  "values": {"max_tokens": 5000}}).json()
    r = api.post("/s1/ai/bindings", {**a["body"], "parameters": too_many["id"]})
    assert r.status_code == 422 and "max_tokens" in json.dumps(r.json())
    r = api.post("/s1/ai/bindings", {**a["body"], "credential": None})
    assert r.status_code == 424 and r.json()["error"]["code"] == "CREDENTIAL_INVALID"


@S1("S1T-AI-05")
def test_credential_rotation_keeps_hash_and_invalidates_old_version(api: Api) -> None:
    a = full_binding(api)
    cid, h = a["cred"]["id"], a["binding"]["binding_hash"]
    r = api.post(f"/s1/ai/credentials/{cid}/rotate", {"secret": SECRET + "-2"})
    assert r.status_code == 200 and r.json()["secret_version"] == 2 and r.json()["status"] == "ACTIVE"
    versions = next(x for x in api.get("/s1/ai/credentials").json() if x["id"] == cid)["versions"]
    assert [(v["secret_version"], v["status"]) for v in versions] == [(1, "REVOKED"), (2, "ACTIVE")]
    r2 = {x["level"]: x for x in api.get(f"/s1/ai/bindings/{h}/readiness").json()["levels"]}
    assert r2["R2"]["state"] == "NOT_READY", "a binding sealed with v1 is not ready after rotation"
    resealed = api.post("/s1/ai/bindings", a["body"]).json()
    assert resealed["binding_hash"] == h and resealed["credential_version"] == 2
    v = Vault(api.root / "_vault", Path(next(iter([p for p in api.root.parent.glob("vault.key")]))))
    assert v.state(cid, 1) == "REVOKED" and v.get(cid, 2) == SECRET + "-2"
    r = api.post(f"/s1/ai/credentials/{cid}/revoke")
    assert r.status_code == 200 and r.json()["status"] == "REVOKED"
    assert api.post(f"/s1/ai/credentials/{cid}/rotate", {"secret": "x"}).status_code == 404


@S1("S1T-AI-06")
def test_vault_pending_commit_and_unavailable_key(tmp_path: Path) -> None:
    key = tmp_path / "k"
    key.write_text(Vault.new_key_b64())
    v = Vault(tmp_path / "vault", key)
    n = v.put_pending("cred:a", "s1")
    assert v.state("cred:a", n) == "PENDING"
    with pytest.raises(KeyError):
        v.get("cred:a", n)
    assert v.cleanup_pending() and v.state("cred:a", n) is None, "crash before commit leaves nothing behind"
    plain = "plain!text#secret"  # '!' and '#' never occur in base64, so a hit would be a real plaintext leak
    n = v.put_pending("cred:a", plain)
    v.commit("cred:a", n)
    assert v.get("cred:a", n) == plain and plain not in (tmp_path / "vault").joinpath(
        f"credentials/cred_a/v{n}.json").read_text()
    gone = Vault(tmp_path / "vault", tmp_path / "missing.key")
    assert not gone.available()


@S1("S1T-AI-06")
def test_vault_unavailable_via_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(tmp_path / "missing.key"))
    token = owner_token.create_or_rotate(tmp_path / "d")
    api = Api(TestClient(create_app(tmp_path / "d", background=False)), token, tmp_path / "d")
    p = provider(api)
    r = api.post("/s1/ai/credentials", {"provider": p["id"]["id"], "alias": "a", "secret": SECRET})
    assert r.status_code == 424 and SECRET not in r.text
    assert api.get("/readiness").json()["checks"]["vault_available"] is False


@S1("S1T-AI-07")
def test_readiness_cascade_and_never_a_permit(api: Api) -> None:
    ok = full_binding(api, family="fake")
    rep = api.get(f"/s1/ai/bindings/{ok['binding']['binding_hash']}/readiness").json()
    lv = {x["level"]: x["state"] for x in rep["levels"]}
    assert lv == {"R0": "READY", "R1": "READY", "R2": "READY", "R3": "NOT_EVALUATED", "R4": "READY"}
    assert rep["send_permitted"] is False and rep["kind"] == "PREVIEW"
    nb = full_binding(api, context_bound="NONE")
    lv = {x["level"]: x["state"] for x in
          api.get(f"/s1/ai/bindings/{nb['binding']['binding_hash']}/readiness").json()["levels"]}
    assert lv["R4"] == "UNKNOWN", "no context bound ⇒ CONTEXT_UNVERIFIED"
    out = full_binding(api, endpoint="https://api.example.com", )
    lv = {x["level"]: x for x in
          api.get(f"/s1/ai/bindings/{out['binding']['binding_hash']}/readiness").json()["levels"]}
    assert lv["R4"]["state"] == "NOT_READY" and "ALLOWLIST" in lv["R4"]["reasons"][0]
    api.post(f"/s1/ai/credentials/{out['cred']['id']}/revoke")
    lv = {x["level"]: x["state"] for x in
          api.get(f"/s1/ai/bindings/{out['binding']['binding_hash']}/readiness").json()["levels"]}
    assert lv["R2"] == "NOT_READY" and lv["R4"] == "UNKNOWN", "Rᵢ ≠ READY ⇒ later levels UNKNOWN"


class _Models(http.server.BaseHTTPRequestHandler):
    seen: list[dict[str, str]] = []

    def do_GET(self) -> None:  # noqa: N802
        _Models.seen.append({"path": self.path, "auth": self.headers.get("Authorization", "")})
        if self.headers.get("Authorization") != f"Bearer {SECRET}":
            self.send_response(401)
            self.end_headers()
            return
        body = json.dumps({"data": [{"id": "model-b"}, {"id": "model-a"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a: Any) -> None:
        pass


@S1("S1T-AI-08")
def test_probe_metadata_only(api: Api) -> None:
    srv = http.server.HTTPServer(("127.0.0.1", 0), _Models)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        _Models.seen.clear()
        p = provider(api, endpoint=f"http://127.0.0.1:{srv.server_port}")
        pid = p["id"]["id"]
        r = api.post(f"/s1/ai/providers/{pid}/probe", {})
        assert r.json()["state"] == "NOT_READY" and not _Models.seen, "no credential ⇒ no request"
        cred = api.post("/s1/ai/credentials", {"provider": pid, "alias": "a", "secret": SECRET}).json()
        r = api.post(f"/s1/ai/providers/{pid}/probe", {"credential": cred["id"]})
        assert r.json() == {"state": "READY", "reasons": [], "models": ["model-a", "model-b"]}
        assert _Models.seen[-1]["path"] == "/v1/models", "metadata endpoint only"
        api.post(f"/s1/ai/credentials/{cred['id']}/rotate", {"secret": "wrong"})
        r = api.post(f"/s1/ai/providers/{pid}/probe", {"credential": cred["id"]})
        assert r.json()["state"] == "NOT_READY" and r.json()["reasons"] == ["credential rejected (HTTP 401)"]
        fake = provider(api, family_id="fake", auth_scheme="NONE")
        assert api.post(f"/s1/ai/providers/{fake['id']['id']}/probe", {}).json()["state"] == "READY"
    finally:
        srv.shutdown()


# ---- SEC --------------------------------------------------------------------------------------------------
@S1("S1T-SEC-01")
def test_secret_never_persisted_or_echoed_outside_the_vault(api: Api) -> None:
    a = full_binding(api)
    assert SECRET not in json.dumps(a)
    for p in api.root.rglob("*"):
        if p.is_file() and "_vault" not in p.parts:
            assert SECRET.encode() not in p.read_bytes(), p
    for p in (api.root / "_vault").rglob("*.json"):
        assert SECRET.encode() not in p.read_bytes(), "ciphertext only"
    for path in ("/s1/ai/credentials", "/s1/ai/providers", f"/s1/ai/bindings/{a['binding']['binding_hash']}"):
        assert SECRET not in api.get(path).text


@S1("S1T-SEC-02")
def test_error_texts_never_contain_secrets(api: Api) -> None:
    r = api.post("/s1/ai/credentials", {"provider": 42, "alias": "a", "secret": SECRET})
    assert r.status_code == 422 and SECRET not in r.text
    r = api.post("/s1/ai/credentials", {"provider": "prov:missing", "alias": "a", "secret": SECRET})
    assert r.status_code == 404 and SECRET not in r.text
    r = api.post("/s1/ai/credentials/cred:none/rotate", {"secret": SECRET})
    assert r.status_code == 404 and SECRET not in r.text


@S1("S1T-SEC-03")
def test_egress_allowlist_rules() -> None:
    assert egress.allowed("https://api.example.com/v1", ("api.example.com",))
    assert egress.allowed("http://127.0.0.1:8001", ("127.0.0.1:8001",))
    assert not egress.allowed("http://127.0.0.1:8001", ("127.0.0.1:9000",))
    assert not egress.allowed("https://evil.api.example.com", ("api.example.com",)), "no suffix wildcard"
    assert not egress.allowed("https://api.example.com", ()), "empty list allows nothing"


# ---- UI ---------------------------------------------------------------------------------------------------
@S1("S1T-UI-01")
def test_schema_index_complete_and_every_field_annotated(api: Api) -> None:
    idx = api.get("/s1/schemas").json()
    for fam in ("openai_compatible", "fake"):
        for k in ("config", "model", "parameters"):
            assert f"provider/{fam}/{k}" in idx
    for k in ("provider_config", "model_config", "parameter_set", "engine_profile", "credential", "binding"):
        assert f"contract/{k}" in idx
    for ref in idx:
        s = api.get(f"/s1/schemas/{ref}").json()
        props = s["json_schema"].get("properties", {})
        missing = [p for p, d in props.items() if UI_KEY not in d and ref != "contract/versioned_id"]
        assert not missing, f"{ref}: fields without {UI_KEY}: {missing}"
        assert s["ui_order"] == list(s["json_schema"]["x-cira-ui-order"])
    assert api.get("/s1/schemas/provider/nope/config").status_code == 400
    assert api.get("/s1/schemas/contract/nope").status_code == 404


@S1("S1T-UI-02")
def test_ui_annotations_are_valid(api: Api) -> None:
    for ref in api.get("/s1/schemas").json():
        props = api.get(f"/s1/schemas/{ref}").json()["json_schema"].get("properties", {})
        orders = []
        for name, d in props.items():
            u = d.get(UI_KEY)
            if u is None:
                continue
            assert u["widget"] in WIDGETS, (ref, name)
            assert "ref_kind" not in u or u["ref_kind"] in REF_KINDS, (ref, name)
            orders.append(u["order"])
        assert len(orders) == len(set(orders)), f"{ref}: duplicate order"
    secret = api.get("/s1/schemas/contract/credential").json()["json_schema"]["properties"]["secret"]
    assert secret[UI_KEY]["widget"] == "secret"


@S1("S1T-UI-03")
def test_form_bounds_equal_server_validation(api: Api) -> None:
    props = api.get("/s1/schemas/provider/openai_compatible/parameters").json()["json_schema"]["properties"]
    checked = 0
    for name, d in props.items():
        num = next((x for x in d.get("anyOf", [d]) if x.get("type") in ("number", "integer")), None)
        if num is None or "maximum" not in num:
            continue
        hi, lo = num["maximum"], num.get("minimum", num.get("exclusiveMinimum"))
        ok = api.post("/s1/ai/parameter-sets", {"label": "b", "family_id": "openai_compatible", "values": {name: hi}})
        assert ok.status_code == 201, (name, hi)
        over = hi + 1
        assert api.post("/s1/ai/parameter-sets", {"label": "b", "family_id": "openai_compatible",
                                                  "values": {name: over}}).status_code == 422, (name, over)
        if lo is not None:
            assert api.post("/s1/ai/parameter-sets", {"label": "b", "family_id": "openai_compatible",
                                                      "values": {name: lo - 1}}).status_code == 422, name
        checked += 1
    assert checked >= 5


# ---- IDEM -------------------------------------------------------------------------------------------------
@S1("S1T-IDEM-01")
def test_idempotency_key_required_replayed_and_conflicting(api: Api) -> None:
    body = {"label": "P", "family_id": "fake", "values": {"seed": 1}}
    r = api.c.post("/s1/ai/parameter-sets", json=body, headers=api.h)
    assert r.status_code == 422 and "Idempotency-Key" in r.text
    a = api.post("/s1/ai/parameter-sets", body, key="k-1")
    b = api.post("/s1/ai/parameter-sets", body, key="k-1")
    assert a.status_code == b.status_code == 201 and a.json() == b.json()
    assert len(api.get("/s1/ai/parameter-sets").json()) == 1
    c = api.post("/s1/ai/parameter-sets", {**body, "label": "other"}, key="k-1")
    assert c.status_code == 409 and c.json()["error"]["code"] == "IDEMPOTENCY_CONFLICT"
    assert api.c.get("/s1/ai/plugins").status_code == 401, "/s1 reads need the owner as well"
    _ = default_registry
