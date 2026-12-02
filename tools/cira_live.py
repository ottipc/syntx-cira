#!/usr/bin/env python3
"""First LIVE run against a real provider (S₁.1 v1.1 P5, S1T-LIVE-02) — local development data only.

  python tools/cira_live.py openai [--model gpt-4o-mini-2024-07-18] [--ticks 3] [--max-calls 2]
                                   [--max-output-tokens 8000] [--export-recordings DIR]

What it does, in-process and against CIRA_DATA (default ./experiments-live, never /data):
  1. owner token (created locally if missing), vault key from CIRA_VAULT_KEY_FILE (create it with
     `python tools/cira_admin.py vault-key FILE`), egress allowlist = api.openai.com for this process
  2. OpenAI provider from the plugin preset, model, parameters (temperature 0, seed 7, max_tokens, JSON mode),
     engine profile, credential — the API key is read with getpass (or OPENAI_API_KEY) and goes straight into the
     vault; it is never printed, logged or written anywhere else
  3. binding, readiness R0–R4, metadata probe (lists models; sends no content)
  4. synthetic fixture definitions → frozen snapshot → LIVE configuration (one tick by default = 2 calls)
  5. approval with tight limits → start → summary: call states, model evidence, dispositions, usage, metrics
  6. optionally: captured responses as `fake` recordings for offline replay (S1T-LIVE-01)
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

FIX = {"TOPOLOGY": "topo:fx_04_11", "GOVERNANCE": "gov:fx", "SCENARIO": "scn:fx_base", "ANNOTATIONS": "scn:fx_base",
       "OBSERVATION_CONFIG": "ocfg:fx_partial", "TARGET": "tgt:fx", "WEIGHT_SET": "ws:fx_default"}
PROFILE = {
    "purpose": "first live run (synthetic data)",
    "forward_instructions": (
        "Mandate: reconstruct the current state of the observed system only from the engine input.\n"
        "Laws: use only identifiers of the engine input; a value observed as KNOWN is reproduced as observed; what the "
        "input does not determine stays UNDETERMINED; never invent attributes, nodes, rules or values.\n"
        "Falsifier: any reference that is not in the engine input or your own trace invalidates the answer."),
    "inverse_instructions": (
        "Mandate: assess every goal of the target only from the engine input.\n"
        "Laws: a goal is MET or NOT_MET only when the observations determine it; otherwise UNDETERMINED; use only "
        "identifiers of the engine input.\n"
        "Falsifier: any reference that is not in the engine input or your own trace invalidates the answer."),
}


class Api:
    def __init__(self, client: Any, token: str) -> None:
        self.c, self.h = client, {"Authorization": f"Bearer {token}"}

    def post(self, path: str, body: Any) -> Any:
        r = self.c.post(path, json=body, headers={**self.h, "Idempotency-Key": uuid.uuid4().hex})
        if r.status_code >= 300:
            raise SystemExit(f"{path}: HTTP {r.status_code} {r.text[:800]}")
        return r.json()

    def try_post(self, path: str, body: Any) -> Any:
        return self.c.post(path, json=body, headers={**self.h, "Idempotency-Key": uuid.uuid4().hex})

    def get(self, path: str) -> Any:
        r = self.c.get(path, headers=self.h)
        if r.status_code >= 300:
            raise SystemExit(f"{path}: HTTP {r.status_code} {r.text[:800]}")
        return r.json()


def snapshot(api: Api) -> str:
    ids = {k: api.post("/s1/data/definitions", {"kind": k, "derive_from_fixture": v})["id"] for k, v in FIX.items()}
    plan = {"TOPOLOGY": {}, "GOVERNANCE": {}, "SCENARIO": {}, "ANNOTATIONS": {},
            "OBSERVATION_CONFIG": {"TOPOLOGY": ids["TOPOLOGY"], "GOVERNANCE": ids["GOVERNANCE"]},
            "TARGET": {"TOPOLOGY": ids["TOPOLOGY"], "GOVERNANCE": ids["GOVERNANCE"],
                       "OBSERVATION_CONFIG": ids["OBSERVATION_CONFIG"]},
            "WEIGHT_SET": {"TOPOLOGY": ids["TOPOLOGY"]}}
    for k, bases in plan.items():
        lid = ids[k]["id"]
        rev = api.get(f"/s1/data/definitions/{k}/{lid}")["revisions"][-1]
        if rev["effective_status"] == "FROZEN":
            continue
        api.post(f"/s1/data/definitions/{k}/{lid}/validate", {"bases": bases})
        api.post(f"/s1/data/definitions/{k}/{lid}/freeze", {"revision": ids[k]["revision"]})
    out = api.post("/s1/data/snapshots", {"label": "synthetic fixture (live test)", "definitions": ids})
    return out["result"]["snapshot"]["snapshot_hash"]  # type: ignore[no-any-return]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("provider", choices=["openai"])
    ap.add_argument("--model", default=None, help="model id (default: preset, a dated snapshot)")
    ap.add_argument("--pinning", choices=["PINNED", "ALIAS"], default="PINNED",
                    help="PINNED only for dated snapshot ids")
    ap.add_argument("--endpoint", default=None, help="override the preset endpoint (e.g. a test server)")
    ap.add_argument("--ticks", default="3", help="comma-separated sweep ticks (default 3 ⇒ 2 calls)")
    ap.add_argument("--max-calls", type=int, default=2)
    ap.add_argument("--max-output-tokens", type=int, default=8000)
    ap.add_argument("--export-recordings", default=None, metavar="DIR")
    ap.add_argument("--new-key", action="store_true",
                    help="replace the stored API key (rotation) instead of reusing it")
    a = ap.parse_args(argv[1:])

    data = Path(os.environ.get("CIRA_DATA", "experiments-live")).resolve()
    if str(data) == "/data" or str(data).startswith("/data/"):
        print("refusing to run against /data (production data path); set CIRA_DATA to a local directory",
              file=sys.stderr)
        return 2
    key_file = Path(os.environ.get("CIRA_VAULT_KEY_FILE", ""))
    if not key_file.is_file():
        print("CIRA_VAULT_KEY_FILE is not set or missing; create one with:\n"
              "  python tools/cira_admin.py vault-key ~/.cira/vault.key && export CIRA_VAULT_KEY_FILE=~/.cira/vault.key",
              file=sys.stderr)
        return 2
    from urllib.parse import urlsplit
    endpoint = a.endpoint or "https://api.openai.com/v1"
    u = urlsplit(endpoint)
    os.environ["CIRA_EGRESS_ALLOWLIST"] = u.hostname or ""  # exactly this host, for this process only

    from fastapi.testclient import TestClient

    from app.api.main import create_app
    from app.identity import owner_token
    token = os.environ.get("CIRA_OWNER_TOKEN")
    if token is None:
        # local experiment data only (/data is refused above): a repeat run rotates the owner token of this
        # directory instead of stopping; the previous token of this CIRA_DATA is no longer valid afterwards
        rotated = owner_token.configured(data)
        token = owner_token.create_or_rotate(data)
        if rotated:
            print("owner token of this local CIRA_DATA rotated (set CIRA_OWNER_TOKEN to keep one)")
    app = create_app(data, background=False)
    api = Api(TestClient(app), token)
    print(f"data: {data}")

    fam = next(p for p in api.get("/s1/ai/plugins") if p["family_id"] == "openai_compatible")
    preset = next(p for p in fam["presets"] if p["preset_id"] == "openai")
    pbody = {**preset["provider"], "endpoint": endpoint,
             "endpoint_class": "PUBLIC_API" if u.scheme == "https" else "SELF_HOSTED"}
    provs = [p for p in api.get("/s1/ai/providers") if p["latest"]["endpoint"] == endpoint]
    prov = provs[0]["latest"] if provs else api.post("/s1/ai/providers", pbody)
    model = {**preset["model"], "provider": prov["id"], "pinning": a.pinning}
    if a.model:
        model.update(model_id=a.model, label=a.model)
    mdl = api.post("/s1/ai/models", model)
    params = api.post("/s1/ai/parameter-sets", {"label": "live defaults", "family_id": "openai_compatible",
                                                "values": preset["parameters"]})
    prof = api.post("/s1/ai/profiles", PROFILE)
    creds = [c for c in api.get("/s1/ai/credentials")
             if c["versions"][-1]["provider"] == prov["id"]["id"] and c["versions"][-1]["status"] == "ACTIVE"]
    if creds and not a.new_key:
        cred = creds[0]["id"]
        print(f"credential: {cred} (existing, from the vault; --new-key replaces it)")
    else:
        source = "from OPENAI_API_KEY" if os.environ.get("OPENAI_API_KEY") else "entered"
        secret = os.environ.get("OPENAI_API_KEY") or getpass.getpass("OpenAI API key (input hidden): ")
        if not secret.strip():
            print("no key given", file=sys.stderr)
            return 2
        if creds:  # --new-key: rotate the stored credential; the old version is no longer usable
            cred = creds[0]["id"]
            api.post(f"/s1/ai/credentials/{cred}/rotate", {"secret": secret.strip()})
            action = "rotated in the vault"
        else:
            cred = api.post("/s1/ai/credentials", {"provider": prov["id"]["id"], "alias": "openai-live",
                                                   "secret": secret.strip()})["id"]
            action = "stored in the vault"
        del secret
        print(f"credential: {cred} ({action}, key {source})")
    b = api.post("/s1/ai/bindings", {"provider": prov["id"], "model": mdl["id"], "parameters": params["id"],
                                     "profile": prof["id"], "credential": cred})
    bh = b["binding_hash"]
    levels = api.get(f"/s1/ai/bindings/{bh}/readiness")["levels"]
    print("readiness:", " ".join(f"{x['level']}={x['state']}" for x in levels))
    probe = api.post(f"/s1/ai/providers/{prov['id']['id']}/probe", {"credential": cred})
    print(f"probe: {probe['state']} {probe.get('reasons') or ''} ({len(probe.get('models', []))} models listed)")
    if probe["state"] != "READY":
        return 1
    if mdl["model_id"] not in probe.get("models", []):
        print(f"warning: {mdl['model_id']} is not in the provider's model list")

    snap = snapshot(api)
    ticks = [int(t) for t in a.ticks.split(",") if t.strip()]
    cfg = api.post("/s1/experiments/configs", {"label": f"live {mdl['model_id']}", "snapshot": snap,
                                               "adapter": "LIVE", "binding": bh, "sweep_ticks": ticks,
                                               "stability_tick": "DISABLED"})["config"]["config_hash"]
    est = api.post("/s1/experiments/estimate", {"config": cfg})
    print(f"estimate: {est['kind']} calls={est['planned_calls']} input≤{est['input_tokens_upper']} "
          f"output≤{est['output_tokens_upper']} tokens")
    appr = api.post("/s1/experiments/approvals", {"subject": cfg, "rationale": "first live run, synthetic data",
                                                  "limits": {"max_calls": a.max_calls,
                                                             "max_output_tokens_total": a.max_output_tokens,
                                                             "timeout_s": 120}})["approval"]["id"]
    st = api.post("/s1/experiments/start", {"config": cfg, "approval": appr})
    exp = st["experiment_id"]
    print(f"experiment: {exp} job={st['state']} status={st['status']}")
    for c in api.get(f"/s1/exec/calls?experiment_id={exp}"):
        last = c["events"][-1]
        ev = last.get("model_evidence") or {}
        print(f"  t{c['call_key']['tick']} {c['call_key']['direction']:<7} try{c['call_key']['transport_try']} "
              f"{c['state']:<18} {last.get('reason') or last.get('outcome') or ''} "
              f"model={ev.get('reported_model_id', '-')} ({ev.get('evidence_kind', '-')}) "
              f"tokens in={last.get('usage_input_tokens')} out={last.get('usage_output_tokens')}")
    status = api.get(f"/s1/experiments/{exp}/status")
    for s in status["slots"]:
        if s["slot"]["stage"] in ("FORWARD", "INVERSE"):
            err = s.get("error") or {}
            print(f"  slot {s['slot']['stage']:<7} t{s['slot']['tick']} {s['status']} {err.get('code', '')} "
                  f"{err.get('message', '')}".rstrip())
    usage = api.post(f"/s1/experiments/approvals/{appr}/revoke", {})["usage"]
    print(f"usage: {json.dumps(usage)} (approval revoked after the run)")
    if a.export_recordings:
        n = app.state.live.export_recordings(exp, Path(a.export_recordings), "openai-live")
        print(f"recordings: {n} written to {a.export_recordings}/openai-live (replay with family fake, "
              f"behaviour replay, recording_set openai-live, model id {mdl['model_id']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
