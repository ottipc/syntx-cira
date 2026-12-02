"""S₁ data routes (v1.1 14.2 #18–35). Owner token (middleware) and Idempotency-Key on every POST. Validation,
intake and snapshots run as jobs (inline when the app runs without background execution)."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Body, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

from ..contracts.data import (NATIVE, DefinitionInput, DefinitionKind, FreezeInput, IntakeInput, MappingPreviewInput,
                              SnapshotInput, SourceInput, ThetaPreviewInput, ValidateInput, DEPENDS_ON)
from ..contracts.execution import JobState, JobTaskSpec
from ..contracts.s1_common import DatasetOrigin, VersionedId
from ..core.errors import CiraError, ErrorCode
from ..data import DataService, DefinitionService, PreviewLimit, theta_preview
from ..execution import JobOutcome
from ..experiments import catalog
from .routers_s1 import idempotent

router_s1_data = APIRouter()


def _data(req: Request) -> DataService:
    return req.app.state.data  # type: ignore[no-any-return]


def _defs(req: Request) -> DefinitionService:
    return req.app.state.definitions  # type: ignore[no-any-return]


def _parse(model: type[Any], body: Any) -> Any:
    try:
        return model.model_validate_json(json.dumps(body if body is not None else {}, ensure_ascii=False))
    except ValidationError as e:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, f"{model.__name__} invalid", field="F10",
                        details=tuple(("body", f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
                                      for err in e.errors()[:30])) from None


def _kind(k: str) -> DefinitionKind:
    try:
        return DefinitionKind(k)
    except ValueError:
        raise CiraError(ErrorCode.NOT_FOUND, f"definition kind {k!r} unknown", field="F10") from None


def _dump(x: Any) -> Any:
    return x.model_dump(mode="json") if isinstance(x, BaseModel) else x


# ---- jobs ------------------------------------------------------------------------------------------------
JOB_RESULTS_KEPT = 1000  # P6: results stay readable after the 202 answer (GET /s1/exec/jobs/{id}/result)


def keep_result(app: FastAPI, job_id: str, result: dict[str, Any]) -> None:
    """Process memory, bounded; the durable truth stays the stored artifacts (definitions, intakes, snapshots)."""
    res = app.state.job_results
    res[job_id] = result
    while len(res) > JOB_RESULTS_KEPT:
        res.pop(next(iter(res)))


def register_data_jobs(app: FastAPI) -> None:
    app.state.job_results = {}
    jobs, data, defs = app.state.jobs, app.state.data, app.state.definitions

    def args(ctx: Any) -> dict[str, Any]:
        return json.loads(dict(ctx.task.arguments)["json"])  # type: ignore[no-any-return]

    def validate(ctx: Any) -> JobOutcome:
        a = args(ctx)
        d, rep = defs.validate(DefinitionKind(a["kind"]), VersionedId(**a["vid"]),
                               {DefinitionKind(k): VersionedId(**v) for k, v in a["bases"].items()})
        keep_result(app, ctx.job_id, {"definition": _dump(d), "report": _dump(rep)})
        return JobOutcome(JobState.COMPLETED)

    def intake(ctx: Any) -> JobOutcome:
        a = args(ctx)
        ev = data.run_intake(a["intake"], a["source"], VersionedId(**a["mapping"]))
        keep_result(app, ctx.job_id, {"intake": _dump(ev)})
        return JobOutcome(JobState.COMPLETED if ev.status == "VALIDATED" else JobState.FAILED,
                          ev.errors[0] if ev.errors else None)

    def snapshot(ctx: Any) -> JobOutcome:
        a = args(ctx)
        inp = SnapshotInput.model_validate_json(json.dumps(a["input"]))
        snap = defs.snapshot(inp, [data.source_ref(s) for s in inp.sources],
                             [data.mapping(m)[1] for m in inp.mappings],
                             tuple(a["fixture_basis"]) if a.get("fixture_basis") else None)
        keep_result(app, ctx.job_id, {"snapshot": _dump(snap)})
        return JobOutcome(JobState.COMPLETED)
    jobs.register("VALIDATE", validate)
    jobs.register("INTAKE_MAP", intake)
    jobs.register("SNAPSHOT", snapshot)


def _submit(req: Request, kind: str, subject: str, a: dict[str, Any]) -> dict[str, Any]:
    jobs = req.app.state.jobs
    jid = jobs.submit(JobTaskSpec(kind=kind, subject=subject,  # type: ignore[arg-type]
                                  arguments=(("json", json.dumps(a, sort_keys=True)),)))
    evs = jobs.events(jid)
    out: dict[str, Any] = {"job_id": jid, "state": evs[-1].state.value}
    if evs[-1].error is not None:
        out["error"] = evs[-1].error.model_dump(mode="json")
    if jid in req.app.state.job_results:
        out["result"] = req.app.state.job_results[jid]
    return out


# ---- #18–19 parsers, transforms ---------------------------------------------------------------------------
@router_s1_data.get("/s1/data/parsers")
def parsers(req: Request) -> JSONResponse:
    return JSONResponse([{"format_id": p.format_id, "version": p.version, "label": p.label,
                          "schema": f"parser/{p.format_id}/options"} for p in req.app.state.plugins.parsers()])


@router_s1_data.get("/s1/data/transforms")
def transforms(req: Request) -> JSONResponse:
    return JSONResponse([{"transform_id": t.transform_id, "version": t.version, "label": t.label,
                          "schema": f"transform/{t.transform_id}/args"} for t in req.app.state.plugins.transforms()])


# ---- #20 sources ------------------------------------------------------------------------------------------
@router_s1_data.post("/s1/data/sources", status_code=201)
def create_source(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(SourceInput, body)
    return idempotent(req, body, 201, lambda: _data(req).create_source(inp))


# ---- #21–23 mappings --------------------------------------------------------------------------------------
@router_s1_data.post("/s1/data/mappings", status_code=201)
def create_mapping(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _data(req).create_mapping(body))


@router_s1_data.get("/s1/data/mappings")
def list_mappings(req: Request) -> JSONResponse:
    return JSONResponse(_data(req).mappings())


@router_s1_data.post("/s1/data/mappings/{mapping_id}/preview")
def preview_mapping(req: Request, mapping_id: str, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(MappingPreviewInput, body)
    return idempotent(req, body, 200, lambda: _data(req).preview(mapping_id, inp.revision, inp.source, inp.sample))


# ---- #24–25 intakes ---------------------------------------------------------------------------------------
@router_s1_data.post("/s1/data/intakes", status_code=202)
def create_intake(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(IntakeInput, body)

    def run() -> dict[str, Any]:
        iid = _data(req).new_intake(inp.source, inp.mapping)
        out = _submit(req, "INTAKE_MAP", iid, {"intake": iid, "source": inp.source,
                                                "mapping": inp.mapping.model_dump(mode="json")})
        return {"intake_id": iid, **out}
    return idempotent(req, body, 202, run)


@router_s1_data.get("/s1/data/intakes/{intake_id}")
def get_intake(req: Request, intake_id: str) -> JSONResponse:
    evs = _data(req).intake_events(intake_id)
    if not evs:
        raise CiraError(ErrorCode.NOT_FOUND, f"intake {intake_id} not found", field="F10")
    return JSONResponse({"intake_id": intake_id, "events": [e.model_dump(mode="json") for e in evs]})


# ---- #26–32 definitions -----------------------------------------------------------------------------------
@router_s1_data.get("/s1/data/definitions/kinds")
def kinds(req: Request) -> JSONResponse:
    return JSONResponse([{"kind": k.value, "native_type": NATIVE[k][0], "writer": NATIVE[k][1],
                          "depends_on": [{"kind": b.value, "binding": m} for b, m in DEPENDS_ON[k]],
                          "schema": f"definition/{k.value}"} for k in DefinitionKind])


def _fixture_payload(kind: DefinitionKind, ident: str) -> dict[str, Any]:
    t = NATIVE[kind][0]
    if kind is DefinitionKind.ANNOTATIONS:
        m = catalog.annotations_for(ident)
        if m is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"no annotation fixture for scenario {ident}", field="F10")
    else:
        m = catalog.get(t, ident)
    return m.model_dump(mode="json")


@router_s1_data.post("/s1/data/definitions", status_code=201)
def create_definition(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(DefinitionInput, body)
    sources = [x is not None for x in (inp.payload, inp.derive_from_fixture, inp.derive_from_revision)]
    if sum(sources) != 1:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, "exactly one of payload, derive_from_fixture, derive_from_revision",
                        field="F10")

    def run() -> Any:
        defs = _defs(req)
        if inp.derive_from_fixture is not None:
            payload = _fixture_payload(inp.kind, inp.derive_from_fixture)
            return defs.create(inp.kind, payload, DatasetOrigin.SYNTHETIC, "FROM_FIXTURE",
                               library_id=inp.library_id)
        if inp.derive_from_revision is not None:
            base = defs.revision(inp.kind, inp.derive_from_revision)
            payload = defs.native(inp.kind, base).model_dump(mode="json")
            return defs.create(inp.kind, payload, base.origin, "FROM_REVISION", derived_from=base.native_ref,
                               library_id=inp.derive_from_revision.id)
        if inp.origin is None:
            raise CiraError(ErrorCode.SCHEMA_VIOLATION, "authored definitions need an explicit origin "
                                                        "(SYNTHETIC or CUSTOMER)", field="F10")
        return defs.create(inp.kind, inp.payload or {}, inp.origin, "AUTHORED", library_id=inp.library_id)
    return idempotent(req, body, 201, run)


@router_s1_data.get("/s1/data/definitions")
def list_definitions(req: Request) -> JSONResponse:
    return JSONResponse(_defs(req).listing())


@router_s1_data.get("/s1/data/definitions/{kind}/{lib_id}")
def get_definition(req: Request, kind: str, lib_id: str) -> JSONResponse:
    k, defs = _kind(kind), _defs(req)
    revs = defs.revisions(k, lib_id)
    if not revs:
        raise CiraError(ErrorCode.NOT_FOUND, f"{kind} {lib_id} not found", field="F10")
    out = []
    for r, d in sorted(revs.items()):
        rep = defs.report(d)
        out.append({"revision": d.model_dump(mode="json"), "effective_status": defs.effective_status(d),
                    "native": defs.native(k, d).model_dump(mode="json"),
                    "report": rep.model_dump(mode="json") if rep else None,
                    "dependents": [{"kind": x.kind.value, "id": x.id.model_dump(mode="json")}
                                   for x in defs.dependents(k, d.id)]})
    return JSONResponse({"kind": k.value, "id": lib_id, "revisions": out})


def _rev(req: Request, k: DefinitionKind, lib_id: str, revision: int | None) -> VersionedId:
    revs = _defs(req).revisions(k, lib_id)
    if not revs:
        raise CiraError(ErrorCode.NOT_FOUND, f"{k.value} {lib_id} not found", field="F10")
    return VersionedId(id=lib_id, revision=max(revs) if revision is None else revision)


@router_s1_data.post("/s1/data/definitions/{kind}/{lib_id}/validate", status_code=202)
def validate(req: Request, kind: str, lib_id: str, body: dict[str, Any] | None = Body(None)) -> JSONResponse:
    k, inp = _kind(kind), _parse(ValidateInput, body)
    vid = _rev(req, k, lib_id, inp.revision)
    st = _defs(req).revision(k, vid).status
    if st in ("FROZEN", "RETIRED"):
        raise CiraError(ErrorCode.CONFLICT, f"{k.value} {lib_id} r{vid.revision} is {st}; create a new revision",
                        field="F10")
    a = {"kind": k.value, "vid": vid.model_dump(mode="json"),
         "bases": {b.value: v.model_dump(mode="json") for b, v in inp.bases.items()}}
    return idempotent(req, body or {}, 202, lambda: _submit(req, "VALIDATE", f"def:{k.value.lower()}", a))


@router_s1_data.post("/s1/data/definitions/{kind}/{lib_id}/freeze")
def freeze(req: Request, kind: str, lib_id: str, body: dict[str, Any] = Body(...)) -> JSONResponse:
    k, inp = _kind(kind), _parse(FreezeInput, body)
    vid = _rev(req, k, lib_id, inp.revision)
    return idempotent(req, body, 200, lambda: _defs(req).freeze(k, vid, inp.note))


@router_s1_data.post("/s1/data/definitions/{kind}/{lib_id}/retire")
def retire(req: Request, kind: str, lib_id: str, body: dict[str, Any] = Body(...)) -> JSONResponse:
    k = _kind(kind)
    vid = _rev(req, k, lib_id, int(body["revision"]) if "revision" in body else None)
    return idempotent(req, body, 200, lambda: _defs(req).retire(k, vid))


# ---- #33–35 snapshots and Θ preview -----------------------------------------------------------------------
@router_s1_data.post("/s1/data/snapshots", status_code=202)
def create_snapshot(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(SnapshotInput, body)
    defs = _defs(req)
    s = defs.resolve_set(dict(inp.definitions))  # preconditions are request errors (422), not job failures
    if s.closure != "CLOSED":
        raise CiraError(ErrorCode.DEFINITION_NOT_FROZEN, f"snapshot needs a CLOSED set of FROZEN definitions "
                                                         f"(closure {s.closure})", field="F10",
                        details=tuple(("definitions", p) for p in s.problems))
    fixture = tuple(sorted(v.id for k, v in inp.definitions.items()
                           if defs.revision(k, v).derivation == "FROM_FIXTURE")) or None
    a = {"input": inp.model_dump(mode="json"), "fixture_basis": list(fixture) if fixture else None}
    return idempotent(req, body, 202, lambda: _submit(req, "SNAPSHOT", "snap:new", a))


@router_s1_data.get("/s1/data/snapshots/{snapshot_hash}")
def get_snapshot(req: Request, snapshot_hash: str) -> JSONResponse:
    defs = _defs(req)
    s = defs.get_snapshot(snapshot_hash)
    return JSONResponse({"snapshot": s.model_dump(mode="json"),
                         "use_view": defs.use_view(snapshot_hash).model_dump(mode="json")})


@router_s1_data.post("/s1/data/theta-preview")
def preview_theta(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    inp = _parse(ThetaPreviewInput, body)
    need = {DefinitionKind.TOPOLOGY, DefinitionKind.GOVERNANCE, DefinitionKind.SCENARIO,
            DefinitionKind.OBSERVATION_CONFIG}
    if not need <= set(inp.definitions):
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, f"Θ preview needs {sorted(k.value for k in need)}", field="F10")
    m = _defs(req).models_of(dict(inp.definitions))
    st = req.app.state.settings

    def run() -> Any:
        try:
            return theta_preview(m[DefinitionKind.TOPOLOGY], m[DefinitionKind.GOVERNANCE],  # type: ignore[arg-type]
                                 m[DefinitionKind.SCENARIO], m[DefinitionKind.OBSERVATION_CONFIG],  # type: ignore[arg-type]
                                 m.get(DefinitionKind.TARGET), m.get(DefinitionKind.WEIGHT_SET),  # type: ignore[arg-type]
                                 min(inp.max_ticks or st.preview_max_ticks, st.preview_max_ticks),
                                 st.preview_max_nodes)
        except PreviewLimit as e:
            raise CiraError(ErrorCode.PREVIEW_LIMIT_EXCEEDED, str(e), field="F10") from None
        except CiraError as e:
            raise CiraError(ErrorCode.DEFINITION_INCOMPATIBLE, f"definitions do not run together: {e.message}",
                            field="F10") from None
    return idempotent(req, body, 200, run)
