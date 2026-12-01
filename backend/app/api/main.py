"""FastAPI application (Kap. 10). `uvicorn --factory app.api.main:create_app`; store root from CIRA_DATA
(default ./experiments)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ..config import Settings
from ..contracts.common import ErrorCodeC, FieldId
from ..contracts.f07 import ErrorBody, ErrorDetail, ErrorResponse
from ..core.errors import CiraError, ErrorCode
from ..execution import AIConfigService, ApprovalService, CallProtocol, ExecutionService, JobQueue
from ..data import DataService, DefinitionService
from ..execution.clock import now_iso
from ..execution.pseudonyms import Pseudonymizer
from ..execution.vault import Vault
from ..plugins import default_registry
from ..experiments.control import Control
from ..experiments.live import LiveRuntime
from ..study import ConfigService
from ..identity.deps import access_decision
from ..store import ArtifactStore
from .routers import router
from .routers_s1 import router_s1
from .routers_s1_data import register_data_jobs, router_s1_data
from .routers_s1_exec import router_s1_exec

STATUS = {ErrorCode.NOT_FOUND: 404, ErrorCode.CONFLICT: 409, ErrorCode.SCHEMA_VIOLATION: 422,
          ErrorCode.INVALID_TOPOLOGY: 422, ErrorCode.INVALID_RULE: 422, ErrorCode.INVALID_TRANSITION: 422,
          ErrorCode.IMPORT_INVALID: 422, ErrorCode.COMPARISON_INCOMPATIBLE: 422, ErrorCode.ACCESS_VIOLATION: 500,
          # S₁ (v1.1 15)
          ErrorCode.UNAUTHENTICATED: 401, ErrorCode.IDEMPOTENCY_CONFLICT: 409, ErrorCode.PREVIEW_LIMIT_EXCEEDED: 413,
          ErrorCode.NOT_APPROVED: 403, ErrorCode.CUSTOMER_DATA_NOT_ALLOWED: 403, ErrorCode.CREDENTIAL_INVALID: 424,
          ErrorCode.PLUGIN_UNKNOWN: 400, ErrorCode.MAPPING_INVALID: 422, ErrorCode.DEFINITION_INVALID: 422,
          ErrorCode.DEFINITION_NOT_FROZEN: 422, ErrorCode.DEFINITION_INCOMPATIBLE: 422, ErrorCode.PLAN_INVALID: 422,
          ErrorCode.AXIS_VIOLATION: 422, ErrorCode.CONDITIONS_UNVERIFIED: 422, ErrorCode.LIMIT_REACHED: 403}


def error_json(code: ErrorCode, msg: str, field: str | None, details: tuple[tuple[str, str], ...],
               exp: str | None = None) -> dict[str, object]:
    body = ErrorResponse(error=ErrorBody(code=ErrorCodeC(code.value), message=msg,
                                         field=FieldId(field) if field in {f.value for f in FieldId} else None,
                                         details=tuple(ErrorDetail(path=p, issue=i) for p, i in details),
                                         experiment_id=exp))
    return body.model_dump(mode="json")


def create_app(data_dir: str | Path | None = None, background: bool = True) -> FastAPI:
    settings = Settings.load(data_dir)
    root = settings.data
    app = FastAPI(title="CIRA API", version="1.0.2")
    store = ArtifactStore(root)
    app.state.settings = settings
    app.state.control = Control(store, background=background)
    app.state.jobs = JobQueue(store, workers=settings.job_workers, max_inflight=settings.max_inflight,
                              start=background, inline=not background)
    app.state.jobs_interrupted = app.state.jobs.recover_on_start()
    app.state.vault = Vault(settings.vault_dir, settings.vault_key_file)
    app.state.vault_pending_removed = app.state.vault.cleanup_pending()
    app.state.plugins = default_registry()
    app.state.ai = AIConfigService(store, app.state.plugins, app.state.vault, settings.egress_allowlist)
    app.state.definitions = DefinitionService(store, now_iso)
    app.state.data = DataService(store, app.state.plugins, app.state.definitions, now_iso,
                                 Pseudonymizer(app.state.vault) if app.state.vault.available() else None,
                                 settings.source_max_bytes)
    register_data_jobs(app)
    # P3 — LIVE execution (v1.1 07, 08): call protocol with crash recovery before anything can send
    calls = CallProtocol(store)
    app.state.calls_recovered = calls.recover_on_start()
    app.state.approvals = ApprovalService(store, app.state.ai, calls, now_iso)
    app.state.execution = ExecutionService(store, app.state.ai, app.state.plugins, app.state.vault,
                                           app.state.approvals, calls, settings.egress_allowlist,
                                           settings.max_inflight)
    app.state.configs = ConfigService(store, app.state.definitions)
    app.state.live = LiveRuntime(store, app.state.control.orch, app.state.ai, app.state.execution,
                                 app.state.approvals, app.state.configs, app.state.definitions, app.state.jobs)
    app.state.live_interrupted = app.state.live.mark_interrupted(app.state.jobs_interrupted)

    @app.middleware("http")
    async def _owner(request: Request, call_next: Any) -> Any:  # v1.1 05.3, ADR-S1-02
        deny = access_decision(root, request.method, request.url.path, request.headers.get("authorization"))
        if deny is not None:
            return JSONResponse(error_json(ErrorCode.UNAUTHENTICATED, deny, None, ()), status_code=401)
        return await call_next(request)

    app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins),
                       allow_methods=["*"], allow_headers=["*"])

    @app.exception_handler(CiraError)
    async def _cira(_: Request, e: CiraError) -> JSONResponse:
        exp = next((s for s in e.subjects if s.startswith("exp:")), None)
        return JSONResponse(error_json(e.code, e.message, e.field, e.details, exp), status_code=STATUS.get(e.code, 422))

    @app.exception_handler(RequestValidationError)
    async def _val(_: Request, e: RequestValidationError) -> JSONResponse:
        det = tuple((".".join(str(x) for x in err.get("loc", ())), str(err.get("msg", ""))) for err in e.errors())
        return JSONResponse(error_json(ErrorCode.SCHEMA_VIOLATION, "request does not match the contract", None, det),
                            status_code=422)

    @app.exception_handler(ValueError)
    async def _value(_: Request, e: ValueError) -> JSONResponse:
        return JSONResponse(error_json(ErrorCode.SCHEMA_VIOLATION, str(e)[:500], None, ()), status_code=422)

    app.include_router(router)
    app.include_router(router_s1)
    app.include_router(router_s1_data)
    app.include_router(router_s1_exec)
    return app

