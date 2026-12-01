"""S₁ experiment and execution routes (v1.1 14.2). P3: #36/#37 experiment configuration, #42/#43 run approvals,
#44 start, #45 cancel, #46 status, #49–#56 jobs, call protocol, raw responses, reconciliation, event feed.

Owner token on every route (middleware), Idempotency-Key on every POST. Run errors (RATE_LIMITED, OUTPUT_INVALID,
DISPATCH_UNCERTAIN, …) are not HTTP errors; they appear in slot status, job and call events (v1.1 15).
"""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Body, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from ..contracts.execution import ApprovalInput, CallRecord, JobState, RawResponse, ReconcileInput
from ..contracts.experiment import StartInput
from ..contracts.events import StageEventEnvelopeV2
from ..core.errors import CiraError, ErrorCode
from ..experiments.live import LiveRuntime
from ..store import FieldReader
from ..contracts.common import FieldId
from .routers_s1 import idempotent

router_s1_exec = APIRouter()


def _rt(req: Request) -> LiveRuntime:
    return req.app.state.live  # type: ignore[no-any-return]


def _parse(model: type[Any], body: Any) -> Any:
    try:
        return model.model_validate_json(json.dumps(body if body is not None else {}, ensure_ascii=False))
    except ValidationError as e:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, f"{model.__name__} invalid",
                        details=tuple(("body", f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
                                      for err in e.errors()[:30])) from None


def _timeless(rec: CallRecord) -> dict[str, Any]:
    d = rec.model_dump(mode="json")
    d.pop("observed_at")
    return d


# ---- #36/#37 experiment configuration --------------------------------------------------------------------------
@router_s1_exec.post("/s1/experiments/configs", status_code=201)
def create_config(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    def run() -> Any:
        cfg = _rt(req).configs.create(body)
        return {"config": cfg.model_dump(mode="json"),
                "ref": _rt(req).configs.ref(cfg.config_hash).model_dump(mode="json")}
    return idempotent(req, body, 201, run)


@router_s1_exec.get("/s1/experiments/configs/{config_hash}")
def get_config(req: Request, config_hash: str) -> JSONResponse:
    rt = _rt(req)
    return JSONResponse({"config": rt.configs.get(config_hash).model_dump(mode="json"),
                         "ref": rt.configs.ref(config_hash).model_dump(mode="json")})


# ---- #42/#43 run approvals ------------------------------------------------------------------------------------
@router_s1_exec.post("/s1/experiments/approvals", status_code=201)
def approve(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(ApprovalInput, body)

    def run() -> Any:
        rt = _rt(req)
        cfg = rt.configs.get(inp.subject)  # F09 resolves the subject; F08 never reads its content (02.2)
        if cfg.adapter != "LIVE":
            raise CiraError(ErrorCode.PLAN_INVALID, "run approvals are for LIVE plans; FIXTURE/IMPORT start without",
                            field="F09")
        a = rt.approvals.decide(rt.configs.ref(cfg.config_hash), cfg.config_hash,
                                tuple(b for b in (cfg.forward_binding, cfg.inverse_binding) if b), inp.limits,
                                inp.customer_data, inp.decision, inp.rationale)
        return rt.approvals.view(a.id)
    return idempotent(req, body, 201, run)


@router_s1_exec.post("/s1/experiments/approvals/{approval_id}/revoke")
def revoke(req: Request, approval_id: str) -> JSONResponse:
    def run() -> Any:
        _rt(req).approvals.revoke(approval_id)
        return _rt(req).approvals.view(approval_id)
    return idempotent(req, {}, 200, run)


# ---- #44–#46 start, cancel, status ------------------------------------------------------------------------------
@router_s1_exec.post("/s1/experiments/start", status_code=202)
def start(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(StartInput, body)

    def run() -> Any:
        out = _rt(req).start(inp.config, inp.approval)
        st, counts = _rt(req).orch.status_s1(out["experiment_id"])
        state = _rt(req).jobs.state(out["job_id"])
        return {**out, "state": state.value if state else "QUEUED", "status": st.value, "counts": counts}
    return idempotent(req, body, 202, run)


@router_s1_exec.post("/s1/experiments/{experiment_id}/cancel")
def cancel_experiment(req: Request, experiment_id: str) -> JSONResponse:
    return idempotent(req, {}, 200, lambda: _rt(req).cancel(experiment_id))


@router_s1_exec.get("/s1/experiments/{experiment_id}/status")
def experiment_status(req: Request, experiment_id: str) -> JSONResponse:
    rt = _rt(req)
    st, counts = rt.orch.status_s1(experiment_id)
    latest: dict[str, Any] = {}
    for ev in rt.store.stage_events_v2(experiment_id):
        e = StageEventEnvelopeV2.model_validate_json(json.dumps(ev))
        if e.slot is not None:
            latest[e.slot.key()] = {"slot": e.slot.model_dump(mode="json"),
                                    "status": e.execution_status.value if e.execution_status else None,
                                    "error": e.error.model_dump(mode="json") if e.error else None}
    jid = rt.job_of(experiment_id)
    js = rt.jobs.state(jid) if jid else None
    return JSONResponse({"experiment_id": experiment_id, "status": st.value, "counts": counts,
                         "job": {"job_id": jid, "state": js.value if js else None},
                         "slots": [latest[k] for k in sorted(latest)]})


# ---- #49–#52 jobs -----------------------------------------------------------------------------------------------
@router_s1_exec.get("/s1/exec/jobs")
def jobs(req: Request) -> JSONResponse:
    latest = _rt(req).jobs._latest()
    return JSONResponse([{"job_id": k, "kind": v.task.kind, "subject": v.task.subject, "state": v.state.value,
                          "seq": v.seq} for k, v in sorted(latest.items())])


@router_s1_exec.get("/s1/exec/jobs/{job_id}")
def job(req: Request, job_id: str) -> JSONResponse:
    evs = _rt(req).jobs.events(job_id)
    if not evs:
        raise CiraError(ErrorCode.NOT_FOUND, f"job {job_id} not found", field="F08")
    return JSONResponse([e.model_dump(mode="json") for e in evs])


@router_s1_exec.post("/s1/exec/jobs/{job_id}/cancel")
def cancel_job(req: Request, job_id: str) -> JSONResponse:
    def run() -> Any:
        rt = _rt(req)
        evs = rt.jobs.events(job_id)
        if not evs:
            raise CiraError(ErrorCode.NOT_FOUND, f"job {job_id} not found", field="F08")
        if evs[0].task.kind == "RUN":
            return rt.cancel(evs[0].task.subject)
        if not rt.jobs.cancel(job_id):
            raise CiraError(ErrorCode.CONFLICT, f"job {job_id} is {evs[-1].state.value}", field="F08")
        return {"job_id": job_id, "cancelled": True}
    return idempotent(req, {}, 200, run)


@router_s1_exec.post("/s1/exec/jobs/{job_id}/resume")
def resume_job(req: Request, job_id: str) -> JSONResponse:
    def run() -> Any:
        rt = _rt(req)
        if not rt.jobs.resume(job_id):
            st = rt.jobs.state(job_id)
            raise CiraError(ErrorCode.CONFLICT, f"only INTERRUPTED jobs resume (job is {st.value if st else '—'})",
                            field="F08")
        st = rt.jobs.state(job_id)
        return {"job_id": job_id, "state": st.value if st else None}
    return idempotent(req, {}, 200, run)


# ---- #53–#55 call protocol --------------------------------------------------------------------------------------
@router_s1_exec.get("/s1/exec/calls")
def calls(req: Request, experiment_id: str) -> JSONResponse:
    out = []
    for cid, evs in sorted(_rt(req).execution.calls.calls(experiment_id).items(),
                           key=lambda kv: (kv[1][0].call_key.tick, kv[1][0].call_key.direction.value,
                                           kv[1][0].call_key.attempt, kv[1][0].call_key.transport_try)):
        out.append({"call_event_id": cid, "call_key": evs[0].call_key.model_dump(mode="json"),
                    "state": evs[-1].state.value, "events": [_timeless(e) for e in evs],
                    "t_exec": [e.observed_at for e in evs]})  # wall clock kept apart from the timeless view (MI-08)
    return JSONResponse(out)


@router_s1_exec.get("/s1/exec/calls/{call_id}/raw")
def raw(req: Request, call_id: str) -> JSONResponse:
    rt = _rt(req)
    exp = rt.execution.calls.locate(call_id)
    evs = rt.execution.calls.events(exp, call_id) if exp else []
    ref = next((e.raw_ref for e in reversed(evs) if e.raw_ref is not None), None)
    if ref is None:
        raise CiraError(ErrorCode.NOT_FOUND, f"no raw response for {call_id}", field="F08")
    r = FieldReader(rt.store, FieldId.F08).get(ref.locator, "raw_response")
    assert isinstance(r, RawResponse)
    return JSONResponse(r.model_dump(mode="json"))


@router_s1_exec.post("/s1/exec/calls/{call_id}/reconcile")
def reconcile(req: Request, call_id: str, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(ReconcileInput, body)

    def run() -> Any:
        rt = _rt(req)
        rec = rt.execution.reconcile(call_id, inp.action)
        exp = rec.call_key.experiment_id
        rt.store.meta(exp, {"reconciled": call_id, "action": inp.action, "note": inp.note})
        out: dict[str, Any] = {"call": _timeless(rec), "job_id": None}
        if inp.action in ("MARK_NOT_SENT", "AUTHORIZE_RESEND"):
            jid = rt.rerun(exp)
            st = rt.jobs.state(jid)
            out.update(job_id=jid, state=st.value if st else JobState.QUEUED.value)
        return out
    return idempotent(req, body, 200, run)


# ---- #56 event feed ---------------------------------------------------------------------------------------------
@router_s1_exec.get("/s1/events")
def events(req: Request, experiment_id: str | None = None, after_seq: int = -1) -> JSONResponse:
    rt = _rt(req)
    out: list[dict[str, Any]] = []
    if experiment_id is not None:
        r = FieldReader(rt.store, FieldId.F08, experiment_id)
        n = -1
        for rec in rt.store.index(experiment_id):
            if rec.get("kind") == "stage_v2":
                n += 1
                if n > after_seq:
                    out.append({"seq": n, "kind": "stage_v2", "event": rec["event"]})
            elif rec.get("kind") == "artifact" and rec["artifact_type"] == "call_record":
                n += 1
                if n > after_seq:
                    c = r.get(rec["artifact_id"], "call_record")
                    assert isinstance(c, CallRecord)
                    out.append({"seq": n, "kind": "call", "event": _timeless(c), "t_exec": c.observed_at})
        jobs = [e for jid in [rt.job_of(experiment_id)] if jid for e in rt.jobs.events(jid)]
        return JSONResponse({"experiment_id": experiment_id, "events": out,
                             "job_events": [e.model_dump(mode="json") for e in jobs],
                             "last_seq": out[-1]["seq"] if out else after_seq})
    for n, e in enumerate(rt.store.config_entries("job_event")):
        if n > after_seq:
            p = rt.store.load_payload(e["artifact_id"], "job_event")
            out.append({"seq": n, "kind": "job", "event": p.model_dump(mode="json")})
    return JSONResponse({"events": out, "last_seq": out[-1]["seq"] if out else after_seq})
