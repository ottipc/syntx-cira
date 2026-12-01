"""Export JSON Schemas of the S₁ contracts (S₁.1 v1.1 05, 14.3) to contracts/schemas_s1/ (generated, E-10).
The S₀ schema set (contracts/schemas) is produced by export_schemas.py and stays separate. --check for drift."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from pydantic import BaseModel  # noqa: E402

from app.contracts import events, s1_common  # noqa: E402
from app.contracts.registry_s1 import S1_ARTIFACT_TYPES, schema_version_of  # noqa: E402

EXTRA: dict[str, type[BaseModel]] = {
    "stage_event_v2": events.StageEventEnvelopeV2, "slot_plan": events.SlotPlan,
    "content_ref": s1_common.ContentRef, "versioned_id": s1_common.VersionedId,
    "signed_rational": s1_common.SignedRational,
}


def dumps(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def generate() -> dict[str, str]:
    files: dict[str, str] = {}
    for t, m in sorted(S1_ARTIFACT_TYPES.items()):
        s = m.model_json_schema(mode="validation")
        s["$id"] = schema_version_of(t)
        files[f"{t}.schema.json"] = dumps(s)
    for name, m in sorted(EXTRA.items()):
        s = m.model_json_schema(mode="validation")
        s["$id"] = f"cira.s1.{name}"
        files[f"{name}.schema.json"] = dumps(s)
    files["index.json"] = dumps({"artifact_types": {t: schema_version_of(t) for t in sorted(S1_ARTIFACT_TYPES)},
                                 "extra": sorted(EXTRA)})
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "contracts" / "schemas_s1"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    files = generate()
    if a.check:
        bad = [n for n, t in files.items() if not (out / n).exists() or (out / n).read_text(encoding="utf-8") != t]
        extra = sorted(p.name for p in out.glob("*.json") if p.name not in files) if out.exists() else []
        if bad or extra:
            print(f"schemas_s1: DRIFT {bad + extra}")
            return 1
        print(f"schemas_s1: {len(files)} in sync")
        return 0
    out.mkdir(parents=True, exist_ok=True)
    for n, t in files.items():
        (out / n).write_text(t, encoding="utf-8")
    print(f"wrote {len(files)} S₁ schemas to {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
