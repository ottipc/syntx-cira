"""AI configuration service (S₁.1 v1.1 06.5): providers, models, parameter sets, credentials, engine profiles and
sealed execution bindings. Every change is a new immutable revision in the configuration index.

Writers: F08 for its own types; engine profiles are written with the F05 writer (v1.1 04.2, "F05 über Fassade").
"""

from __future__ import annotations

import json
import uuid
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from ..contracts.ai import (BindingInput, CredentialRef, CredentialStatus, ExecutionBinding, LevelState,
                            ModelConfig, ModelConfigInput, ParameterSet, ParameterSetInput, ProbeResult,
                            ProviderConfig, ProviderConfigInput, ReadinessLevel, ReadinessReport)
from ..contracts.common import FieldId, load
from ..contracts.f05_live import CompilerBindingView, EngineProfile, EngineProfileInput, MessagePart, ModelRequest
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, VersionedId, scientific
from ..core.canon_s1 import domain_hash
from ..core.errors import CiraError, ErrorCode
from ..plugins import PluginRegistry, PluginUnknown
from ..store import ArtifactStore, FieldReader, FieldWriter
from .clock import now_iso
from .egress import allowed
from .vault import Vault, VaultUnavailable

M = TypeVar("M", bound=BaseModel)
PREFIX = {"provider_config": "prov", "model_config": "mdl", "parameter_set": "pset", "engine_profile": "eprof",
          "credential_ref": "cred"}
WRITER = {"provider_config": FieldId.F08, "model_config": FieldId.F08, "parameter_set": FieldId.F08,
          "credential_ref": FieldId.F08, "execution_binding": FieldId.F08, "engine_profile": FieldId.F05}


def _bad(msg: str, problems: tuple[str, ...] = (), code: ErrorCode = ErrorCode.SCHEMA_VIOLATION) -> CiraError:
    return CiraError(code, msg, field="F08", details=tuple(("validation", p) for p in problems[:50]))


class AIConfigService:
    def __init__(self, store: ArtifactStore, plugins: PluginRegistry, vault: Vault,
                 egress_allowlist: tuple[str, ...] = ()) -> None:
        self.store = store
        self.plugins = plugins
        self.vault = vault
        self.egress = egress_allowlist
        self._r = FieldReader(store, FieldId.F08)

    # ---- generic revision handling -------------------------------------------------------------------
    def _writer(self, t: str) -> FieldWriter:
        return FieldWriter(self.store, WRITER[t], None, "cira.execution.ai_config", "1.0.0")

    def _entries(self, t: str, oid: str) -> list[dict[str, Any]]:
        return [e for e in self.store.config_entries(t) if e["logical_key"].startswith(f"{oid}:r")]

    def get(self, t: str, vid: VersionedId) -> BaseModel:
        e = self.store.config_latest(t, f"{vid.id}:r{vid.revision}")
        if e is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"{t} {vid.id} r{vid.revision} not found", field="F08",
                            subjects=(vid.id,))
        return self._r.get(e["artifact_id"], t)

    def ref_of(self, t: str, vid: VersionedId) -> ContentRef:
        e = self.store.config_latest(t, f"{vid.id}:r{vid.revision}")
        assert e is not None
        return ContentRef(artifact_type=t, schema_version=schema_version_of(t), content_hash=e["content_hash"],
                          locator=e["artifact_id"])

    def listing(self, t: str) -> list[dict[str, Any]]:
        """All objects of a type with their revisions (latest last)."""
        out: dict[str, list[Any]] = {}
        for e in self.store.config_entries(t):
            oid, _, rev = e["logical_key"].rpartition(":r")
            out.setdefault(oid, []).append((int(rev), e))
        res = []
        for oid in sorted(out):
            revs = sorted(out[oid], key=lambda x: x[0])
            res.append({"id": oid, "revisions": [r for r, _ in revs],
                        "latest": self._r.get(revs[-1][1]["artifact_id"], t).model_dump(mode="json")})
        return res

    def _new_revision(self, t: str, data: dict[str, Any], model: type[M], extra: dict[str, Any]) -> M:
        oid = data.pop("id", None) or f"{PREFIX[t]}:{uuid.uuid4().hex[:10]}"
        existing = self._entries(t, oid)
        rev = len(existing)
        payload = load(model, {**data, **extra, "id": {"id": oid, "revision": rev}})
        if existing:  # identical content as the latest revision ⇒ no new revision
            last = self._r.get(sorted(existing, key=lambda e: int(e["logical_key"].rpartition(":r")[2]))[-1][
                "artifact_id"], t)
            if {**last.model_dump(mode="json"), "id": None} == {**payload.model_dump(mode="json"), "id": None}:
                return last  # type: ignore[return-value]
        self._writer(t).put(t, payload, f"{oid}:r{rev}", None)
        return payload

    @staticmethod
    def _parse(model: type[M], body: dict[str, Any]) -> M:
        try:
            return model.model_validate_json(json.dumps(body, ensure_ascii=False))
        except ValidationError as e:
            raise _bad(f"{model.__name__} invalid", tuple(
                f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors())) from None

    def _plugin(self, family: str) -> Any:
        try:
            return self.plugins.provider(family)
        except PluginUnknown as e:
            raise _bad(str(e), code=ErrorCode.PLUGIN_UNKNOWN) from None

    # ---- objects --------------------------------------------------------------------------------------
    def create_provider(self, body: dict[str, Any]) -> ProviderConfig:
        inp = self._parse(ProviderConfigInput, body)
        plugin = self._plugin(inp.family_id)
        data = inp.model_dump(mode="json")
        try:
            candidate = load(ProviderConfig, {**data, "id": {"id": data["id"] or "prov:candidate", "revision": 0},
                                              "plugin_version": plugin.version})
        except ValidationError as e:
            raise _bad("ProviderConfig invalid", tuple(str(x["msg"]) for x in e.errors())) from None
        errs = plugin.validate(candidate, None, None)
        if errs:
            raise _bad("provider settings invalid for the family", errs)
        with self.store.transaction():
            return self._new_revision("provider_config", data, ProviderConfig, {"plugin_version": plugin.version})

    def create_model(self, body: dict[str, Any]) -> ModelConfig:
        inp = self._parse(ModelConfigInput, body)
        prov = self.get("provider_config", inp.provider)
        assert isinstance(prov, ProviderConfig)
        data = inp.model_dump(mode="json")
        try:
            candidate = load(ModelConfig, {**data, "id": {"id": data["id"] or "mdl:candidate", "revision": 0}})
        except ValidationError as e:
            raise _bad("ModelConfig invalid", tuple(str(x["msg"]) for x in e.errors())) from None
        errs = self._plugin(prov.family_id).validate(prov, candidate, None)
        if errs:
            raise _bad("model settings invalid for the family", errs)
        with self.store.transaction():
            return self._new_revision("model_config", data, ModelConfig, {})

    def create_parameter_set(self, body: dict[str, Any]) -> ParameterSet:
        inp = self._parse(ParameterSetInput, body)
        plugin = self._plugin(inp.family_id)
        from ..plugins import check_form
        errs = check_form(plugin.parameter_model, inp.values)
        if errs:
            raise _bad("parameter values invalid for the family", errs)
        with self.store.transaction():
            return self._new_revision("parameter_set", inp.model_dump(mode="json"), ParameterSet, {})

    def create_profile(self, body: dict[str, Any]) -> EngineProfile:
        inp = self._parse(EngineProfileInput, body)
        with self.store.transaction():
            return self._new_revision("engine_profile", inp.model_dump(mode="json"), EngineProfile, {})

    # ---- credentials ------------------------------------------------------------------------------------
    def _cred_records(self, cid: str) -> dict[int, CredentialRef]:
        out: dict[int, CredentialRef] = {}
        for e in self.store.config_entries("credential_ref"):
            if e["logical_key"].startswith(f"{cid}:v"):
                c = self._r.get(e["artifact_id"], "credential_ref")
                assert isinstance(c, CredentialRef)
                out[c.secret_version] = c  # index order: latest record per version wins
        return out

    def credentials(self) -> list[dict[str, Any]]:
        ids = sorted({e["logical_key"].rpartition(":v")[0] for e in self.store.config_entries("credential_ref")})
        return [{"id": cid, "versions": [c.model_dump(mode="json") for _, c in sorted(self._cred_records(cid).items())]}
                for cid in ids]

    def active_version(self, cid: str) -> CredentialRef | None:
        act = [c for c in self._cred_records(cid).values() if c.status is CredentialStatus.ACTIVE]
        return max(act, key=lambda c: c.secret_version) if act else None

    def _store_secret(self, cid: str, provider: str, alias: str, secret: str,
                      revoke: CredentialRef | None) -> CredentialRef:
        try:
            version = self.vault.put_pending(cid, secret)
        except VaultUnavailable as e:
            raise CiraError(ErrorCode.CREDENTIAL_INVALID, f"vault unavailable: {e}", field="F08") from None
        ref = CredentialRef(id=cid, provider=provider, alias=alias, secret_version=version,
                            status=CredentialStatus.ACTIVE, created_at=now_iso())
        try:
            with self.store.transaction():
                w = self._writer("credential_ref")
                w.put("credential_ref", ref, f"{cid}:v{version}", None)
                if revoke is not None:
                    w.put("credential_ref", revoke.model_copy(update={"status": CredentialStatus.REVOKED}),
                          f"{cid}:v{revoke.secret_version}", None)
        except BaseException:
            self.vault.discard_pending(cid, version)
            raise
        self.vault.commit(cid, version)
        if revoke is not None:
            self.vault.revoke(cid, revoke.secret_version)
        return ref

    def create_credential(self, provider: str, alias: str, secret: str) -> CredentialRef:
        if not any(x["id"] == provider for x in self.listing("provider_config")):
            raise CiraError(ErrorCode.NOT_FOUND, f"provider {provider} not found", field="F08", subjects=(provider,))
        return self._store_secret(f"cred:{uuid.uuid4().hex[:10]}", provider, alias, secret, None)

    def rotate_credential(self, cid: str, secret: str) -> CredentialRef:
        cur = self.active_version(cid)
        if cur is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"no active credential {cid}", field="F08", subjects=(cid,))
        return self._store_secret(cid, cur.provider, cur.alias, secret, cur)

    def revoke_credential(self, cid: str) -> CredentialRef:
        cur = self.active_version(cid)
        if cur is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"no active credential {cid}", field="F08", subjects=(cid,))
        rev = cur.model_copy(update={"status": CredentialStatus.REVOKED})
        with self.store.transaction():
            self._writer("credential_ref").put("credential_ref", rev, f"{cid}:v{cur.secret_version}", None)
        self.vault.revoke(cid)
        return rev

    # ---- bindings ---------------------------------------------------------------------------------------
    def _parts(self, b: BindingInput) -> tuple[ProviderConfig, ModelConfig, ParameterSet, EngineProfile]:
        prov, mdl = self.get("provider_config", b.provider), self.get("model_config", b.model)
        par, prof = self.get("parameter_set", b.parameters), self._get_profile(b.profile)
        assert isinstance(prov, ProviderConfig) and isinstance(mdl, ModelConfig) and isinstance(par, ParameterSet)
        return prov, mdl, par, prof

    def _get_profile(self, vid: VersionedId) -> EngineProfile:
        p = self.get("engine_profile", vid)
        assert isinstance(p, EngineProfile)
        return p

    def seal_binding(self, body: dict[str, Any]) -> ExecutionBinding:
        b = self._parse(BindingInput, body)
        prov, mdl, par, _ = self._parts(b)
        plugin = self._plugin(prov.family_id)
        errs = plugin.validate(prov, mdl, par)
        if errs:
            raise _bad("combination invalid", errs)
        cred_version: int | None = None
        if prov.auth_scheme != "NONE":
            if b.credential is None:
                raise _bad("this provider needs a credential", code=ErrorCode.CREDENTIAL_INVALID)
            act = self.active_version(b.credential)
            if act is None or act.provider != prov.id.id:
                raise _bad(f"credential {b.credential} is not an active credential of {prov.id.id}",
                           code=ErrorCode.CREDENTIAL_INVALID)
            cred_version = act.secret_version
        elif b.credential is not None:
            raise _bad("provider uses auth_scheme NONE; no credential expected")
        refs = {k: self.ref_of(t, v) for k, t, v in (("provider", "provider_config", b.provider),
                                                     ("model", "model_config", b.model),
                                                     ("parameters", "parameter_set", b.parameters),
                                                     ("profile", "engine_profile", b.profile))}
        sci = {k: list(scientific(r)) for k, r in refs.items()}
        h = domain_hash("binding", "1", {**sci, "plugin_family": plugin.family_id, "plugin_version": plugin.version,
                                         "transport_max_sends": 3})
        eb = ExecutionBinding(binding_hash=h, provider=refs["provider"], model=refs["model"],
                              parameters=refs["parameters"], profile=refs["profile"],
                              credential=b.credential if cred_version else None, credential_version=cred_version,
                              plugin_family=plugin.family_id, plugin_version=plugin.version)
        with self.store.transaction():
            self._writer("execution_binding").put("execution_binding", eb, f"bind:{h.split(':')[1]}", None)
        return eb

    def binding(self, binding_hash: str) -> ExecutionBinding:
        e = self.store.config_latest("execution_binding", f"bind:{binding_hash.split(':')[-1]}")
        if e is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"binding {binding_hash} not found", field="F08")
        b = self._r.get(e["artifact_id"], "execution_binding")
        assert isinstance(b, ExecutionBinding)
        return b

    def _resolve(self, ref: ContentRef) -> BaseModel:
        return self._r.get(ref.locator, ref.artifact_type)

    def compiler_view(self, b: ExecutionBinding) -> CompilerBindingView:
        mdl, par = self._resolve(b.model), self._resolve(b.parameters)
        assert isinstance(mdl, ModelConfig) and isinstance(par, ParameterSet)
        return CompilerBindingView(binding_hash=b.binding_hash, family_id=b.plugin_family, model_id=mdl.model_id,
                                   parameters=dict(par.values), profile=b.profile)

    def readiness(self, binding_hash: str) -> ReadinessReport:
        """R0–R4 for a binding without a run subject (v1.1 06.6, ADR-S1-03): R3 is subject-specific and stays
        NOT_EVALUATED; R4 holds the static part (context bound, egress). Never a send permit."""
        b = self.binding(binding_hash)
        prov, mdl, par = self._resolve(b.provider), self._resolve(b.model), self._resolve(b.parameters)
        prof = self._resolve(b.profile)
        assert isinstance(prov, ProviderConfig) and isinstance(mdl, ModelConfig) and isinstance(par, ParameterSet)
        assert isinstance(prof, EngineProfile)
        levels: list[ReadinessLevel] = []
        try:
            plugin = self.plugins.provider(b.plugin_family)
            r0 = ([] if plugin.version.split(".")[0] == b.plugin_version.split(".")[0]
                  else [f"plugin version {plugin.version} ≠ sealed {b.plugin_version}"])
        except PluginUnknown:
            plugin, r0 = None, [f"plugin {b.plugin_family} not registered"]
        levels.append(ReadinessLevel(level="R0", state=LevelState.NOT_READY if r0 else LevelState.READY,
                                     reasons=tuple(r0)))
        r1 = list(plugin.validate(prov, mdl, par)) if plugin is not None else ["plugin missing"]
        levels.append(ReadinessLevel(level="R1", state=LevelState.NOT_READY if r1 else LevelState.READY,
                                     reasons=tuple(r1)))
        if prov.auth_scheme == "NONE":
            levels.append(ReadinessLevel(level="R2", state=LevelState.READY, reasons=("no credential needed",)))
        elif not self.vault.available():
            levels.append(ReadinessLevel(level="R2", state=LevelState.UNKNOWN, reasons=("vault key not available",)))
        else:
            act = self.active_version(b.credential or "")
            ok = act is not None and act.secret_version == b.credential_version \
                and self.vault.state(act.id, act.secret_version) == "COMMITTED"
            levels.append(ReadinessLevel(level="R2", state=LevelState.READY if ok else LevelState.NOT_READY,
                                         reasons=() if ok else ("sealed credential version is not active",)))
        levels.append(ReadinessLevel(level="R3", state=LevelState.NOT_EVALUATED,
                                     reasons=("run approval is subject-specific",)))
        if any(x.state is not LevelState.READY for x in levels[:3]):
            levels.append(ReadinessLevel(level="R4", state=LevelState.UNKNOWN, reasons=("an earlier level is not ready",)))
        else:
            r4: list[str] = []
            state = LevelState.READY
            probe = ModelRequest(family_id=b.plugin_family, model_id=mdl.model_id, parameters={},
                                 messages=(MessagePart(role="system", kind="INSTRUCTION", content="x"),))
            if mdl.context_bound == "NONE":
                state, r4 = LevelState.UNKNOWN, ["CONTEXT_UNVERIFIED: model declares no context bound"]
            elif plugin is not None and plugin.count_tokens_locally(probe, mdl) is None:
                state, r4 = LevelState.UNKNOWN, ["CONTEXT_UNVERIFIED: no local token count for this model"]
            elif plugin is not None and plugin.output_bound(mdl, par) is None:
                state, r4 = LevelState.UNKNOWN, ["CONTEXT_UNVERIFIED: output bound unknown"]
            if b.plugin_family != "fake" and not allowed(prov.endpoint, self.egress):
                state = LevelState.NOT_READY  # the hard refusal is named first
                r4.insert(0, "endpoint host not in CIRA_EGRESS_ALLOWLIST")
            levels.append(ReadinessLevel(level="R4", state=state, reasons=tuple(r4)))
        return ReadinessReport(binding_hash=b.binding_hash, levels=tuple(levels))

    # ---- probe ------------------------------------------------------------------------------------------
    def probe(self, provider_id: str, revision: int | None, credential: str | None) -> ProbeResult:
        revs = [x for x in self.listing("provider_config") if x["id"] == provider_id]
        if not revs:
            raise CiraError(ErrorCode.NOT_FOUND, f"provider {provider_id} not found", field="F08")
        rev = revision if revision is not None else revs[0]["revisions"][-1]
        prov = self.get("provider_config", VersionedId(id=provider_id, revision=rev))
        assert isinstance(prov, ProviderConfig)
        plugin = self._plugin(prov.family_id)
        if prov.family_id != "fake" and not allowed(prov.endpoint, self.egress):
            return ProbeResult(state=LevelState.NOT_READY, reasons=("endpoint host not in CIRA_EGRESS_ALLOWLIST",))
        secret = None
        if prov.auth_scheme != "NONE":
            act = self.active_version(credential or "")
            if act is None or act.provider != provider_id:
                return ProbeResult(state=LevelState.NOT_READY, reasons=("no active credential for this provider",))
            try:
                secret = self.vault.get(act.id, act.secret_version)
            except (KeyError, VaultUnavailable):
                return ProbeResult(state=LevelState.UNKNOWN, reasons=("vault unavailable",))
        return plugin.probe(prov, secret, 10.0)  # type: ignore[no-any-return]
