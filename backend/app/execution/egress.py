"""Egress allowlist (S₁.1 v1.1 08.3 (5), 19.1). An empty allowlist allows no host."""

from __future__ import annotations

from urllib.parse import urlsplit


def host_of(endpoint: str) -> str:
    u = urlsplit(endpoint)
    return (u.hostname or "").lower() + (f":{u.port}" if u.port else "")


def allowed(endpoint: str, allowlist: tuple[str, ...]) -> bool:
    """Exact host or host:port match; no wildcards."""
    h = host_of(endpoint)
    bare = h.split(":")[0]
    return any(a.lower() in (h, bare) for a in allowlist)
