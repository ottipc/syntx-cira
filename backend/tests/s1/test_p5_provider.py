"""S₁.1 P5 — real provider path (v1.1 18.2 P5; tests S1T-LIVE-01…03).

CI never leaves the machine: the `openai_compatible` plugin is exercised over the real HTTP transport against an
OpenAI-shaped stub on 127.0.0.1 (egress allowlist "127.0.0.1"). The run against api.openai.com is S1T-LIVE-02 and
runs only when explicitly enabled (`CIRA_LIVE_OPENAI=1` and `OPENAI_API_KEY`), never in `make verify`.
"""

from __future__ import annotations

import http.server
import json
import os
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.contracts.ai import ModelConfig
from app.contracts.f05_live import MessagePart, ModelRequest
from app.execution.egress import allowed
from app.execution.vault import Vault
from app.identity import owner_token
from app.plugins.providers.fake import echo_document
from app.plugins.providers.openai_compatible import OpenAICompatible

from .test_p2_data_config import Api
from .test_p3_live_execution import calls, entries, live_run, payload, snapshot, state, sweeps
from .test_p4_experiments import approve_series, series

S1 = pytest.mark.s1t
SECRET = "sk-p5-stub-never-stored-0a1b2c"
PROFILE = {"purpose": "P5", "forward_instructions": "Mandate: reconstruct the observed system from the engine input.",
           "inverse_instructions": "Mandate: assess the target from the engine input."}


class Stub(http.server.BaseHTTPRequestHandler):
    """OpenAI-shaped chat-completions server. Answers with a contract-valid echo document of the engine input."""

    seen: list[dict[str, Any]] = []
    rate_limit_first: set[str] = set()
    report_suffix = ""
    no_credit = False
    mutate: Any = None  # (eip, document) -> document: reproduces deviations observed in live runs

    def log_message(self, *a: Any) -> None:
        pass

    def _json(self, status: int, body: Any, headers: dict[str, str] | None = None) -> None:
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/v1/models":
            self._json(200, {"data": [{"id": "gpt-4o-mini-2024-07-18"}, {"id": "gpt-4o-mini"}]})
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Stub.seen.append({"path": self.path, "auth": self.headers.get("Authorization"), "body": body})
        if self.path != "/v1/chat/completions":
            self._json(404, {"error": {"message": "wrong path"}})
            return
        eip = json.loads(next(m["content"] for m in body["messages"] if m["role"] == "user"))
        key = json.dumps([eip["direction"], eip["up_to_tick"]])
        if Stub.no_credit:  # body as observed live from api.openai.com (P5 first run, 2026-12-02)
            self._json(429, {"error": {"message": "You have no credits remaining.", "type": "insufficient_quota",
                                       "param": None, "code": "credit_balance_exhausted"}})
            return
        if key in Stub.rate_limit_first:
            Stub.rate_limit_first.discard(key)
            self._json(429, {"error": {"code": "rate_limit_exceeded"}}, {"Retry-After": "0"})
            return
        doc = echo_document(eip)
        text = json.dumps(Stub.mutate(eip, doc) if Stub.mutate else doc)
        self._json(200, {"id": "chatcmpl-stub", "object": "chat.completion", "model": body["model"] + Stub.report_suffix,
                         "choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                                      "finish_reason": "stop"}],
                         "usage": {"prompt_tokens": 1000, "completion_tokens": len(text) // 4}})


@pytest.fixture
def stub() -> Iterator[str]:
    Stub.seen, Stub.rate_limit_first, Stub.report_suffix, Stub.no_credit, Stub.mutate = [], set(), "", False, None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/v1"
    srv.shutdown()


def make_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, allow: str = "127.0.0.1", name: str = "data") -> Api:
    key = tmp_path / "vault.key"
    if not key.exists():
        key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    monkeypatch.setenv("CIRA_EGRESS_ALLOWLIST", allow)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    data = tmp_path / name
    token = owner_token.create_or_rotate(data)
    return Api(TestClient(create_app(data, background=False)), token, data)


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Api:
    return make_api(tmp_path, monkeypatch)


def preset(api: Api, pid: str = "openai") -> dict[str, Any]:
    fams = {p["family_id"]: p for p in api.get("/s1/ai/plugins").json()}
    return next(x for x in fams["openai_compatible"]["presets"] if x["preset_id"] == pid)  # type: ignore[no-any-return]


def openai_binding(api: Api, endpoint: str, model_id: str = "gpt-4o-mini-2024-07-18", pinning: str = "PINNED",
                   attests: bool = False, window: int = 128000, tokenizer: str = "byte_level_bpe_bound",
                   provider: dict[str, Any] | None = None, profile: dict[str, Any] | None = None) -> dict[str, Any]:
    pr = preset(api)
    if provider is None:
        body = {**pr["provider"], "endpoint": endpoint, "endpoint_class": "SELF_HOSTED",
                "settings": {**pr["provider"]["settings"], "attests_dated_snapshots": attests}}
        provider = api.ok("/s1/ai/providers", body)
    m = api.ok("/s1/ai/models", {**pr["model"], "provider": provider["id"], "model_id": model_id, "pinning": pinning,
                                 "context_window_tokens": window, "settings": {"tokenizer": tokenizer}})
    ps = api.ok("/s1/ai/parameter-sets", {"label": "P", "family_id": "openai_compatible", "values": pr["parameters"]})
    prof = profile or api.ok("/s1/ai/profiles", PROFILE)
    creds = [c for c in api.get("/s1/ai/credentials").json() if c["versions"][-1]["provider"] == provider["id"]["id"]]
    cred = creds[0]["id"] if creds else api.ok("/s1/ai/credentials", {"provider": provider["id"]["id"], "alias": "main",
                                                                       "secret": SECRET})["id"]
    b = api.ok("/s1/ai/bindings", {"provider": provider["id"], "model": m["id"], "parameters": ps["id"],
                                   "profile": prof["id"], "credential": cred})
    return {"binding": b, "provider": provider, "model": m, "profile": prof, "cred": cred}


def live_config(api: Api, snap: str, bh: str, ticks: Any = (3,), stability: Any = "DISABLED") -> str:
    return api.ok("/s1/experiments/configs", {"label": "openai", "snapshot": snap, "adapter": "LIVE",  # type: ignore[no-any-return]
                                              "binding": bh, "sweep_ticks": list(ticks),
                                              "stability_tick": stability})["config"]["config_hash"]


def run_config(api: Api, cfg: str, **limits: Any) -> dict[str, Any]:
    lim = {"max_calls": 20, "max_output_tokens_total": 10**6, "timeout_s": 30, **limits}
    a = api.ok("/s1/experiments/approvals", {"subject": cfg, "limits": lim, "rationale": "P5"})
    return api.ok("/s1/experiments/start", {"config": cfg, "approval": a["approval"]["id"]}, 202)  # type: ignore[no-any-return]


def recon_contents(api: Api, exp: str) -> dict[str, str]:
    return {e["logical_key"]: e["content_hash"] for e in entries(api, exp, "reconstruction_result")}


# ---- presets, token bound, egress -----------------------------------------------------------------------------
def test_openai_preset_is_configuration_not_code(api: Api) -> None:
    p = preset(api)
    assert p["provider"]["endpoint"] == "https://api.openai.com/v1" and p["egress_host"] == "api.openai.com"
    assert p["provider"]["endpoint_class"] == "PUBLIC_API" and p["provider"]["auth_scheme"] == "BEARER"
    assert p["provider"]["customer_data_allowed"] is False, "customer data needs T-7"
    assert p["provider"]["settings"] == {"chat_path": "/chat/completions", "models_path": "/models"}
    prov = api.ok("/s1/ai/providers", p["provider"])  # the preset is a valid form as it stands
    assert prov["family_id"] == "openai_compatible" and prov["plugin_version"] == OpenAICompatible.version
    other = api.ok("/s1/ai/providers", {**p["provider"], "label": "Another OpenAI-compatible API",
                                        "endpoint": "https://llm.example.org/api"})
    assert other["id"]["id"] != prov["id"]["id"], "further providers of the family are plain configuration"
    fake = next(x for x in api.get("/s1/ai/plugins").json() if x["family_id"] == "fake")
    assert [x["preset_id"] for x in fake["presets"]] == ["fake_echo"]
    assert allowed("https://api.openai.com/v1", ("api.openai.com",))
    assert not allowed("https://api.openai.com.evil.example/v1", ("api.openai.com",))
    assert not allowed("https://api.openai.com/v1", ())


def test_byte_level_bound_is_strict_and_declared() -> None:
    plugin = OpenAICompatible()
    msgs = (MessagePart(role="system", kind="INSTRUCTION", content="Mandat ⇒ Σ"),
            MessagePart(role="user", kind="DATA_JSON", content='{"a":"äöü"}'))
    req = ModelRequest(family_id="openai_compatible", model_id="m", messages=msgs, parameters={})

    def model(tok: str) -> ModelConfig:
        return ModelConfig.model_validate({"id": {"id": "mdl:x", "revision": 0}, "label": "m",
                                           "provider": {"id": "prov:x", "revision": 0}, "model_id": "m",
                                           "pinning": "PINNED", "context_window_tokens": 1000,
                                           "max_output_tokens": 100, "context_bound": "LOCAL_TOKENIZER",
                                           "settings": {"tokenizer": tok}})
    n = plugin.count_tokens_locally(req, model("byte_level_bpe_bound"))
    assert n == sum(len(m.content.encode()) for m in msgs) + 2 * 4 + 3
    assert n >= sum(len(m.content) for m in msgs), "never below the character count"
    assert plugin.count_tokens_locally(req, model("none")) is None
    wire = plugin.to_wire(req.model_copy(update={"parameters": {"response_format": "json_object", "seed": 7}}),
                          *_prov_model())
    assert json.loads(wire.body)["response_format"] == {"type": "json_object"}
    assert wire.url == "https://api.openai.com/v1/chat/completions"
    assert all(k.lower() != "authorization" for k, _ in wire.headers), "plugins never see the secret"


def _prov_model() -> tuple[Any, Any]:
    from app.contracts.ai import ProviderConfig
    p = OpenAICompatible().presets()[0]
    prov = ProviderConfig.model_validate({**p["provider"], "id": {"id": "prov:o", "revision": 0},
                                          "plugin_version": OpenAICompatible.version})
    mdl = ModelConfig.model_validate({**p["model"], "id": {"id": "mdl:o", "revision": 0},
                                      "provider": {"id": "prov:o", "revision": 0}})
    return prov, mdl


# ---- LIVE-02 (CI counterpart over HTTP) -------------------------------------------------------------------------
@S1("S1T-LIVE-02")
def test_openai_compatible_over_http_end_to_end(api: Api, stub: str) -> None:
    b = openai_binding(api, stub, attests=True)
    bh = b["binding"]["binding_hash"]
    lv = {x["level"]: x for x in api.get(f"/s1/ai/bindings/{bh}/readiness").json()["levels"]}
    assert all(lv[k]["state"] == "READY" for k in ("R0", "R1", "R2", "R4")), lv
    probe = api.ok(f"/s1/ai/providers/{b['provider']['id']['id']}/probe", {"credential": b["cred"]})
    assert probe["state"] == "READY" and "gpt-4o-mini-2024-07-18" in probe["models"]
    Stub.rate_limit_first = {json.dumps(["FORWARD", 3])}
    snap = snapshot(api)
    r = run_config(api, live_config(api, snap, bh))
    exp = r["experiment_id"]
    assert sweeps(api, exp) == {"COMPLETED"}
    posts = [x for x in Stub.seen if x["path"] == "/v1/chat/completions"]
    assert len(posts) == 3, "2 directions + 1 retry after 429 with Retry-After (nothing processed)"
    for x in posts:
        assert x["auth"] == f"Bearer {SECRET}"
        assert set(x["body"]) == {"model", "messages", "temperature", "seed", "max_tokens", "response_format"}
        assert x["body"]["response_format"] == {"type": "json_object"} and x["body"]["model"] == "gpt-4o-mini-2024-07-18"
        text = json.dumps(x["body"])
        for f in (exp, bh, "sha256:", "runappr:", "cred:", "art:", SECRET):
            assert f not in text, f
    cs = calls(api, exp)
    fwd = [c for c in cs if c["call_key"]["direction"] == "FORWARD"]
    assert [c["state"] for c in fwd] == ["TERMINAL_ERROR", "RESPONSE_CAPTURED"]
    assert fwd[0]["events"][-1]["outcome"] == "RATE_LIMITED" and fwd[0]["events"][-1]["reservation"] == "RELEASED"
    ok = fwd[1]["events"][-1]
    assert ok["usage_input_tokens"] == 1000 and isinstance(ok["usage_output_tokens"], int)
    assert ok["reserved_input_tokens"] >= 1000, "the byte bound reserves at least what the provider counted"
    assert {payload(api, e, "live_sweep_record").model_evidence.evidence_kind
            for e in entries(api, exp, "live_sweep_record")} == {"PINNED_ATTESTED"}
    for p in api.root.rglob("*"):
        if p.is_file() and "_vault" not in p.parts:
            assert SECRET.encode() not in p.read_bytes(), p
    # without the owner's attestation setting a dated id stays a claim; an alias stays a claim
    Stub.seen = []
    alias = openai_binding(api, stub, model_id="gpt-4o-mini", pinning="ALIAS", provider=b["provider"],
                           profile=b["profile"])
    Stub.report_suffix = "-2024-07-18"
    r2 = run_config(api, live_config(api, snap, alias["binding"]["binding_hash"]))
    ev = [payload(api, e, "live_sweep_record").model_evidence for e in entries(api, r2["experiment_id"],
                                                                                "live_sweep_record")]
    assert {(x.evidence_kind, x.requested_model_id, x.reported_model_id) for x in ev} == \
        {("CLAIM_REPORTED", "gpt-4o-mini", "gpt-4o-mini-2024-07-18")}


def test_context_and_egress_guards_with_a_real_endpoint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                        stub: str) -> None:
    api = make_api(tmp_path, monkeypatch, allow="api.openai.com")
    snap = snapshot(api)
    b = openai_binding(api, stub)  # 127.0.0.1 is not in this allowlist
    r = run_config(api, live_config(api, snap, b["binding"]["binding_hash"]))
    cs = calls(api, r["experiment_id"])
    assert {c["events"][-1]["reason"] for c in cs} == {"NOT_APPROVED"} and not Stub.seen
    lv = {x["level"]: x for x in api.get(f"/s1/ai/bindings/{b['binding']['binding_hash']}/readiness").json()["levels"]}
    assert lv["R4"]["state"] == "NOT_READY" and "ALLOWLIST" in lv["R4"]["reasons"][0]
    api2 = make_api(tmp_path, monkeypatch, name="data2")
    snap2 = snapshot(api2)
    small = openai_binding(api2, stub, window=5000)
    r2 = run_config(api2, live_config(api2, snap2, small["binding"]["binding_hash"]))
    assert {c["events"][-1]["reason"] for c in calls(api2, r2["experiment_id"])} == {"CONTEXT_EXCEEDS_ENGINE"}
    none = openai_binding(api2, stub, tokenizer="none")
    lv = {x["level"]: x for x in api2.get(f"/s1/ai/bindings/{none['binding']['binding_hash']}/readiness").json()[
        "levels"]}
    assert lv["R4"]["state"] == "UNKNOWN" and "no local token count" in lv["R4"]["reasons"][0]
    assert not Stub.seen, "nothing was sent"


@S1("S1T-LIVE-02")
@pytest.mark.skipif(os.environ.get("CIRA_LIVE_OPENAI") != "1" or not os.environ.get("OPENAI_API_KEY"),
                    reason="manual run against api.openai.com (CIRA_LIVE_OPENAI=1 and OPENAI_API_KEY); never in CI")
def test_openai_live_manual(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    api = make_api(tmp_path, monkeypatch, allow="api.openai.com")
    pr = preset(api)
    prov = api.ok("/s1/ai/providers", pr["provider"])
    m = api.ok("/s1/ai/models", {**pr["model"], "provider": prov["id"]})
    ps = api.ok("/s1/ai/parameter-sets", {"label": "P", "family_id": "openai_compatible", "values": pr["parameters"]})
    prof = api.ok("/s1/ai/profiles", PROFILE)
    cred = api.ok("/s1/ai/credentials", {"provider": prov["id"]["id"], "alias": "live",
                                         "secret": os.environ["OPENAI_API_KEY"]})
    b = api.ok("/s1/ai/bindings", {"provider": prov["id"], "model": m["id"], "parameters": ps["id"],
                                   "profile": prof["id"], "credential": cred["id"]})
    assert api.ok(f"/s1/ai/providers/{prov['id']['id']}/probe", {"credential": cred["id"]})["state"] == "READY"
    snap = snapshot(api)
    r = run_config(api, live_config(api, snap, b["binding_hash"]), max_calls=2, max_output_tokens_total=10000,
                   timeout_s=120)
    cs = calls(api, r["experiment_id"])
    assert len(cs) == 2 and {c["state"] for c in cs} == {"RESPONSE_CAPTURED"}, cs


# ---- LIVE-01 record and replay --------------------------------------------------------------------------------
@S1("S1T-LIVE-01")
def test_record_and_replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stub: str) -> None:
    rec = tmp_path / "recordings"
    monkeypatch.setenv("CIRA_FAKE_RECORDINGS", str(rec))
    api = make_api(tmp_path, monkeypatch)
    snap = snapshot(api)
    b = openai_binding(api, stub)
    r = run_config(api, live_config(api, snap, b["binding"]["binding_hash"], ticks=(1, 3)))
    exp = r["experiment_id"]
    assert sweeps(api, exp) == {"COMPLETED"}
    n = state(api).live.export_recordings(exp, rec, "openai-run")
    assert n == 4 and len(list((rec / "openai-run").glob("*.json"))) == 4
    exported = json.loads(next((rec / "openai-run").glob("*.json")).read_text())
    assert exported["source"]["family"] == "openai_compatible" and SECRET not in json.dumps(exported)
    # a fresh process (new app, new fake instance): replay offline under `fake` with the same model id
    api2 = make_api(tmp_path, monkeypatch, allow="", name="replay")
    snap2 = snapshot(api2)
    p = api2.ok("/s1/ai/providers", {"label": "replay", "family_id": "fake", "endpoint": "http://fake.local",
                                     "endpoint_class": "SELF_HOSTED", "auth_scheme": "NONE",
                                     "settings": {"recording_set": "openai-run"}})
    m = api2.ok("/s1/ai/models", {"label": "replay", "provider": p["id"], "model_id": "gpt-4o-mini-2024-07-18",
                                  "pinning": "PINNED", "context_window_tokens": 128000, "max_output_tokens": 4000,
                                  "context_bound": "LOCAL_TOKENIZER", "settings": {"behaviour": "replay"}})
    ps = api2.ok("/s1/ai/parameter-sets", {"label": "P", "family_id": "fake", "values": {"seed": 1}})
    prof = api2.ok("/s1/ai/profiles", PROFILE)
    rb = api2.ok("/s1/ai/bindings", {"provider": p["id"], "model": m["id"], "parameters": ps["id"],
                                     "profile": prof["id"]})
    r2 = run_config(api2, live_config(api2, snap2, rb["binding_hash"], ticks=(1, 3)))
    assert sweeps(api2, r2["experiment_id"]) == {"COMPLETED"}
    assert recon_contents(api2, r2["experiment_id"]) == recon_contents(api, exp), \
        "the replay reproduces the recorded run's reconstructions exactly"
    reqs = {payload(api, e, "provider_request").model_request.messages for e in entries(api, exp, "provider_request")}
    reqs2 = {payload(api2, e, "provider_request").model_request.messages
             for e in entries(api2, r2["experiment_id"], "provider_request")}
    assert reqs == reqs2, "same engine inputs and instructions"
    # unknown request (other tick) ⇒ no recording ⇒ provider error, never an invented answer
    r3 = run_config(api2, live_config(api2, snap2, rb["binding_hash"], ticks=(2,)))
    assert {c["events"][-1]["reason"] for c in calls(api2, r3["experiment_id"])} == {"PROVIDER_ERROR"}
    assert not entries(api2, r3["experiment_id"], "reconstruction_result")


# ---- LIVE-03 series end to end ---------------------------------------------------------------------------------
@S1("S1T-LIVE-03")
def test_series_end_to_end_over_http(api: Api, stub: str) -> None:
    snap = snapshot(api)
    b1 = openai_binding(api, stub, attests=True)
    b2 = openai_binding(api, stub, model_id="gpt-4o-2024-08-06", provider=b1["provider"], profile=b1["profile"])
    cfg = live_config(api, snap, b1["binding"]["binding_hash"], ticks=(2, 3), stability=3)
    s = series(api, cfg, [{"axis": "MODEL", "values": [b1["binding"]["binding_hash"], b2["binding"]["binding_hash"]]},
                          {"axis": "REPLICATE", "values": [0, 1]}])
    vid = s["series"]["id"]
    pf = api.ok(f"/s1/experiments/series/{vid['id']}/preflight", {})
    assert pf["valid"] and pf["estimate"]["kind"] == "BOUNDED" and pf["estimate"]["planned_calls"] == 4 * 3 * 2
    st = api.ok("/s1/experiments/start", {"series": vid, "approval": approve_series(api, vid, max_calls=24)}, 202)
    assert st["status"] == "COMPLETED"
    posts = [x for x in Stub.seen if x["path"] == "/v1/chat/completions"]
    assert len(posts) == 24 and {x["body"]["model"] for x in posts} == {"gpt-4o-mini-2024-07-18", "gpt-4o-2024-08-06"}
    rep = api.get(f"/s1/experiments/series/{vid['id']}/comparison").json()
    assert rep["cell_counts"] == {"COMPLETED": 4}
    by_axis: dict[str, set[str]] = {}
    for g in rep["groups"]:
        by_axis.setdefault(g["axis"], set()).update(x["identity"] for x in g["evidence"])
    assert by_axis == {"MODEL": {"SUFFICIENT"}, "REPLICATE": {"SUFFICIENT"}}, by_axis
    assert any(x["numeric_comparison"] == "EVALUABLE" for g in rep["groups"] for x in g["evidence"])
    for c in st["cells"]:
        el = payload(api, entries(api, c["experiment_id"], "measurement_eligibility")[-1], "measurement_eligibility")
        assert {s.value for k, s, _ in el.entries if k.metric_id == "M10"} == {"ELIGIBLE"}


def test_live_tool_against_a_test_endpoint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stub: str,
                                           capsys: pytest.CaptureFixture[str]) -> None:
    """tools/cira_live.py — the local first-run tool — end to end against the OpenAI-shaped stub."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("cira_live", Path(__file__).resolve().parents[3] / "tools" /
                                                  "cira_live.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    monkeypatch.setenv("CIRA_DATA", str(tmp_path / "live"))
    monkeypatch.setenv("OPENAI_API_KEY", SECRET)
    monkeypatch.delenv("CIRA_OWNER_TOKEN", raising=False)
    assert mod.main(["cira_live.py", "openai", "--endpoint", stub, "--export-recordings", str(tmp_path / "rec")]) == 0
    out = capsys.readouterr().out
    assert "probe: READY" in out and "R4=READY" in out and SECRET not in out
    assert out.count("RESPONSE_CAPTURED") == 2 and "(CLAIM_REPORTED)" in out, "dated id, owner attestation off"
    assert "recordings: 2 written" in out
    assert len([x for x in Stub.seen if x["path"] == "/v1/chat/completions"]) == 2
    # repeat run in the same local directory: owner token rotated, stored key replaced on request
    Stub.seen.clear()
    monkeypatch.setenv("OPENAI_API_KEY", SECRET + "-new")
    assert mod.main(["cira_live.py", "openai", "--endpoint", stub, "--new-key"]) == 0
    out = capsys.readouterr().out
    assert "owner token of this local CIRA_DATA rotated" in out
    assert "rotated in the vault, key from OPENAI_API_KEY" in out and SECRET not in out
    assert {x["auth"] for x in Stub.seen if x["path"] == "/v1/chat/completions"} == {f"Bearer {SECRET}-new"}
    # out of credit: reported as quota with OpenAI's message, sent once per slot (no retry)
    Stub.seen.clear()
    Stub.no_credit = True
    assert mod.main(["cira_live.py", "openai", "--endpoint", stub]) == 0
    out = capsys.readouterr().out
    assert "credential: " in out and "(existing, from the vault; --new-key replaces it)" in out
    assert out.count("PROVIDER_QUOTA_EXHAUSTED") >= 2 and "credit_balance_exhausted" in out
    assert len([x for x in Stub.seen if x["path"] == "/v1/chat/completions"]) == 2
    monkeypatch.setenv("CIRA_DATA", "/data")
    assert mod.main(["cira_live.py", "openai"]) == 2, "never against the production data path"


def test_429_classification_and_backoff(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Out of credit is not a rate limit (no retry); a 429 without Retry-After backs off exponentially."""
    from app.plugins.base import WireResponse
    from app.plugins.providers._chat import parse_chat

    def r429(err: dict[str, Any]) -> Any:
        body = json.dumps({"error": err}).encode()
        return parse_chat(WireResponse(429, (("content-type", "application/json"),), body))
    for err in ({"type": "insufficient_quota", "code": "credit_balance_exhausted"},
                {"type": "insufficient_quota", "code": None}, {"code": "insufficient_quota"}):
        e = r429(err)
        assert e.kind == "QUOTA_EXHAUSTED" and not e.retryable_unprocessed, err
    e = r429({"type": "requests", "code": "rate_limit_exceeded"})
    assert e.kind == "RATE_LIMITED" and e.retryable_unprocessed and e.message == "HTTP 429 rate_limit_exceeded"

    api = make_api(tmp_path, monkeypatch)
    waits: list[float] = []
    state(api).execution.sleep = waits.append
    snap = snapshot(api)
    live_run(api, "rate_limited_once", ticks=(0,), snap=snap)
    assert waits and waits[0] == 1.0, f"first retry after a 429 without Retry-After waits 1 s: {waits}"


def test_output_contract_names_every_closed_value_set() -> None:
    """P5.1: the first live run (FORWARD, gpt-4o-mini) put a value outside ReferenceStatus — a set the contract text
    did not spell out. Every enum of the direction document and every object shape is now in the instruction text,
    generated from the schema; the transducer still repairs nothing."""
    from app.contracts.f05_live import DirectionResultDocument
    from app.syntx_adapter.compiler import OUTPUT_CONTRACT
    defs = DirectionResultDocument.model_json_schema()["$defs"]
    for name, d in defs.items():
        if "enum" in d:
            allowed = [v for v in d["enum"] if not (name == "TerminationReason" and v in ("TRUNCATED", "CANCELLED"))]
            assert f"  {name} = {'|'.join(allowed)}" in OUTPUT_CONTRACT, name
        elif d.get("type") == "object":
            assert f"  {name} {{" in OUTPUT_CONTRACT, name
            for field in d["properties"]:
                assert field in OUTPUT_CONTRACT, (name, field)


@S1("S1T-LIVE-02")
def test_form_rules_in_contract_and_live_deviations_stay_rejected(api: Api, stub: str) -> None:
    """P5.3 regression of the second live run (2026-12-02 09:11). The two form rules travel in the instruction text;
    the deviations seen live are still rejected exactly as before — validation contracts unchanged, nothing repaired:
    FORWARD with "target_assessment": [] ⇒ OUTPUT_INVALID (T08); INVERSE with goal ids as attribute_ref ⇒
    EVIDENCE_INVALID (attribute not in the observable topology)."""
    def as_seen_live(eip: dict[str, Any], doc: dict[str, Any]) -> dict[str, Any]:
        if eip["direction"] == "FORWARD":
            return {**doc, "target_assessment": []}
        goals = [g["goal_id"] for g in eip["target"]["goals"]]
        return {**doc, "output": {**doc["output"], "values": [{"attribute_ref": g, "status": "UNDETERMINED"}
                                                              for g in goals]}}
    Stub.mutate = as_seen_live
    b = openai_binding(api, stub)
    exp = run_config(api, live_config(api, snapshot(api), b["binding"]["binding_hash"]))["experiment_id"]
    posts = [x for x in Stub.seen if x["path"] == "/v1/chat/completions"]
    assert len(posts) == 2, "one send per direction, no retry on an invalid document"
    for x in posts:
        system = next(m["content"] for m in x["body"]["messages"] if m["role"] == "system")
        assert "A FORWARD document omits the keys target_assessment and proposals entirely: neither null nor []." \
            in system
        assert "output.values[].attribute_ref is only an attribute identifier of the engine input" in system
        assert "goals are assessed only in target_assessment" in system
    slots = {s["slot"]["stage"]: s for s in api.get(f"/s1/experiments/{exp}/status").json()["slots"]}
    fw, inv = slots["FORWARD"], slots["INVERSE"]
    assert fw["status"] == "FAILED" and fw["error"]["code"] == "OUTPUT_INVALID"
    assert "a FORWARD document carries neither target_assessment nor proposals (T08)" in fw["error"]["message"]
    assert inv["status"] == "FAILED" and inv["error"]["code"] == "EVIDENCE_INVALID"
    assert inv["error"]["message"].endswith("attribute not in the observable topology")

    # the unchanged transducer alone: [] for FORWARD is rejected, the key left out is accepted (no repair either way)
    from app.contracts.f05 import SweepDirection
    from app.syntx_adapter.transducer import OutputTransducer, TransduceError
    eip_fw = next(e for e in (json.loads(next(m["content"] for m in x["body"]["messages"] if m["role"] == "user"))
                              for x in posts) if e["direction"] == "FORWARD")
    deviant = json.dumps(as_seen_live(eip_fw, echo_document(eip_fw)))
    rejected = OutputTransducer().to_document(deviant, SweepDirection.FORWARD)
    assert isinstance(rejected, TransduceError) and "T08" in rejected.detail
    accepted = OutputTransducer().to_document(json.dumps(echo_document(eip_fw)), SweepDirection.FORWARD)
    assert not isinstance(accepted, TransduceError) and accepted.target_assessment is None


# ---- P5.4: output contract ↔ every structural, reference and evidence check -------------------------------------
def _eips(api: Api, stub: str) -> dict[str, dict[str, Any]]:
    b = openai_binding(api, stub)
    run_config(api, live_config(api, snapshot(api), b["binding"]["binding_hash"]))
    out = {}
    for x in Stub.seen:
        if x["path"] == "/v1/chat/completions":
            eip = json.loads(next(m["content"] for m in x["body"]["messages"] if m["role"] == "user"))
            out[eip["direction"]] = eip
    return out


def _check(eip: dict[str, Any], doc: Any, direction: str | None = None) -> tuple[str, str]:
    """Run the unchanged transducer and evidence validator; ('OK', '') or (kind, detail)."""
    from app.contracts.f05 import SweepDirection
    from app.contracts.f05_live import CallCorrelation
    from app.syntx_adapter.evidence import EvidenceValidator
    from app.syntx_adapter.transducer import OutputTransducer, TransduceError
    d = SweepDirection(direction or eip["direction"])
    text = doc if isinstance(doc, str) else json.dumps(doc, ensure_ascii=False)
    r = OutputTransducer().to_document(text, d)
    if isinstance(r, TransduceError):
        return r.kind, r.detail
    corr = CallCorrelation(experiment_id="exp:audit", direction=d, tick=eip["up_to_tick"], attempt=0)
    status, violations = EvidenceValidator().validate(r, eip, corr)
    if violations:
        return status, "; ".join(f"{a}: {b}" for a, b in violations)
    if r.merged is not None:
        return "MERGED", "accepted by the transducer; the LIVE adapter rejects it without merge capability"
    return "OK", ""


@S1("S1T-LIVE-02")
def test_output_contract_matches_every_check(api: Api, stub: str) -> None:
    """P5.4 audit: every form rule of the transmitted output contract corresponds to a check of the unchanged
    transducer / schema / evidence validator / LIVE adapter, and a document breaking it is rejected. The contract-
    following reference document (fake echo) passes everything. Content deviations are not form rules."""
    import copy

    from app.syntx_adapter.compiler import OUTPUT_CONTRACT
    eips = _eips(api, stub)
    fw, inv = eips["FORWARD"], eips["INVERSE"]
    assert _check(fw, echo_document(fw)) == ("OK", "") and _check(inv, echo_document(inv)) == ("OK", "")
    for n in range(1, 11):
        assert f"({n}) " in OUTPUT_CONTRACT, f"form rule {n} missing"

    goal = inv["target"]["goals"][0]["goal_id"]
    obs = {o["observation_id"]: o for c in inv["contexts"] for o in c["observations"]}

    def det(doc: dict[str, Any]) -> dict[str, Any]:
        return next(v for v in doc["output"]["values"] if v["status"] == "DETERMINED")

    def mut(eip: dict[str, Any], f: Any) -> dict[str, Any]:
        doc = copy.deepcopy(echo_document(eip))
        f(doc)
        return doc

    def other_value_obs(doc: dict[str, Any]) -> None:
        for v in doc["output"]["values"]:
            if v["status"] != "DETERMINED":
                continue
            other = [o for o in obs.values() if o["attribute_ref"] == v["attribute_ref"] and
                     (o["status"] != "KNOWN" or o["value"] != v["value"])]
            if other:
                v["derived_from"] = v["derived_from"] + [other[0]["observation_id"]]
                return
        raise AssertionError("synthetic data has an attribute observed with another value or status")

    def two_objects(doc: dict[str, Any]) -> str:
        return json.dumps(doc) + "\n" + json.dumps({"note": "x"})

    cases: list[tuple[str, dict[str, Any], Any, str]] = [
        ("1", fw, lambda d: d.update(target_assessment=[]), "SCHEMA"),
        ("2", inv, lambda d: det(d).update(attribute_ref=goal), "attribute not in the observable topology"),
        ("2", fw, lambda d: d["output"]["values"].append(dict(det(d))), "attribute reconstructed twice"),
        ("3", fw, lambda d: det(d).pop("derived_from"), "SOURCE_OBSERVATION without an observation"),
        ("3", inv, other_value_obs, "SOURCE_OBSERVATION value differs"),
        ("4", inv, lambda d: det(d).update(derived_from=det(d)["derived_from"] + [goal]),
         "neither an observation nor an own step"),
        ("4", inv, lambda d: d["trace"][0].update(input_refs=[goal]), "is not in the engine input"),
        ("4", fw, lambda d: d["output"].update(relations=[{"relation_key": "rel:x", "source": goal,
                                                           "target": det(d)["attribute_ref"],
                                                           "coupling_status": "POSSIBLE",
                                                           "epistemic_class": "HYPOTHESIS"}]), "is not public"),
        ("4", inv, lambda d: d["target_assessment"].append({"goal_id": "goal:unknown", "status": "UNDETERMINED"}),
         "goal not in the target"),
        ("4", fw, lambda d: d["output"].update(gaps=[{"gap_id": "gap:x", "kind": "k", "subject_refs": [],
                                                      "source_refs": [det(d)["attribute_ref"]],
                                                      "epistemic_class": "HYPOTHESIS", "status": "OPEN"}]),
         "neither an observation nor an own step"),
        ("4", inv, lambda d: d.update(proposals=[{"proposal_id": "prop:x", "subject_refs": [goal],
                                                 "description_from_engine": "x"}]), "is not in the engine input"),
        ("5", fw, lambda d: det(d).pop("value"), "SCHEMA"),
        ("5", fw, lambda d: next(v for v in d["output"]["values"] if v["status"] != "DETERMINED").update(value="X"),
         "SCHEMA"),
        ("5", fw, lambda d: det(d).update(epistemic_class="OPEN_REFERENCE"), "SCHEMA"),
        ("5", fw, lambda d: det(d).update(value=det(d)["value"].lower()), "SCHEMA"),
        ("6", fw, lambda d: d["trace"][0].update(step_id="Step 1"), "SCHEMA"),
        ("6", fw, lambda d: d["trace"].append(dict(d["trace"][0])), "duplicate step_id"),
        ("6", fw, lambda d: d["trace"][0].update(step_seq="1"), "SCHEMA"),
        ("7", fw, lambda d: det(d).update(derived_from=None), "SCHEMA"),
        ("7", fw, lambda d: det(d).update(reference_status=None), "SCHEMA"),
        ("7", inv, lambda d: d.pop("target_assessment"), "SCHEMA"),
        ("7", fw, lambda d: d.pop("trace"), "SCHEMA"),
        ("7", fw, lambda d: d["output"].update(gaps=[{"gap_id": "gap:x", "kind": "k", "subject_refs": [],
                                                      "source_refs": [], "epistemic_class": "HYPOTHESIS",
                                                      "status": "OPEN"}]), "SCHEMA"),
        ("8", fw, lambda d: d.update(merged={"values": []}), "MERGED"),
        ("9", fw, lambda d: d["trace"][0].update(operator_ref={"namespace": "R", "code": "R19",
                                                               "registry_version": "v1.8.1"}), "SCHEMA"),
        ("9", fw, lambda d: d["trace"][0].update(operator_ref={"namespace": "CANONICAL_V181", "symbol": "x",
                                                               "registry_version": "v1.8.1"}), "SCHEMA"),
        ("9", fw, lambda d: d["trace"][0].update(sigma_ref={"sigma_id": "Σ31", "registry_version": "v1.8.1"}),
         "SCHEMA"),
        ("value sets", fw, lambda d: d["termination"].update(reason="TRUNCATED"), "is set by the execution"),
    ]
    for rule, eip, f, expect in cases:
        kind, detail = _check(eip, mut(eip, f))
        assert kind != "OK" and (expect in (kind, detail) or expect in detail), (rule, expect, kind, detail)
    # (10) the response as a whole
    assert _check(fw, two_objects(echo_document(fw)))[0] == "MULTIPLE_JSON"
    assert _check(fw, '{"a": 1, "a": 2}')[0] == "SCHEMA"
    assert _check(fw, json.dumps(echo_document(fw)).replace('"steps_executed": 1', '"steps_executed": NaN'))[0] \
        == "SCHEMA"
    assert _check(fw, "Result: {not json")[0] == "NO_JSON"
    assert _check(fw, echo_document(fw), direction="INVERSE")[0] in ("SCHEMA", "DIRECTION")
    # a content deviation is not a form error: a contract-conform UNDETERMINED instead of the observed value passes
    content = mut(fw, lambda d: det(d).update(status="UNDETERMINED", value=None, epistemic_class=None,
                                              derived_from=[]))
    assert _check(fw, content) == ("OK", "")


@S1("S1T-LIVE-02")
def test_third_live_run_missing_derived_from_stays_rejected(api: Api, stub: str) -> None:
    """P5.4 regression of the third live run (2026-12-02 09:41): SOURCE_OBSERVATION values without derived_from are
    rejected as before (EVIDENCE_INVALID, one send per direction); rule (3) travels in the instruction text."""
    def as_seen_live(eip: dict[str, Any], doc: dict[str, Any]) -> dict[str, Any]:
        for v in doc["output"]["values"]:
            v.pop("derived_from", None)
        return doc
    Stub.mutate = as_seen_live
    b = openai_binding(api, stub)
    exp = run_config(api, live_config(api, snapshot(api), b["binding"]["binding_hash"]))["experiment_id"]
    posts = [x for x in Stub.seen if x["path"] == "/v1/chat/completions"]
    assert len(posts) == 2
    for x in posts:
        system = next(m["content"] for m in x["body"]["messages"] if m["role"] == "system")
        assert "(3) A DETERMINED value with epistemic_class SOURCE_OBSERVATION lists in derived_from the " \
               "observation_id" in system.replace("\n", " ")
    slots = {s["slot"]["stage"]: s for s in api.get(f"/s1/experiments/{exp}/status").json()["slots"]}
    for stage in ("FORWARD", "INVERSE"):
        assert slots[stage]["status"] == "FAILED" and slots[stage]["error"]["code"] == "EVIDENCE_INVALID"
        assert "SOURCE_OBSERVATION without an observation of this attribute" in slots[stage]["error"]["message"]
