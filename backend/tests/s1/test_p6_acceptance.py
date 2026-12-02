"""S₁.1 P6 — acceptance scenarios S1T-ACC-01…03 (v1.1 18.3) in-process; the same code runs against staging
(tools/cira_acceptance.py --local / --api)."""

from __future__ import annotations

import importlib.util
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.execution.vault import Vault
from app.identity import owner_token

S1 = pytest.mark.s1t
ROOT = Path(__file__).resolve().parents[3]


def _tool() -> Any:
    spec = importlib.util.spec_from_file_location("cira_acceptance", ROOT / "tools" / "cira_acceptance.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def acc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[Any, Any]]:
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    monkeypatch.setenv("CIRA_EGRESS_ALLOWLIST", "")
    data = tmp_path / "data"
    token = owner_token.create_or_rotate(data)
    mod = _tool()
    yield mod, mod.LocalClient(TestClient(create_app(data, background=False)), token)


@S1("S1T-ACC-01")
def test_acc_01_ai_configuration_to_readiness(acc: tuple[Any, Any]) -> None:
    mod, c = acc
    ev = mod.acc_01(c)
    assert sorted(ev["readiness"]) == ["R0", "R1", "R2", "R3", "R4"]


@S1("S1T-ACC-02")
def test_acc_02_customer_json_to_customer_snapshot(acc: tuple[Any, Any]) -> None:
    mod, c = acc
    ev = mod.acc_02(c)
    assert set(ev["origin"].values()) == {"CUSTOMER"}


@S1("S1T-ACC-03")
def test_acc_03_series_comparison_and_customer_block(acc: tuple[Any, Any]) -> None:
    mod, c = acc
    snap = mod.acc_02(c)["customer_snapshot"]
    ev = mod.acc_03(c, snap)
    assert ev["cells"] == 8 and ev["customer_block"]["reasons"] == ["CUSTOMER_DATA_NOT_ALLOWED"]
    assert set(ev["comparison"]) == {"MODEL", "THETA", "REPLICATE"}


def test_run_all_reports_every_scenario(acc: tuple[Any, Any]) -> None:
    mod, c = acc
    out = mod.run_all(c, log=lambda _: None)
    assert [(r["id"], r["result"]) for r in out] == [("S1T-ACC-01", "PASS"), ("S1T-ACC-02", "PASS"),
                                                     ("S1T-ACC-03", "PASS")], out


def test_job_result_is_readable_after_a_background_202(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """P6 finding on staging: with background workers a validation / intake / snapshot job answers 202 before it has
    finished, and its result was not reachable afterwards (the snapshot hash was lost). GET /s1/exec/jobs/{id}/result
    returns it once the job is terminal."""
    import time
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    data = tmp_path / "data"
    token = owner_token.create_or_rotate(data)
    mod = _tool()
    with TestClient(create_app(data, background=True)) as tc:
        c = mod.LocalClient(tc, token)
        lib = mod.fixture_library(c)  # validations through the job path
        out = c.ok("/s1/data/snapshots", {"label": "bg", "definitions": lib})
        jid = out["job_id"]
        end = time.monotonic() + 60
        while c.get(f"/s1/exec/jobs/{jid}")[-1]["state"] not in mod.TERMINAL:
            assert time.monotonic() < end
            time.sleep(0.1)
        r = c.get(f"/s1/exec/jobs/{jid}/result")
        assert r["state"] == "COMPLETED" and r["result"]["snapshot"]["snapshot_hash"].startswith("sha256:")
        assert c.get(f"/s1/data/snapshots/{r['result']['snapshot']['snapshot_hash']}")["use_view"]["origin"] \
            == "SYNTHETIC"
        st, js = c._get("/s1/exec/jobs/job:doesnotexist/result")
        assert st == 404


def test_container_carries_the_s1_operation_pieces() -> None:
    """P6 consolidation (compose run): the owner tool must exist inside the image (05.3 — the owner token is created
    in the container), the S₁ compose override mounts the vault key at the backend's default secret path and passes
    the egress allowlist and limits; the S₀ compose file stays without S₁ settings."""
    import yaml

    from app.config import Settings
    docker = (ROOT / "backend" / "Dockerfile").read_text(encoding="utf-8")
    assert "COPY tools/cira_admin.py tools/cira_admin.py" in docker
    s1 = yaml.safe_load((ROOT / "docker-compose.s1.yml").read_text(encoding="utf-8"))
    env = s1["services"]["backend"]["environment"]
    assert {"CIRA_EGRESS_ALLOWLIST", "CIRA_MAX_INFLIGHT", "CIRA_JOB_WORKERS"} <= set(env)
    assert env["CIRA_EGRESS_ALLOWLIST"] == "${CIRA_EGRESS_ALLOWLIST:-}", "default: no provider call leaves"
    assert s1["services"]["backend"]["secrets"] == ["cira_vault_key"] and "cira_vault_key" in s1["secrets"]
    mp = pytest.MonkeyPatch()
    mp.delenv("CIRA_VAULT_KEY_FILE", raising=False)
    try:
        assert str(Settings.load("/tmp/cira-settings-probe").vault_key_file) == "/run/secrets/cira_vault_key"
    finally:
        mp.undo()
    s0 = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "CIRA_EGRESS_ALLOWLIST" not in s0 and "secrets" not in s0


def test_preview_limits_follow_the_t5_measurement(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-5 (Anhang B): the Θ preview runs synchronously and its cost grows about nodes × ticks² (S₀ bundle byte
    accounting per tick; measured 2026-12-02: 1000 × 50 ≈ 11 s, 2000 × 50 ≈ 27 s, 200 × 200 ≈ 30 s, 5000 × 20 ≈ 37 s).
    Defaults 1000 nodes × 50 ticks; the environment still raises or lowers them (ADR-S1-09)."""
    from app.config import Settings
    monkeypatch.delenv("CIRA_PREVIEW_MAX_TICKS", raising=False)
    monkeypatch.delenv("CIRA_PREVIEW_MAX_NODES", raising=False)
    st = Settings.load("/tmp/cira-settings-probe")
    assert (st.preview_max_nodes, st.preview_max_ticks) == (1000, 50)
    monkeypatch.setenv("CIRA_PREVIEW_MAX_TICKS", "200")
    monkeypatch.setenv("CIRA_PREVIEW_MAX_NODES", "5000")
    st = Settings.load("/tmp/cira-settings-probe")
    assert (st.preview_max_nodes, st.preview_max_ticks) == (5000, 200)


def test_readiness_covers_store_vault_and_workers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """#59 (14.2: store, vault, workers). Before P6 consolidation the status followed the store alone, so an instance
    without a vault key reported ready. /health stays the liveness probe used by compose."""
    data = tmp_path / "data"
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(tmp_path / "missing.key"))
    with TestClient(create_app(data, background=True)) as c:
        r = c.get("/readiness")
        assert r.status_code == 503 and r.json()["status"] == "not_ready"
        assert r.json()["checks"]["vault_available"] is False and c.get("/health").json()["status"] == "ok"
    key = tmp_path / "vault.key"
    key.write_text(Vault.new_key_b64())
    monkeypatch.setenv("CIRA_VAULT_KEY_FILE", str(key))
    with TestClient(create_app(data, background=True)) as c:
        r = c.get("/readiness")
        assert r.status_code == 200 and r.json()["status"] == "ready" and r.json()["checks"]["job_workers"] > 0
        assert r.json()["checks"]["owner_token_configured"] is False, "reported, not required"


def test_theta_preview_carries_its_limits(acc: tuple[Any, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    """S₁.2 integration point 1 (Gemini ↔ Claude 2026-12-02): the preview names the limits it ran under, so the UI
    shows them without hard-wired numbers (INV-24); a requested smaller tick range is reflected."""
    mod, c = acc
    lib = mod.fixture_library(c)
    pv = c.ok("/s1/data/theta-preview", {"definitions": lib})
    assert pv["kind"] == "PREVIEW" and pv["limits"] == {"max_nodes": 1000, "max_ticks": 50}
    pv = c.ok("/s1/data/theta-preview", {"definitions": lib, "max_ticks": 10})
    assert pv["limits"] == {"max_nodes": 1000, "max_ticks": 10}
