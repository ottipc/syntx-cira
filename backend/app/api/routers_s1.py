"""S₁ routes (v1.1 14). P0: operational readiness (#59). The /s1 groups follow in P1–P4."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from ..identity import owner_token

router_s1 = APIRouter()


@router_s1.get("/readiness")
def readiness(req: Request) -> JSONResponse:
    """#59 — store writable, owner configured, job workers alive. Not a permit for anything (v1.1 14.1)."""
    st = req.app.state
    data = st.settings.data
    checks = {
        "store": (data / "objects").is_dir(),
        "owner_token_configured": owner_token.configured(data),
        "job_workers": st.jobs.workers_alive() if st.control.background else 0,
        "jobs_interrupted_on_start": len(st.jobs_interrupted),
    }
    ready = bool(checks["store"])
    return JSONResponse({"status": "ready" if ready else "not_ready", "checks": checks},
                        status_code=200 if ready else 503)
