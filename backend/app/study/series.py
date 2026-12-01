"""Series of experiments (S₁.1 v1.1 10.2–10.4). Writer F09.

A series revision fixes a base configuration and up to four axes. Cells are the cartesian product of the axis values;
every cell is an experiment configuration (derived from the base, stored, content-addressed). For every axis and
every fixed combination of the other coordinates there is one group; a group holds at most 8 cells (≤ 28 pairs).
`cell_plan_hash` covers the ordered cells; a new revision is a new plan and needs a new approval.
"""

from __future__ import annotations

import itertools
import json
import uuid
from typing import Any

from pydantic import ValidationError

from ..contracts.ai import ExecutionBinding, ParameterSet
from ..contracts.common import FieldId
from ..contracts.data import DefinitionKind as K
from ..contracts.experiment import (MAX_CELLS, MAX_CELLS_PER_GROUP, Axis, CellGroup, CellPlan, CellPlanEntry,
                                    CellState, ExperimentConfig, SeriesCellEvent, SeriesDefinition, SeriesInput)
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, VersionedId
from ..contracts.status import aggregate_terminal
from ..contracts.common import ExecutionStatus
from ..core.canon_s1 import domain_hash
from ..core.errors import CiraError, ErrorCode
from ..core.hashing import sha256_hex
from ..store import ArtifactStore, FieldReader, FieldWriter
from .config import ConfigService

TERMINAL_CELL = frozenset({"COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED"})


def _bad(code: ErrorCode, msg: str, problems: tuple[str, ...] = ()) -> CiraError:
    return CiraError(code, msg, field="F09", details=tuple(("series", p) for p in problems[:50]))


def coord_text(axis: Axis, v: Any) -> str:
    if axis is Axis.REPLICATE:
        return f"r{v}"
    if axis is Axis.THETA:
        return f"{v['id']}:r{v['revision']}" if isinstance(v, dict) else f"{v.id}:r{v.revision}"
    return str(v)


class SeriesService:
    def __init__(self, store: ArtifactStore, configs: ConfigService, now: Any) -> None:
        self.store = store
        self.configs = configs
        self.now = now
        self._r = FieldReader(store, FieldId.F09)
        self._w = FieldWriter(store, FieldId.F09, None, "cira.study.series", "1.0.0")

    # ---- reading ----------------------------------------------------------------------------------------
    def revisions(self, sid: str) -> dict[int, tuple[dict[str, Any], SeriesDefinition]]:
        out = {}
        for e in self.store.config_entries("series_definition"):
            if e["logical_key"].startswith(f"series:{sid.split(':', 1)[1]}:r"):
                s = self._r.get(e["artifact_id"], "series_definition")
                assert isinstance(s, SeriesDefinition)
                out[s.id.revision] = (e, s)
        return out

    def get(self, vid: VersionedId) -> SeriesDefinition:
        hit = self.revisions(vid.id).get(vid.revision)
        if hit is None:
            raise _bad(ErrorCode.NOT_FOUND, f"series {vid.id} r{vid.revision} not found")
        return hit[1]

    def latest(self, sid: str) -> SeriesDefinition:
        revs = self.revisions(sid)
        if not revs:
            raise _bad(ErrorCode.NOT_FOUND, f"series {sid} not found")
        return revs[max(revs)][1]

    def ref(self, vid: VersionedId) -> ContentRef:
        hit = self.revisions(vid.id).get(vid.revision)
        if hit is None:
            raise _bad(ErrorCode.NOT_FOUND, f"series {vid.id} r{vid.revision} not found")
        return ContentRef(artifact_type="series_definition", schema_version=schema_version_of("series_definition"),
                          content_hash=hit[0]["content_hash"], locator=hit[0]["artifact_id"])

    def binding(self, h: str) -> ExecutionBinding:
        e = self.store.config_latest("execution_binding", f"bind:{h.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"binding {h} not found")
        b = self._r.get(e["artifact_id"], "execution_binding")
        assert isinstance(b, ExecutionBinding)
        return b

    def parameter_values(self, b: ExecutionBinding) -> dict[str, Any]:
        p = self._r.get(b.parameters.locator, "parameter_set")
        assert isinstance(p, ParameterSet)
        return dict(p.values)

    # ---- creation ---------------------------------------------------------------------------------------
    def create(self, body: dict[str, Any]) -> tuple[SeriesDefinition, CellPlan]:
        try:
            inp = SeriesInput.model_validate_json(json.dumps(body, ensure_ascii=False))
        except ValidationError as ve:
            raise CiraError(ErrorCode.SCHEMA_VIOLATION, "series invalid", field="F09",
                            details=tuple(("body", f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
                                          for err in ve.errors()[:30])) from None
        base = self.configs.get(inp.base)
        base_ref = self.configs.ref(inp.base)
        axes: list[tuple[Axis, tuple[Any, ...]]] = []
        replicates = 1
        seen: set[Axis] = set()
        problems: list[str] = []
        for a in inp.axes:
            if a.axis in seen:
                problems.append(f"axis {a.axis.value} given twice")
            seen.add(a.axis)
            if len(set(json.dumps(v, sort_keys=True, default=lambda x: x.model_dump()) for v in a.values)) != \
                    len(a.values):
                problems.append(f"axis {a.axis.value} repeats a value")
            vals: list[Any] = []
            if a.axis is Axis.REPLICATE:
                if [v for v in a.values] != list(range(len(a.values))):
                    problems.append("REPLICATE values must be 0, 1, …, n−1")
                replicates = len(a.values)
                vals = list(a.values)
            elif a.axis in (Axis.MODEL, Axis.PROFILE):
                if base.adapter != "LIVE":
                    problems.append(f"axis {a.axis.value} needs a LIVE base configuration")
                for v in a.values:
                    if not isinstance(v, str):
                        problems.append(f"{a.axis.value} values are binding hashes")
                        continue
                    if not self.configs.binding_exists(v):
                        problems.append(f"binding {v} not found")
                        continue
                    e = self.store.config_latest("execution_binding", f"bind:{v.split(':')[1]}")
                    assert e is not None
                    vals.append(ContentRef(artifact_type="execution_binding",
                                           schema_version=schema_version_of("execution_binding"),
                                           content_hash=e["content_hash"], locator=e["artifact_id"]))
            else:  # THETA
                for v in a.values:
                    if not isinstance(v, VersionedId):
                        problems.append("THETA values are OBSERVATION_CONFIG revisions {id, revision}")
                        continue
                    try:
                        d = self.configs.theta_revision(v)
                    except CiraError as err:
                        problems.append(err.message)
                        continue
                    key = f"defrev:{K.OBSERVATION_CONFIG.value.lower()}:{v.id}:r{v.revision}"
                    e = self.store.config_latest("definition_revision", key)
                    assert e is not None and d is not None
                    vals.append(ContentRef(artifact_type="definition_revision",
                                           schema_version=schema_version_of("definition_revision"),
                                           content_hash=e["content_hash"], locator=e["artifact_id"]))
            axes.append((a.axis, tuple(vals)))
        if Axis.MODEL in seen and Axis.PROFILE in seen:
            problems.append("MODEL and PROFILE both choose the binding; vary one of them per series")
        if problems:
            raise _bad(ErrorCode.AXIS_VIOLATION, "series axes invalid", tuple(problems))
        self._check_axis_semantics(base, axes)
        sid = inp.id or f"series:{uuid.uuid4().hex[:10]}"
        revs = self.revisions(sid)
        candidate = SeriesDefinition(id=VersionedId(id=sid, revision=len(revs)), label=inp.label, base=base_ref,
                                     axes=tuple(axes), replicates=replicates, schedule=inp.schedule)
        plan = self.plan(candidate)  # validates groups and creates the cell configurations
        if revs:
            last = revs[max(revs)][1]
            if last.model_copy(update={"id": candidate.id}) == candidate:
                return last, self.plan(last)
        with self.store.transaction():
            self._w.put("series_definition", candidate, f"series:{sid.split(':', 1)[1]}:r{candidate.id.revision}", None)
        return candidate, plan

    def _check_axis_semantics(self, base: ExperimentConfig, axes: list[tuple[Axis, tuple[Any, ...]]]) -> None:
        problems: list[str] = []
        b0 = self.binding(base.forward_binding) if base.forward_binding else None
        for axis, vals in axes:
            if axis not in (Axis.MODEL, Axis.PROFILE) or b0 is None:
                continue
            for ref in vals:
                b = self._r.get(ref.locator, "execution_binding")
                assert isinstance(b, ExecutionBinding)
                same_profile = b.profile.content_hash == b0.profile.content_hash
                same_params = self.parameter_values(b) == self.parameter_values(b0)
                if axis is Axis.MODEL and not (same_profile and same_params):
                    problems.append(f"MODEL value {b.binding_hash}: profile and parameter values must equal the base")
                if axis is Axis.PROFILE and not (b.provider.content_hash == b0.provider.content_hash
                                                 and b.model.content_hash == b0.model.content_hash
                                                 and b.parameters.content_hash == b0.parameters.content_hash):
                    problems.append(f"PROFILE value {b.binding_hash}: only the profile may differ from the base")
        if problems:
            raise _bad(ErrorCode.AXIS_VIOLATION, "axis values vary more than their axis", tuple(problems))

    # ---- plan -------------------------------------------------------------------------------------------
    def cell_coordinates(self, s: SeriesDefinition) -> list[tuple[tuple[Axis, Any], ...]]:
        lists = [[(axis, v) for v in vals] for axis, vals in s.axes]
        cells = list(itertools.product(*lists))
        if len(cells) > MAX_CELLS:
            raise _bad(ErrorCode.AXIS_VIOLATION, f"{len(cells)} cells > {MAX_CELLS}")
        return cells

    def _value_text(self, axis: Axis, v: Any) -> str:
        if axis is Axis.REPLICATE:
            return f"r{v}"
        if axis is Axis.THETA:
            d = self._r.get(v.locator, "definition_revision")
            return f"{d.id.id}:r{d.id.revision}"  # type: ignore[attr-defined]
        b = self._r.get(v.locator, "execution_binding")
        return b.binding_hash  # type: ignore[attr-defined, no-any-return]

    def plan(self, s: SeriesDefinition) -> CellPlan:
        base = self._r.get(s.base.locator, "experiment_config")
        assert isinstance(base, ExperimentConfig)
        entries: list[CellPlanEntry] = []
        for coords in self.cell_coordinates(s):
            texts = tuple((axis, self._value_text(axis, v)) for axis, v in coords)
            binding = next((t for a, t in texts if a in (Axis.MODEL, Axis.PROFILE)), None)
            theta_t = next((v for a, v in coords if a is Axis.THETA), None)
            theta = None
            if theta_t is not None:
                d = self._r.get(theta_t.locator, "definition_revision")
                theta = d.id  # type: ignore[attr-defined]
            rep = next((v for a, v in coords if a is Axis.REPLICATE), 0)
            label = f"{s.label} · " + " · ".join(f"{a.value}={t[:24]}" for a, t in texts)
            cfg = self.configs.derive(base, label[:200], binding, theta)
            key = "cell:" + sha256_hex(json.dumps([[a.value, t] for a, t in texts]).encode())[:16]
            entries.append(CellPlanEntry(cell_key=key, coordinates=texts, config_hash=cfg.config_hash,
                                         replicate_index=rep))
        groups: list[CellGroup] = []
        problems: list[str] = []
        for axis, _ in s.axes:
            buckets: dict[str, list[str]] = {}
            for c in entries:
                rest = json.dumps([[a.value, t] for a, t in c.coordinates if a is not axis])
                buckets.setdefault(rest, []).append(c.cell_key)
            for rest, cells in sorted(buckets.items()):
                gid = f"grp:{axis.value.lower()}:{sha256_hex(rest.encode())[:12]}"
                if len(cells) > MAX_CELLS_PER_GROUP:
                    problems.append(f"group {gid} has {len(cells)} cells > {MAX_CELLS_PER_GROUP}")
                groups.append(CellGroup(group_id=gid, axis=axis, cells=tuple(cells)))
        if problems:
            raise _bad(ErrorCode.AXIS_VIOLATION, "groups too large", tuple(problems))
        h = domain_hash("cell_plan", "1", [[c.cell_key, [[a.value, t] for a, t in c.coordinates], c.config_hash]
                                           for c in entries])
        return CellPlan(cells=tuple(entries), groups=tuple(groups), cell_plan_hash=h)

    # ---- cell events and status ---------------------------------------------------------------------------
    def events(self, sid: str) -> list[SeriesCellEvent]:
        out = []
        for e in self.store.config_entries("series_cell_event"):
            if e["logical_key"].startswith(f"cell:{sid.split(':', 1)[1]}:"):
                ev = self._r.get(e["artifact_id"], "series_cell_event")
                assert isinstance(ev, SeriesCellEvent)
                out.append(ev)
        return out

    def cells(self, vid: VersionedId) -> dict[str, SeriesCellEvent]:
        """Latest event per cell of exactly this revision."""
        out: dict[str, SeriesCellEvent] = {}
        for ev in self.events(vid.id):
            if ev.series == vid and (ev.cell_key not in out or ev.seq > out[ev.cell_key].seq):
                out[ev.cell_key] = ev
        return out

    def append(self, vid: VersionedId, cell: str, state: CellState, exp: str | None, plan_hash: str
               ) -> SeriesCellEvent:
        with self.store.transaction():
            prev = self.cells(vid).get(cell)
            ev = SeriesCellEvent(series=vid, cell_key=cell, seq=0 if prev is None else prev.seq + 1, state=state,
                                 experiment_id=exp if exp is not None else (prev.experiment_id if prev else None),
                                 cell_plan_hash=plan_hash, at=self.now())
            self._w.put("series_cell_event", ev,
                        f"cell:{vid.id.split(':', 1)[1]}:r{vid.revision}:{cell.split(':')[1]}:{ev.seq}", None)
        return ev

    def status(self, vid: VersionedId, plan: CellPlan) -> tuple[str, dict[str, int]]:
        latest = self.cells(vid)
        counts: dict[str, int] = {}
        for c in plan.cells:
            st = latest[c.cell_key].state if c.cell_key in latest else "NOT_STARTED"
            counts[st] = counts.get(st, 0) + 1
        if not latest:
            return "NOT_STARTED", counts
        states = [latest[c.cell_key].state if c.cell_key in latest else "NOT_STARTED" for c in plan.cells]
        if any(s in ("RUNNING", "QUEUED") for s in states):
            return "RUNNING", counts
        if any(s in ("PLANNED", "NOT_STARTED") for s in states):
            return "QUEUED", counts
        if any(s == "INTERRUPTED" for s in states):
            return "INTERRUPTED", counts
        term = [ExecutionStatus(s) for s in states if s in ("COMPLETED", "PARTIAL", "FAILED", "BLOCKED")]
        if not term:
            return "CANCELLED", counts
        agg = aggregate_terminal(term).value
        return ("PARTIAL" if any(s == "CANCELLED" for s in states) and agg == "COMPLETED" else agg), counts
