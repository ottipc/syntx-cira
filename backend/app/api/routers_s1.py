"""S₁ routes (v1.1 14). P0: #59 readiness · P1: #1–17 AI configuration, #57/58 form schemas.

Every /s1 route needs the owner token (middleware, ADR-S1-02). Every /s1 POST needs an `Idempotency-Key`: the same
key with the same body returns the stored response; the same key with another body is 409 IDEMPOTENCY_CONFLICT.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Body, Request
from fastapi.responses import JSONResponse

from ..contracts import ai as ai_c
from ..contracts import data as data_c
from ..contracts import f05_live as f05l
from ..contracts.registry import ARTIFACT_TYPES
from ..contracts.s1_common import UI_KEY, VersionedId
from ..core.errors import CiraError, ErrorCode
from ..execution import AIConfigService
from ..identity import owner_token
from ..plugins import PluginRegistry, form_schema

router_s1 = APIRouter()


def _ai(req: Request) -> AIConfigService:
    return req.app.state.ai  # type: ignore[no-any-return]


def _plugins(req: Request) -> PluginRegistry:
    return req.app.state.plugins  # type: ignore[no-any-return]


def _dump(x: Any) -> Any:
    return x.model_dump(mode="json") if hasattr(x, "model_dump") else x


def idempotent(req: Request, body: Any, status: int, fn: Callable[[], Any]) -> JSONResponse:
    key = req.headers.get("idempotency-key")
    if not key or len(key) > 200:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, "Idempotency-Key header required (1–200 characters)",
                        details=(("Idempotency-Key", "required"),))
    digest = hashlib.sha256(json.dumps([req.method, req.url.path, body], sort_keys=True,
                                       ensure_ascii=False).encode("utf-8")).hexdigest()
    store = req.app.state.control.store
    prev = store.idem_get(key)
    if prev is not None:
        if prev["digest"] != digest:
            raise CiraError(ErrorCode.IDEMPOTENCY_CONFLICT, "Idempotency-Key reused with a different request")
        return JSONResponse(prev["body"], status_code=prev["status"])
    out = _dump(fn())
    store.idem_put(key, digest, status, out)
    return JSONResponse(out, status_code=status)


# ---- #59 readiness (operations) -------------------------------------------------------------------------
@router_s1.get("/readiness")
def readiness(req: Request) -> JSONResponse:
    """#59 — operational readiness per v1.1 14.2: store, vault, workers (the owner token is reported, not
    required: it is created after start). Not a permit for anything (14.1). `/health` stays the liveness probe."""
    st = req.app.state
    data = st.settings.data
    checks = {
        "store": (data / "objects").is_dir(),
        "owner_token_configured": owner_token.configured(data),
        "vault_available": st.vault.available(),
        "job_workers": st.jobs.workers_alive() if st.control.background else 0,
        "jobs_interrupted_on_start": len(st.jobs_interrupted),
    }
    ready = bool(checks["store"]) and bool(checks["vault_available"]) and \
        (not st.control.background or int(checks["job_workers"]) > 0)
    return JSONResponse({"status": "ready" if ready else "not_ready", "checks": checks},
                        status_code=200 if ready else 503)


# ---- #1 plugins -------------------------------------------------------------------------------------------
@router_s1.get("/s1/ai/plugins")
def plugins(req: Request) -> JSONResponse:
    return JSONResponse([{
        "family_id": p.family_id, "version": p.version, "label": p.label,
        "capabilities": p.capabilities().model_dump(mode="json"),
        "schemas": {k: f"provider/{p.family_id}/{k}" for k in ("config", "model", "parameters")},
        "presets": list(p.presets()),
    } for p in _plugins(req).providers()])


# ---- #2–8 providers, models, parameter sets ---------------------------------------------------------------
@router_s1.post("/s1/ai/providers", status_code=201)
def create_provider(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _ai(req).create_provider(body))


@router_s1.get("/s1/ai/providers")
def list_providers(req: Request) -> JSONResponse:
    return JSONResponse(_ai(req).listing("provider_config"))


@router_s1.post("/s1/ai/providers/{provider_id}/probe")
def probe(req: Request, provider_id: str, body: dict[str, Any] | None = Body(None)) -> JSONResponse:
    b = ai_c.ProbeInput.model_validate_json(json.dumps(body or {}))
    return idempotent(req, body or {}, 200, lambda: _ai(req).probe(provider_id, b.revision, b.credential))


@router_s1.post("/s1/ai/models", status_code=201)
def create_model(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _ai(req).create_model(body))


@router_s1.get("/s1/ai/models")
def list_models(req: Request) -> JSONResponse:
    return JSONResponse(_ai(req).listing("model_config"))


@router_s1.post("/s1/ai/parameter-sets", status_code=201)
def create_parameter_set(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _ai(req).create_parameter_set(body))


@router_s1.get("/s1/ai/parameter-sets")
def list_parameter_sets(req: Request) -> JSONResponse:
    return JSONResponse(_ai(req).listing("parameter_set"))


# ---- #9–12 credentials (the secret is never echoed) ---------------------------------------------------------
@router_s1.post("/s1/ai/credentials", status_code=201)
def create_credential(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    try:
        b = ai_c.CredentialInput.model_validate_json(json.dumps(body))
    except ValueError:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, "credential input invalid (provider, alias, secret)") from None
    redacted = {**body, "secret": hashlib.sha256(b.secret.encode()).hexdigest()}  # digest only for idempotency
    return idempotent(req, redacted, 201, lambda: _ai(req).create_credential(b.provider, b.alias, b.secret))


@router_s1.get("/s1/ai/credentials")
def list_credentials(req: Request) -> JSONResponse:
    return JSONResponse(_ai(req).credentials())


@router_s1.post("/s1/ai/credentials/{credential_id}/rotate")
def rotate_credential(req: Request, credential_id: str, body: dict[str, Any] = Body(...)) -> JSONResponse:
    try:
        b = ai_c.CredentialRotateInput.model_validate_json(json.dumps(body))
    except ValueError:
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, "rotation input invalid (secret)") from None
    redacted = {"secret": hashlib.sha256(b.secret.encode()).hexdigest()}
    return idempotent(req, redacted, 200, lambda: _ai(req).rotate_credential(credential_id, b.secret))


@router_s1.post("/s1/ai/credentials/{credential_id}/revoke")
def revoke_credential(req: Request, credential_id: str) -> JSONResponse:
    return idempotent(req, {}, 200, lambda: _ai(req).revoke_credential(credential_id))


# ---- #13–17 profiles and bindings -------------------------------------------------------------------------
@router_s1.post("/s1/ai/profiles", status_code=201)
def create_profile(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _ai(req).create_profile(body))


@router_s1.get("/s1/ai/profiles")
def list_profiles(req: Request) -> JSONResponse:
    return JSONResponse(_ai(req).listing("engine_profile"))


@router_s1.post("/s1/ai/bindings", status_code=201)
def seal_binding(req: Request, body: dict[str, Any] = Body(...)) -> JSONResponse:
    return idempotent(req, body, 201, lambda: _ai(req).seal_binding(body))


@router_s1.get("/s1/ai/bindings/{binding_hash}")
def get_binding(req: Request, binding_hash: str) -> JSONResponse:
    b = _ai(req).binding(binding_hash)
    return JSONResponse({"binding": b.model_dump(mode="json"),
                         "compiler_view": _ai(req).compiler_view(b).model_dump(mode="json")})


@router_s1.get("/s1/ai/bindings/{binding_hash}/readiness")
def binding_readiness(req: Request, binding_hash: str) -> JSONResponse:
    return JSONResponse(_ai(req).readiness(binding_hash).model_dump(mode="json"))


# ---- #57/58 form schemas (v1.1 14.3) ---------------------------------------------------------------------
CONTRACT_FORMS: dict[str, Any] = {
    "provider_config": ai_c.ProviderConfigInput, "model_config": ai_c.ModelConfigInput,
    "parameter_set": ai_c.ParameterSetInput, "engine_profile": f05l.EngineProfileInput,
    "credential": ai_c.CredentialInput, "credential_rotate": ai_c.CredentialRotateInput,
    "binding": ai_c.BindingInput, "probe": ai_c.ProbeInput, "versioned_id": VersionedId,
    # P2 — data configuration
    "source": data_c.SourceInput, "mapping_spec": data_c.MappingSpecInput, "definition": data_c.DefinitionInput,
    "validate": data_c.ValidateInput, "freeze": data_c.FreezeInput, "snapshot": data_c.SnapshotInput,
    "theta_preview": data_c.ThetaPreviewInput, "intake": data_c.IntakeInput,
    "mapping_preview": data_c.MappingPreviewInput,
}


def _ui_overlay(schema: dict[str, Any], defs: dict[str, Any] | None = None, depth: int = 0) -> dict[str, Any]:
    """S₀ definition schemas carry no UI annotations (S₀ stays unchanged); the server derives presentational
    `x-cira-ui` hints from the JSON types so that every form is still schema-driven (INV-24, ADR-S1-04)."""
    defs = schema.get("$defs", defs or {})
    for i, (name, prop) in enumerate(schema.get("properties", {}).items()):
        target = prop
        if "$ref" in prop:
            target = defs.get(prop["$ref"].split("/")[-1], {})
        t = target.get("type") or next((x.get("type") for x in prop.get("anyOf", []) if x.get("type") != "null"), None)
        widget = ("select" if "enum" in target or "const" in target else "number" if t in ("integer", "number")
                  else "checkbox" if t == "boolean" else "text" if t == "string" else
                  "list" if t == "array" else "json")
        prop.setdefault(UI_KEY, {"order": i + 1, "widget": widget, "group": "main"})
    if depth == 0:
        for d in defs.values():
            _ui_overlay(d, defs, 1)
    return schema


def schema_index(reg: PluginRegistry) -> dict[str, str]:
    out = {f"contract/{k}": "1.0.0" for k in CONTRACT_FORMS}
    for p in reg.providers():
        for k in ("config", "model", "parameters"):
            out[f"provider/{p.family_id}/{k}"] = p.version
    for ps in reg.parsers():
        out[f"parser/{ps.format_id}/options"] = ps.version
    for t in reg.transforms():
        out[f"transform/{t.transform_id}/args"] = t.version
    for kind in data_c.DefinitionKind:
        out[f"definition/{kind.value}"] = "1.0.2"
    return dict(sorted(out.items()))


def schema_of(reg: PluginRegistry, ref: str) -> dict[str, Any]:
    parts = ref.split("/")
    if len(parts) == 2 and parts[0] == "contract" and parts[1] in CONTRACT_FORMS:
        s = CONTRACT_FORMS[parts[1]].model_json_schema(mode="validation")
        props = s.get("properties", {})
        s["x-cira-ui-order"] = sorted(props, key=lambda k: props[k].get(UI_KEY, {}).get("order", 10_000))
        return {"schema_ref": ref, "version": "1.0.0", "json_schema": s, "ui_order": s["x-cira-ui-order"]}
    if len(parts) == 3 and parts[0] == "provider" and parts[2] in ("config", "model", "parameters"):
        try:
            p = reg.provider(parts[1])
        except LookupError:
            raise CiraError(ErrorCode.PLUGIN_UNKNOWN, f"provider family {parts[1]!r} unknown") from None
        m = {"config": p.config_model, "model": p.model_model, "parameters": p.parameter_model}[parts[2]]
        s = form_schema(m)
        return {"schema_ref": ref, "version": p.version, "json_schema": s, "ui_order": s["x-cira-ui-order"]}
    try:
        if len(parts) == 3 and parts[0] == "parser" and parts[2] == "options":
            ps = reg.parser(parts[1])
            s = form_schema(ps.options_model)
            return {"schema_ref": ref, "version": ps.version, "json_schema": s, "ui_order": s["x-cira-ui-order"]}
        if len(parts) == 3 and parts[0] == "transform" and parts[2] == "args":
            t = reg.transform(parts[1])
            s = form_schema(t.args_model)
            return {"schema_ref": ref, "version": t.version, "json_schema": s, "ui_order": s["x-cira-ui-order"]}
    except LookupError as e:
        raise CiraError(ErrorCode.PLUGIN_UNKNOWN, str(e)) from None
    if len(parts) == 2 and parts[0] == "definition" and parts[1] in data_c.DefinitionKind.__members__:
        model = ARTIFACT_TYPES[data_c.NATIVE[data_c.DefinitionKind(parts[1])][0]]
        s = _ui_overlay(model.model_json_schema(mode="validation"))
        props = s.get("properties", {})
        s["x-cira-ui-order"] = list(props)
        return {"schema_ref": ref, "version": "1.0.2", "json_schema": s, "ui_order": s["x-cira-ui-order"]}
    raise CiraError(ErrorCode.NOT_FOUND, f"schema {ref!r} not found")


@router_s1.get("/s1/schemas")
def schemas(req: Request) -> JSONResponse:
    return JSONResponse(schema_index(_plugins(req)))


@router_s1.get("/s1/schemas/{schema_ref:path}")
def schema(req: Request, schema_ref: str) -> JSONResponse:
    return JSONResponse(schema_of(_plugins(req), schema_ref))
