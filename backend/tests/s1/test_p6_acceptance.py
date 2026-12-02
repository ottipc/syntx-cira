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
