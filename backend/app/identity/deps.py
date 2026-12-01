"""Principal resolution (v1.1 05.3). `current_principal` is the exchangeable port (OIDC later, OD-04)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from . import owner_token


@dataclass(frozen=True)
class Principal:
    kind: Literal["OWNER", "PUBLIC"]


def bearer(authorization: str | None) -> str | None:
    if not authorization:
        return None
    scheme, _, value = authorization.partition(" ")
    return value.strip() if scheme.lower() == "bearer" and value.strip() else None


def current_principal(data: Path, authorization: str | None) -> Principal:
    return Principal("OWNER" if owner_token.verify(data, bearer(authorization)) else "PUBLIC")


WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def access_decision(data: Path, method: str, path: str, authorization: str | None) -> str | None:
    """None ⇔ allowed. Rule (ADR-S1-02): every /s1 route needs the owner; S₀ writes need the owner as soon as an
    owner token is configured. Without a configured token the S₀ API behaves exactly as before (local demo)."""
    if method.upper() == "OPTIONS":
        return None
    if path == "/s1" or path.startswith("/s1/"):
        if not owner_token.configured(data):
            return "owner token not configured (tools/cira_admin.py init)"
        return None if current_principal(data, authorization).kind == "OWNER" else "owner token required"
    if method.upper() in WRITE_METHODS and owner_token.configured(data) \
            and current_principal(data, authorization).kind != "OWNER":
        return "owner token required"
    return None
