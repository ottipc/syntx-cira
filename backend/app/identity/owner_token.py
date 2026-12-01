"""Owner token (v1.1 05.3): 32 random bytes, stored only as SHA-256 under CIRA_DATA/_identity/owner_token.json.
Created and rotated only through tools/cira_admin.py inside the container; never in URLs, logs or projections."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

FILE = Path("_identity") / "owner_token.json"


def token_path(data: Path) -> Path:
    return data / FILE


def configured(data: Path) -> bool:
    return token_path(data).exists()


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_or_rotate(data: Path) -> str:
    """Generate a new token, store its hash (0600), return the token once."""
    token = secrets.token_urlsafe(32)
    p = token_path(data)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"sha256": _digest(token), "version": 1}), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(p)
    return token


def verify(data: Path, token: str | None) -> bool:
    """Constant-time comparison of the presented token's hash with the stored hash."""
    if not token:
        return False
    p = token_path(data)
    if not p.exists():
        return False
    stored = json.loads(p.read_text(encoding="utf-8"))["sha256"]
    return hmac.compare_digest(_digest(token), stored)
