"""F10 data service (S₁.1 v1.1 09.1–09.3, 09.9): sources, mapping specifications, mapping preview and intake.
Definitions, validation, snapshots: `definitions.DefinitionService`."""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import uuid
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from ..contracts.common import ErrorCodeC, ErrorRecord, FieldId, RecoveryAction, load
from ..contracts.data import (ORDER, DefinitionKind, DefinitionRevision, IntakeEvent, MappingResult, MappingSpec,
                              MappingSpecInput, ParseLimits, SourceInput, SourceSnapshot)
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, VersionedId
from ..core.errors import CiraError, ErrorCode
from ..plugins import ParseError, PluginRegistry, PluginUnknown, check_form
from ..store import ArtifactStore, FieldReader, FieldWriter
from .definitions import DefinitionService
from .mapping import KIND_KEY, apply_mapping
from .paths import PathError, tokens

W_PRODUCER = "cira.data"


def _bad(code: ErrorCode, msg: str, problems: tuple[str, ...] = ()) -> CiraError:
    return CiraError(code, msg, field="F10", details=tuple(("data", p) for p in problems[:50]))


class DataService:
    def __init__(self, store: ArtifactStore, plugins: PluginRegistry, definitions: DefinitionService,
                 clock: Callable[[], str], pseudonym: Callable[[str, str], str] | None,
                 source_max_bytes: int = 10 * 1024 * 1024) -> None:
        self.store, self.plugins, self.defs, self.now = store, plugins, definitions, clock
        self.pseudonym = pseudonym
        self.limits = ParseLimits(max_bytes=source_max_bytes)
        self._r = FieldReader(store, FieldId.F10)
        self._w = FieldWriter(store, FieldId.F10, None, W_PRODUCER, "1.0.0")

    @staticmethod
    def _ref(t: str, entry: dict[str, Any]) -> ContentRef:
        return ContentRef(artifact_type=t, schema_version=schema_version_of(t), content_hash=entry["content_hash"],
                          locator=entry["artifact_id"])

    # ---- sources --------------------------------------------------------------------------------------
    def create_source(self, inp: SourceInput) -> dict[str, Any]:
        try:
            body = base64.b64decode(inp.body_b64, validate=True)
        except (binascii.Error, ValueError):
            raise _bad(ErrorCode.SCHEMA_VIOLATION, "body_b64 is not valid base64") from None
        if len(body) > self.limits.max_bytes:
            raise _bad(ErrorCode.PREVIEW_LIMIT_EXCEEDED, f"source larger than {self.limits.max_bytes} bytes")
        try:
            parser = self.plugins.parser(inp.format)
            parser.parse(body, self.limits)
        except PluginUnknown as e:
            raise _bad(ErrorCode.PLUGIN_UNKNOWN, str(e)) from None
        except ParseError as e:
            raise _bad(ErrorCode.MAPPING_INVALID, f"source cannot be parsed: {e}") from None
        bh = "sha256:" + hashlib.sha256(body).hexdigest()
        key = f"srcsnap:{bh.split(':')[1]}"
        existing = self.store.config_latest("source_snapshot", key)
        if existing is None:
            src = SourceSnapshot(format=inp.format, size_bytes=len(body), body_sha256=bh,
                                 body_b64=base64.b64encode(body).decode("ascii"), label=inp.label, origin=inp.origin,
                                 uploaded_at=self.now())
            with self.store.transaction():
                self._w.put("source_snapshot", src, key, None)
            existing = self.store.config_latest("source_snapshot", key)
        assert existing is not None
        s = self.source(bh)
        return {"source": bh, "ref": self._ref("source_snapshot", existing).model_dump(mode="json"),
                "format": s.format, "size_bytes": s.size_bytes, "origin": s.origin.value, "label": s.label}

    def source(self, body_sha256: str) -> SourceSnapshot:
        e = self.store.config_latest("source_snapshot", f"srcsnap:{body_sha256.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"source {body_sha256} not found")
        s = self._r.get(e["artifact_id"], "source_snapshot")
        assert isinstance(s, SourceSnapshot)
        return s

    def source_ref(self, body_sha256: str) -> ContentRef:
        e = self.store.config_latest("source_snapshot", f"srcsnap:{body_sha256.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"source {body_sha256} not found")
        return self._ref("source_snapshot", e)

    def parsed(self, body_sha256: str) -> tuple[SourceSnapshot, Any]:
        s = self.source(body_sha256)
        try:
            return s, self.plugins.parser(s.format).parse(base64.b64decode(s.body_b64), self.limits)
        except ParseError as e:
            raise _bad(ErrorCode.MAPPING_INVALID, f"source cannot be parsed: {e}") from None

    # ---- mappings -------------------------------------------------------------------------------------
    def _check_spec(self, spec: MappingSpecInput) -> tuple[str, ...]:
        problems: list[str] = []
        try:
            self.plugins.parser(spec.source_format)
        except PluginUnknown as e:
            problems.append(str(e))

        def rule(fr: Any, where: str) -> None:
            if fr.source_path is not None:
                try:
                    tokens(fr.source_path) if fr.source_path[0] in "$@" else problems.append(
                        f"{where}: path must start with $ or @")
                except PathError as e:
                    problems.append(f"{where}: {e}")
            try:
                t = self.plugins.transform(fr.transform)
                problems.extend(f"{where}.args: {p}" for p in check_form(t.args_model, fr.args))
            except PluginUnknown as e:
                problems.append(f"{where}: {e}")

        def coll(cr: Any, where: str) -> None:
            try:
                tokens(cr.source_iterator)
            except PathError as e:
                problems.append(f"{where}: {e}")
            rule(cr.key_rule, f"{where}.key_rule")
            for i, fr in enumerate(cr.fields):
                rule(fr, f"{where}.fields[{i}]")
            for i, ch in enumerate(cr.children):
                coll(ch, f"{where}.children[{i}]")
        for i, fr in enumerate(spec.scalars):
            rule(fr, f"scalars[{i}]")
        for i, cr in enumerate(spec.collections):
            coll(cr, f"collections[{i}]")
        heads = {KIND_KEY[DefinitionKind(t)] for t in spec.targets}
        for p in [fr.target_path for fr in spec.scalars] + [cr.target_collection for cr in spec.collections]:
            if p.split(".")[0] not in heads:
                problems.append(f"target {p!r} outside the declared targets")
        return tuple(problems)

    def create_mapping(self, body: dict[str, Any]) -> MappingSpec:
        try:
            inp = MappingSpecInput.model_validate_json(json.dumps(body, ensure_ascii=False))
        except ValidationError as e:
            raise _bad(ErrorCode.MAPPING_INVALID, "mapping specification invalid",
                       tuple(f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors())) from None
        problems = self._check_spec(inp)
        if problems:
            raise _bad(ErrorCode.MAPPING_INVALID, "mapping specification invalid", problems)
        data = inp.model_dump(mode="json")
        mid = data.pop("id") or f"map:{uuid.uuid4().hex[:10]}"
        existing = [e for e in self.store.config_entries("mapping_spec") if e["logical_key"].startswith(f"{mid}:r")]
        if existing:
            last = self._r.get(existing[-1]["artifact_id"], "mapping_spec")
            assert isinstance(last, MappingSpec)
            if {**last.model_dump(mode="json"), "id": None} == {**data, "id": None}:
                return last
        spec = load(MappingSpec, {**data, "id": {"id": mid, "revision": len(existing)}})
        with self.store.transaction():
            self._w.put("mapping_spec", spec, f"{mid}:r{len(existing)}", None)
        return spec

    def mapping(self, vid: VersionedId) -> tuple[MappingSpec, ContentRef]:
        e = self.store.config_latest("mapping_spec", f"{vid.id}:r{vid.revision}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"mapping {vid.id} r{vid.revision} not found")
        m = self._r.get(e["artifact_id"], "mapping_spec")
        assert isinstance(m, MappingSpec)
        return m, self._ref("mapping_spec", e)

    def mappings(self) -> list[dict[str, Any]]:
        out: dict[str, list[tuple[int, dict[str, Any]]]] = {}
        for e in self.store.config_entries("mapping_spec"):
            mid, _, r = e["logical_key"].rpartition(":r")
            out.setdefault(mid, []).append((int(r), e))
        return [{"id": mid, "revisions": [r for r, _ in sorted(v)],
                 "latest": self._r.get(sorted(v)[-1][1]["artifact_id"], "mapping_spec").model_dump(mode="json")}
                for mid, v in sorted(out.items())]

    def latest_revision(self, mid: str) -> int:
        revs = [int(e["logical_key"].rpartition(":r")[2]) for e in self.store.config_entries("mapping_spec")
                if e["logical_key"].startswith(f"{mid}:r")]
        if not revs:
            raise _bad(ErrorCode.NOT_FOUND, f"mapping {mid} not found")
        return max(revs)

    def preview(self, mid: str, revision: int | None, source: str, sample: int) -> MappingResult:
        spec, _ = self.mapping(VersionedId(id=mid, revision=revision if revision is not None
                                           else self.latest_revision(mid)))
        _, tree = self.parsed(source)
        return apply_mapping(tree, spec, self.plugins, self.pseudonym, sample=sample)

    # ---- intake ---------------------------------------------------------------------------------------
    def intake_events(self, intake_id: str) -> list[IntakeEvent]:
        out = []
        for e in self.store.config_entries("intake_event"):
            if e["logical_key"].startswith(f"{intake_id}:"):
                x = self._r.get(e["artifact_id"], "intake_event")
                assert isinstance(x, IntakeEvent)
                out.append(x)
        return sorted(out, key=lambda x: x.seq)

    def _event(self, intake_id: str, status: str, **kw: Any) -> IntakeEvent:
        seq = len(self.intake_events(intake_id))
        ev = IntakeEvent(intake_id=intake_id, seq=seq, status=status, at=self.now(), **kw)  # type: ignore[arg-type]
        with self.store.transaction():
            self._w.put("intake_event", ev, f"{intake_id}:{seq}", None)
        return ev

    def new_intake(self, source: str, mapping: VersionedId) -> str:
        self.source(source)
        self.mapping(mapping)
        iid = f"intake:{uuid.uuid4().hex[:12]}"
        self._event(iid, "CREATED")
        return iid

    def run_intake(self, intake_id: str, source: str, mapping: VersionedId) -> IntakeEvent:
        """UPLOADED → PARSED → MAPPED → DEFINITIONS_CREATED → VALIDATED, or FAILED with errors (v1.1 09.9)."""
        sref = self.source_ref(source)
        spec, mref = self.mapping(mapping)
        self._event(intake_id, "UPLOADED", source=sref, mapping=mref)
        try:
            src, tree = self.parsed(source)
        except CiraError as e:
            return self._fail(intake_id, sref, mref, e.message)
        self._event(intake_id, "PARSED", source=sref, mapping=mref)
        res = apply_mapping(tree, spec, self.plugins, self.pseudonym)
        self._event(intake_id, "MAPPED", source=sref, mapping=mref, dispositions=res.dispositions[:5000])
        if res.errors:
            return self._event(intake_id, "FAILED", source=sref, mapping=mref, errors=res.errors[:200],
                               dispositions=res.dispositions[:5000])
        created: dict[DefinitionKind, DefinitionRevision] = {}
        try:
            for kind in ORDER:
                key = KIND_KEY[kind]
                if key in res.canonical:
                    created[kind] = self.defs.create(kind, res.canonical[key], src.origin, "FROM_MAPPING",
                                                     derived_from=sref)
        except CiraError as e:
            return self._fail(intake_id, sref, mref, e.message)
        refs = tuple(d.native_ref for d in created.values())
        self._event(intake_id, "DEFINITIONS_CREATED", source=sref, mapping=mref, result_definitions=refs)
        for kind, d in created.items():  # validate against the definitions of the same intake where needed
            if d.status in ("FROZEN", "RETIRED"):
                continue
            given = {k: created[k].id for k in created if k is not kind}
            try:
                self.defs.validate(kind, d.id, given)
            except CiraError:
                pass
        return self._event(intake_id, "VALIDATED", source=sref, mapping=mref, result_definitions=refs)

    def _fail(self, intake_id: str, sref: ContentRef, mref: ContentRef, msg: str) -> IntakeEvent:
        err = ErrorRecord(code=ErrorCodeC.MAPPING_INVALID, field=FieldId.F10, message=msg[:1000],
                          recovery=RecoveryAction.REVISE_MAPPING)
        return self._event(intake_id, "FAILED", source=sref, mapping=mref, errors=(err,))


