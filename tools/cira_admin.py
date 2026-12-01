#!/usr/bin/env python3
"""CIRA owner administration (S₁.1 v1.1 05.3). Run inside the container / on the host that owns CIRA_DATA.

  python tools/cira_admin.py init     create the owner token (prints it once)
  python tools/cira_admin.py rotate   replace the owner token (prints the new one once)
  python tools/cira_admin.py status   show whether an owner token is configured
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.identity import owner_token  # noqa: E402


def main(argv: list[str]) -> int:
    data = Path(os.environ.get("CIRA_DATA", "experiments"))
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd == "status":
        print("owner token configured" if owner_token.configured(data) else "owner token NOT configured")
        return 0
    if cmd == "init" and owner_token.configured(data):
        print("owner token already configured; use rotate", file=sys.stderr)
        return 1
    if cmd in ("init", "rotate"):
        print(owner_token.create_or_rotate(data))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
