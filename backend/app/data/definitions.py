"""Definition library (S₁.1 v1.1 09.6, 09.7): versioned S₀ definitions written by their native fields, with
revision records, validation reports, freeze/retire and closed, frozen dataset snapshots.

F10 never writes a native type itself: each native artifact is written with the FieldWriter of its own field
(F01 topology, F02 governance, F03 scenario/annotations, F04 observation config/target, F06 weights) in the same
store transaction as the `definition_revision` record.
"""

from __future__ import annotations


from typing import Any, Literal

from pydantic import BaseModel, ValidationError

from ..contracts.common import FieldId, load, make_ref
from ..contracts.data import (DEPENDS_ON, NATIVE, ORDER, REF_FIELDS, CompatibilityResult, DatasetSnapshot,
                              DatasetUseView, DefinitionKind, DefinitionRevision, DefinitionSet, RuleResult,
                              SnapshotInput, ValidationReport)
from ..contracts.f01 import TopologyDefinition
from ..contracts.f02 import GovernanceDefinition
from ..contracts.f03 import ConsistencyAnnotationSet, ScenarioDefinition
from ..contracts.f04_public import TargetDefinition
from ..contracts.f04_record import ObservationConfig
from ..contracts.f06 import WeightSet
from ..contracts.registry import ARTIFACT_TYPES
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, DatasetOrigin, VersionedId, scientific
from ..core.canon_s1 import domain_hash
from ..core.errors import CiraError, ErrorCode
from ..emulator import validate_scenario
from ..governance import validate_governance
from ..metrics.weights import validate_weights
from ..observation import observable_rules, observable_topology, validate_config, validate_target
from ..store import ArtifactStore, FieldReader, FieldWriter
from ..topology import seal
from .rules import data_rules

K = DefinitionKind
VALIDATOR_VERSIONS = (("s0", "1.0.2"), ("data_rules", "1.0.0"), ("weights", "1.0.0"))


def _kkey(kind: DefinitionKind) -> str:
    return kind.value.lower()


def _bad(code: ErrorCode, msg: str, problems: tuple[str, ...] = ()) -> CiraError:
    return CiraError(code, msg, field="F10", details=tuple(("definition", p) for p in problems[:50]))


class DefinitionService:
    def __init__(self, store: ArtifactStore, clock: Any) -> None:
        self.store = store
        self.now = clock
        self._r = FieldReader(store, FieldId.F10)

    # ---- addressing ----------------------------------------------------------------------------------
    @staticmethod
    def library_id(kind: DefinitionKind, payload: dict[str, Any], library_id: str | None) -> str:
        id_field = NATIVE[kind][2]
        if id_field is None:
            if library_id:
                return library_id
            ref = payload.get("scenario_ref") or {}
            return "ann:" + str(ref.get("artifact_id", "x")).split(":")[-1][:16]
        return str(payload[id_field])

    def _defrev_key(self, kind: DefinitionKind, lid: str, rev: int) -> str:
        return f"defrev:{_kkey(kind)}:{lid}:r{rev}"

    def _native_key(self, kind: DefinitionKind, lid: str, rev: int) -> str:
        return f"lib:{_kkey(kind)}:{lid}:r{rev}"

    def revisions(self, kind: DefinitionKind, lid: str) -> dict[int, DefinitionRevision]:
        pre = f"defrev:{_kkey(kind)}:{lid}:r"
        out: dict[int, DefinitionRevision] = {}
        for e in self.store.config_entries("definition_revision"):
            if e["logical_key"].startswith(pre):
                d = self._r.get(e["artifact_id"], "definition_revision")
                assert isinstance(d, DefinitionRevision)
                out[d.id.revision] = d  # latest record per revision wins (status changes)
        return out

    def revision(self, kind: DefinitionKind, vid: VersionedId) -> DefinitionRevision:
        d = self.revisions(kind, vid.id).get(vid.revision)
        if d is None:
            raise _bad(ErrorCode.NOT_FOUND, f"{kind.value} {vid.id} r{vid.revision} not found")
        return d

    def native(self, kind: DefinitionKind, d: DefinitionRevision) -> BaseModel:
        return self._r.get(d.native_ref.locator, NATIVE[kind][0])

    def _ref(self, t: str, env: Any) -> ContentRef:
        return ContentRef(artifact_type=t, schema_version=schema_version_of(t), content_hash=env.content_hash,
                          locator=env.artifact_id)

    def find_by_native(self, kind: DefinitionKind, content_hash: str) -> DefinitionRevision | None:
        for e in self.store.config_entries("definition_revision"):
            if e["logical_key"].startswith(f"defrev:{_kkey(kind)}:"):
                d = self._r.get(e["artifact_id"], "definition_revision")
                assert isinstance(d, DefinitionRevision)
                if d.native_ref.content_hash == content_hash:
                    return self.revisions(kind, d.id.id)[d.id.revision]
        return None

    # ---- create ---------------------------------------------------------------------------------------
    def create(self, kind: DefinitionKind, payload: dict[str, Any], origin: DatasetOrigin, derivation: str,
               derived_from: ContentRef | None = None, library_id: str | None = None) -> DefinitionRevision:
        t, field, _ = NATIVE[kind]
        try:
            model = load(ARTIFACT_TYPES[t], payload)
        except ValidationError as e:
            raise _bad(ErrorCode.DEFINITION_INVALID, f"{kind.value} does not match the S₀ contract",
                       tuple(f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors())) from None
        pj = model.model_dump(mode="json")
        lid = self.library_id(kind, pj, library_id)
        existing = self.revisions(kind, lid)
        content_hash = make_ref(t, model).content_hash
        if existing:
            last = existing[max(existing)]
            if last.native_ref.content_hash == content_hash:
                return last  # identical content ⇒ no new revision
        for base_kind, binding in DEPENDS_ON[kind]:  # origin is inherited along content references
            if binding == "REF":
                ref = pj.get(REF_FIELDS[kind][base_kind]) or {}
                base = self.find_by_native(base_kind, ref.get("content_hash", ""))
                if base is not None and base.origin is DatasetOrigin.CUSTOMER:
                    origin = DatasetOrigin.CUSTOMER
        rev = len(existing)
        with self.store.transaction():
            env = FieldWriter(self.store, FieldId(field), None, f"cira.data.library/{field}", "1.0.0").put(
                t, model, self._native_key(kind, lid, rev), None)
            d = DefinitionRevision(kind=kind, id=VersionedId(id=lid, revision=rev),
                                   parent_revision=(max(existing) if existing else None),
                                   native_ref=self._ref(t, env), origin=origin, derivation=derivation,  # type: ignore[arg-type]
                                   derived_from=derived_from, status="DRAFT")
            self._write(d)
        return d

    def _write(self, d: DefinitionRevision) -> None:
        FieldWriter(self.store, FieldId.F10, None, "cira.data.library", "1.0.0").put(
            "definition_revision", d, self._defrev_key(d.kind, d.id.id, d.id.revision), None)

    # ---- validate -------------------------------------------------------------------------------------
    def _base_models(self, kind: DefinitionKind, model: BaseModel, given: dict[DefinitionKind, VersionedId]
                     ) -> tuple[dict[DefinitionKind, BaseModel], list[CompatibilityResult], list[str]]:
        bases: dict[DefinitionKind, BaseModel] = {}
        compat: list[CompatibilityResult] = []
        missing: list[str] = []
        pj = model.model_dump(mode="json")
        for base_kind, binding in DEPENDS_ON[kind]:
            bt = NATIVE[base_kind][0]
            if binding == "REF":
                ref = pj[REF_FIELDS[kind][base_kind]]
                d = self.find_by_native(base_kind, ref["content_hash"])
                if base_kind in given and d is not None and given[base_kind] != d.id:
                    missing.append(f"{base_kind.value}: given base {given[base_kind].id} r{given[base_kind].revision}"
                                   f" is not the referenced one")
                if d is None:
                    compat.append(CompatibilityResult(
                        base=ContentRef(artifact_type=bt, schema_version=schema_version_of(bt),
                                        content_hash=ref["content_hash"], locator=ref["artifact_id"]),
                        base_kind=base_kind, binding="REF", result="UNVERIFIED",
                        violations=("referenced definition is not in the library",)))
                    missing.append(f"{base_kind.value}: referenced definition not in the library")
                    continue
                bases[base_kind] = self.native(base_kind, d)
                compat.append(CompatibilityResult(base=d.native_ref, base_kind=base_kind, binding="REF",
                                                  result="COMPATIBLE"))
            else:
                if base_kind not in given:
                    missing.append(f"{base_kind.value}: base required for validation")
                    continue
                d = self.revision(base_kind, given[base_kind])
                bases[base_kind] = self.native(base_kind, d)
                compat.append(CompatibilityResult(base=d.native_ref, base_kind=base_kind, binding="VAL",
                                                  result="UNVERIFIED"))
        # REF kinds that depend on REF bases transitively need their bases' bases (scenario → topology/governance)
        return bases, compat, missing

    def _s0(self, kind: DefinitionKind, model: BaseModel, bases: dict[DefinitionKind, BaseModel]
            ) -> tuple[list[RuleResult], Any]:
        weight = None
        try:
            if kind is K.TOPOLOGY:
                assert isinstance(model, TopologyDefinition)
                seal(model)
            elif kind is K.GOVERNANCE:
                assert isinstance(model, GovernanceDefinition)
                validate_governance(model, bases[K.TOPOLOGY])  # type: ignore[arg-type]
            elif kind is K.SCENARIO:
                assert isinstance(model, ScenarioDefinition)
                validate_scenario(model, seal(bases[K.TOPOLOGY]), bases[K.GOVERNANCE])  # type: ignore[arg-type]
            elif kind is K.ANNOTATIONS:
                assert isinstance(model, ConsistencyAnnotationSet)
                self._annotations(model, bases[K.SCENARIO])  # type: ignore[arg-type]
            elif kind is K.OBSERVATION_CONFIG:
                assert isinstance(model, ObservationConfig)
                validate_config(model, seal(bases[K.TOPOLOGY]), bases[K.GOVERNANCE])  # type: ignore[arg-type]
            elif kind is K.TARGET:
                assert isinstance(model, TargetDefinition)
                cfg, it = bases[K.OBSERVATION_CONFIG], seal(bases[K.TOPOLOGY])  # type: ignore[arg-type]
                validate_target(model, observable_topology(cfg, it), observable_rules(cfg, bases[K.GOVERNANCE]))  # type: ignore[arg-type]
            elif kind is K.WEIGHT_SET:
                assert isinstance(model, WeightSet)
                weight = validate_weights(seal(bases[K.TOPOLOGY]), model)  # type: ignore[arg-type]
                if weight.structure == "INVALID" or weight.mass == "ZERO":
                    return [RuleResult(rule_id="S0:weights", result="FAIL",
                                       evidence="; ".join(weight.problems) or "applicable weight mass is zero")], weight
        except CiraError as e:
            return [RuleResult(rule_id=f"S0:{kind.value.lower()}", result="FAIL", evidence=e.message[:2000])], weight
        return [RuleResult(rule_id=f"S0:{kind.value.lower()}", result="PASS")], weight

    def _annotations(self, a: ConsistencyAnnotationSet, scn: ScenarioDefinition) -> None:
        topo = self.find_by_native(K.TOPOLOGY, scn.topology_ref.content_hash)
        gov = self.find_by_native(K.GOVERNANCE, scn.governance_ref.content_hash)
        if topo is None or gov is None:
            raise CiraError(ErrorCode.DEFINITION_INCOMPATIBLE, "scenario bases are not in the library", field="F10")
        t = self.native(K.TOPOLOGY, topo)
        g = self.native(K.GOVERNANCE, gov)
        assert isinstance(t, TopologyDefinition) and isinstance(g, GovernanceDefinition)
        rules = {r.rule_id for r in g.rules}
        ids = {n.node_id for n in t.nodes} | {x.attribute_id for n in t.nodes for x in n.attributes} | \
            {r.relation_id for r in t.relations} | rules
        issues = [f"{c.case_id}: unknown subject {s}" for c in a.cases for s in c.subject_refs if s not in ids]
        issues += [f"{c.case_id}: unknown rule {c.rule_ref}" for c in a.cases if c.rule_ref and c.rule_ref not in rules]
        if issues:
            raise CiraError(ErrorCode.DEFINITION_INVALID, "; ".join(issues), field="F10")

    def validate(self, kind: DefinitionKind, vid: VersionedId, given: dict[DefinitionKind, VersionedId]
                 ) -> tuple[DefinitionRevision, ValidationReport]:
        d = self.revision(kind, vid)
        if d.status in ("FROZEN", "RETIRED"):
            raise _bad(ErrorCode.CONFLICT, f"{kind.value} {vid.id} r{vid.revision} is {d.status}; create a new revision")
        model = self.native(kind, d)
        bases, compat, missing = self._base_models(kind, model, given)
        s0: list[RuleResult]
        weight = None
        if missing:
            s0 = [RuleResult(rule_id="bases", result="FAIL", evidence="; ".join(missing))]
        else:
            s0, weight = self._s0(kind, model, bases)
            ok = all(r.result == "PASS" for r in s0)
            compat = [c.model_copy(update={"result": "COMPATIBLE" if ok else "INCOMPATIBLE",
                                           "violations": () if ok else tuple(r.evidence for r in s0)})
                      if c.binding == "VAL" else c for c in compat]
        dr = list(data_rules(kind, model.model_dump(mode="json"), d.derivation == "FROM_MAPPING"))
        if weight is not None:
            dr = [r if r.rule_id != "DR-06" else RuleResult(
                rule_id="DR-06", result="PASS" if weight.structure == "VALID" and weight.mass != "ZERO" else "FAIL",
                evidence="; ".join(weight.problems)) for r in dr]
        results = s0 + dr
        status = "INVALID" if any(r.result == "FAIL" for r in results) else \
            "REVIEW" if any(r.result == "REVIEW" for r in results) else "VALID"
        rep = ValidationReport(subject=d.native_ref, kind=kind, validator_versions=VALIDATOR_VERSIONS,
                               s0_results=tuple(s0), data_results=tuple(dr), compatibility=tuple(compat),
                               weight_validation=weight, status=status)  # type: ignore[arg-type]
        with self.store.transaction():
            env = FieldWriter(self.store, FieldId.F10, None, "cira.data.validation", "1.0.0").put(
                "validation_report", rep, f"vrep:{d.native_ref.content_hash.split(':')[1]}:{len(self._reports(d))}",
                None)
            nd = d.model_copy(update={"status": status, "bases": tuple(compat),
                                      "validation": self._ref("validation_report", env)})
            self._write(nd)
        return nd, rep

    def _reports(self, d: DefinitionRevision) -> list[dict[str, Any]]:
        pre = f"vrep:{d.native_ref.content_hash.split(':')[1]}:"
        return [e for e in self.store.config_entries("validation_report") if e["logical_key"].startswith(pre)]

    def report(self, d: DefinitionRevision) -> ValidationReport | None:
        if d.validation is None:
            return None
        r = self._r.get(d.validation.locator, "validation_report")
        assert isinstance(r, ValidationReport)
        return r

    # ---- freeze / retire ------------------------------------------------------------------------------
    def freeze(self, kind: DefinitionKind, vid: VersionedId, note: str | None) -> DefinitionRevision:
        d = self.revision(kind, vid)
        if d.status == "FROZEN":
            return d
        if d.status not in ("VALID", "REVIEW"):
            raise _bad(ErrorCode.DEFINITION_INVALID, f"only VALID or REVIEW revisions can be frozen (is {d.status})")
        if d.status == "REVIEW" and not note:
            raise _bad(ErrorCode.DEFINITION_INVALID, "freezing a REVIEW revision needs an owner note")
        if any(c.result != "COMPATIBLE" for c in d.bases):
            raise _bad(ErrorCode.DEFINITION_INCOMPATIBLE, "bases are not compatible")
        nd = d.model_copy(update={"status": "FROZEN", "frozen_at": self.now(), "frozen_note": note})
        with self.store.transaction():
            self._write(nd)
        return nd

    def retire(self, kind: DefinitionKind, vid: VersionedId) -> DefinitionRevision:
        d = self.revision(kind, vid)
        nd = d.model_copy(update={"status": "RETIRED"})
        with self.store.transaction():
            self._write(nd)
        return nd

    def effective_status(self, d: DefinitionRevision) -> str:
        """STALE_BASE is derived on read: a FROZEN revision whose base is RETIRED (v1.1 09.6)."""
        if d.status != "FROZEN":
            return d.status
        for c in d.bases:
            b = self.find_by_native(c.base_kind, c.base.content_hash)
            if b is not None and b.status == "RETIRED":
                return "STALE_BASE"
        return d.status

    def dependents(self, kind: DefinitionKind, vid: VersionedId) -> list[DefinitionRevision]:
        d = self.revision(kind, vid)
        out = []
        for e in self.store.config_entries("definition_revision"):
            x = self._r.get(e["artifact_id"], "definition_revision")
            assert isinstance(x, DefinitionRevision)
            if any(c.base.content_hash == d.native_ref.content_hash for c in x.bases):
                out.append(self.revisions(x.kind, x.id.id)[x.id.revision])
        uniq = {(x.kind, x.id.id, x.id.revision): x for x in out}
        return [uniq[k] for k in sorted(uniq, key=lambda k: (k[0].value, k[1], k[2]))]

    def listing(self) -> list[dict[str, Any]]:
        seen: dict[tuple[str, str], DefinitionKind] = {}
        for e in self.store.config_entries("definition_revision"):
            _, kk, rest = e["logical_key"].split(":", 2)
            lid = rest.rpartition(":r")[0]
            seen[(kk, lid)] = DefinitionKind(kk.upper())
        out = []
        for (kk, lid), kind in sorted(seen.items()):
            revs = self.revisions(kind, lid)
            out.append({"kind": kind.value, "id": lid, "revisions": [
                {"revision": r, "status": self.effective_status(d), "origin": d.origin.value,
                 "derivation": d.derivation, "native_ref": d.native_ref.model_dump(mode="json")}
                for r, d in sorted(revs.items())]})
        return out

    # ---- sets and snapshots ---------------------------------------------------------------------------
    def resolve_set(self, defs: dict[DefinitionKind, VersionedId]) -> DefinitionSet:
        need = [k for k in ORDER if k is not K.ANNOTATIONS]
        missing = [k.value for k in need if k not in defs]
        if missing:
            raise _bad(ErrorCode.PLAN_INVALID, f"definition set incomplete: {missing}")
        revs = {k: self.revision(k, v) for k, v in defs.items()}
        problems: list[str] = []
        stale = False
        for k, d in revs.items():
            st = self.effective_status(d)
            if st == "STALE_BASE" or d.status == "RETIRED":
                stale = True
                problems.append(f"{k.value}: {st if st == 'STALE_BASE' else 'RETIRED'}")
            elif d.status != "FROZEN":
                problems.append(f"{k.value}: not FROZEN ({d.status})")
        for k, d in revs.items():  # closure: every base of every element is exactly the chosen element of that kind
            for c in d.bases:
                chosen = revs.get(c.base_kind)
                if chosen is None or chosen.native_ref.content_hash != c.base.content_hash:
                    problems.append(f"{k.value} is bound to a different {c.base_kind.value} than the chosen one")
            for base_kind, _ in DEPENDS_ON[k]:
                if base_kind in revs and not any(c.base_kind is base_kind for c in d.bases):
                    problems.append(f"{k.value}: not validated against {base_kind.value}")
        closure: Literal["CLOSED", "OPEN_DEPENDENCY", "STALE"] = \
            "STALE" if stale else ("OPEN_DEPENDENCY" if problems else "CLOSED")
        origin = DatasetOrigin.CUSTOMER if any(d.origin is DatasetOrigin.CUSTOMER for d in revs.values()) \
            else DatasetOrigin.SYNTHETIC
        refs = {_kkey(k): revs[k].native_ref for k in revs}
        set_hash = domain_hash("definition_set", "1", {k: list(scientific(r)) for k, r in sorted(refs.items())})
        return DefinitionSet(topology=refs["topology"], governance=refs["governance"], scenario=refs["scenario"],
                             observation_config=refs["observation_config"], target=refs["target"],
                             weight_set=refs["weight_set"], annotations=refs.get("annotations"),
                             revisions=tuple((k, revs[k].id) for k in ORDER if k in revs), closure=closure,
                             problems=tuple(problems), origin=origin, set_hash=set_hash)

    def snapshot(self, inp: SnapshotInput, sources: list[ContentRef], mappings: list[ContentRef],
                 fixture_basis: tuple[str, ...] | None) -> DatasetSnapshot:
        s = self.resolve_set(dict(inp.definitions))
        if s.closure != "CLOSED":
            raise _bad(ErrorCode.DEFINITION_NOT_FROZEN, f"snapshot needs a CLOSED set of FROZEN definitions "
                                                        f"(closure {s.closure})", s.problems)
        h = domain_hash("dataset_snapshot", "1", {"set": s.set_hash, "sources": [list(scientific(x)) for x in sources],
                                                  "mappings": [list(scientific(x)) for x in mappings]})
        snap = DatasetSnapshot(snapshot_hash=h, label=inp.label, definitions=s, sources=tuple(sources),
                               mappings=tuple(mappings), fixture_basis=fixture_basis,
                               baseline_pin="main@42f352f" if fixture_basis else None, created_at=self.now())
        existing = self.store.config_latest("dataset_snapshot", f"snap:{h.split(':')[1]}")
        if existing is not None:
            old = self._r.get(existing["artifact_id"], "dataset_snapshot")
            assert isinstance(old, DatasetSnapshot)
            return old
        with self.store.transaction():
            FieldWriter(self.store, FieldId.F10, None, "cira.data.snapshot", "1.0.0").put(
                "dataset_snapshot", snap, f"snap:{h.split(':')[1]}", None)
        return snap

    def get_snapshot(self, snapshot_hash: str) -> DatasetSnapshot:
        e = self.store.config_latest("dataset_snapshot", f"snap:{snapshot_hash.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"snapshot {snapshot_hash} not found")
        s = self._r.get(e["artifact_id"], "dataset_snapshot")
        assert isinstance(s, DatasetSnapshot)
        return s

    def use_view(self, snapshot_hash: str) -> DatasetUseView:
        """T36: origin and current status for F08 (checked before every send, v1.1 08.3)."""
        s = self.get_snapshot(snapshot_hash)
        ok = all(self.effective_status(self.revision(k, v)) == "FROZEN" for k, v in s.definitions.revisions)
        return DatasetUseView(snapshot_hash=s.snapshot_hash, origin=s.definitions.origin, definition_status_ok=ok)

    def models_of(self, defs: dict[DefinitionKind, VersionedId]) -> dict[DefinitionKind, BaseModel]:
        return {k: self.native(k, self.revision(k, v)) for k, v in defs.items()}


