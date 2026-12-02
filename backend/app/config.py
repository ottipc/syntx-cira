"""S₁ runtime configuration from the environment (v1.1 19.1). Read once per app instance."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CORS = ("http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:4173", "http://localhost:4173")


def _int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v else default


def _bool(name: str, default: bool) -> bool:
    v = os.environ.get(name)
    return default if v is None else v.strip().lower() in {"1", "true", "yes", "on"}


PREVIEW_MAX_TICKS = 50
PREVIEW_MAX_NODES = 1000


@dataclass(frozen=True)
class Settings:
    data: Path
    vault_dir: Path
    vault_key_file: Path
    egress_allowlist: tuple[str, ...]
    max_inflight: int
    job_workers: int
    cors_origins: tuple[str, ...]
    public_read: bool
    preview_max_ticks: int
    preview_max_nodes: int
    source_max_bytes: int

    @staticmethod
    def load(data_dir: str | Path | None = None) -> "Settings":
        data = Path(data_dir or os.environ.get("CIRA_DATA", "experiments"))
        cors = os.environ.get("CIRA_CORS_ORIGINS")
        allow = os.environ.get("CIRA_EGRESS_ALLOWLIST", "")
        return Settings(
            data=data,
            vault_dir=Path(os.environ.get("CIRA_VAULT_DIR", str(data / "_vault"))),
            vault_key_file=Path(os.environ.get("CIRA_VAULT_KEY_FILE", "/run/secrets/cira_vault_key")),
            egress_allowlist=tuple(h.strip() for h in allow.split(",") if h.strip()),
            max_inflight=_int("CIRA_MAX_INFLIGHT", 4),
            job_workers=_int("CIRA_JOB_WORKERS", 2),
            cors_origins=tuple(o.strip() for o in cors.split(",") if o.strip()) if cors else DEFAULT_CORS,
            public_read=_bool("CIRA_PUBLIC_READ", True),
            # T-5 (measured 2026-12-02, ADR-S1-09): the preview cost grows ~ nodes × ticks² (S₀ bundle byte
            # accounting per tick); 1000 × 50 keeps the synchronous preview near 10 s. Raise via environment.
            preview_max_ticks=_int("CIRA_PREVIEW_MAX_TICKS", PREVIEW_MAX_TICKS),
            preview_max_nodes=_int("CIRA_PREVIEW_MAX_NODES", PREVIEW_MAX_NODES),
            source_max_bytes=_int("CIRA_SOURCE_MAX_BYTES", 10 * 1024 * 1024),
        )
