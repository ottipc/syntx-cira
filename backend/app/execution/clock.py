"""T_exec wall clock for F08 (v1.1 05.1, SR-06). The only place in S₁ that reads the system clock."""

from __future__ import annotations

from datetime import datetime, timezone


def now_iso() -> str:
    """UTC ISO-8601 with microseconds and 'Z' (contract ExecTime)."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
