"""CAS objects + per-experiment append-only index (K-04, K-35, K-39). Wall-clock only in the index.

S₁ additions (v1.1 03.2, SR-09, C-06, C-26, C-30): the store resolves S₀ and S₁ types (ALL_TYPES); experiment-free
artifacts get their own append-only configuration index; `transaction()` groups index records so that readers see
either all of them or none; `stage_v2` and `slot_plan` are separate index record kinds that S₀ readers never see.
S₀ records (no `txn` field) are read exactly as before."""

from __future__ import annotations

import json
import threading
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel

from ..contracts.common import ArtifactRef, FieldId, Provenance, StageEvent
from ..contracts.registry import EnvelopeBase
from ..contracts.registry_s1 import ALL_ENVELOPES, ALL_TYPES, schema_version_of
from ..core.canonical_json import canonical_bytes
from ..core.hashing import artifact_id as make_artifact_id
from ..core.hashing import content_hash

M = TypeVar("M", bound=BaseModel)

CONFIG_SCOPE = "_config"  # pseudo experiment key of the experiment-free configuration index


def payload_json(model: BaseModel) -> Any:
    return model.model_dump(mode="json", by_alias=True)


class ArtifactStore:
    """Raw store. Field code never uses it directly; it goes through FieldReader/FieldWriter."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        (self.root / "objects").mkdir(parents=True, exist_ok=True)
        (self.root / "experiments").mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._txn: threading.local = threading.local()
        self.memory_access: list[dict[str, Any]] = []  # projection reads (F07) — not persisted into experiment indices

    # ---- objects -------------------------------------------------------------------------
    def _obj_path(self, aid: str) -> Path:
        return self.root / "objects" / f"{aid.split(':', 1)[1]}.json"

    def _write_object(self, aid: str, artifact_type: str, payload: Any) -> None:
        p = self._obj_path(aid)
        data = canonical_bytes({"artifact_type": artifact_type, "payload": payload})
        if p.exists():
            if p.read_bytes() != data:
                raise RuntimeError(f"CAS collision for {aid}")
            return
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(p)

    def read_object(self, aid: str) -> tuple[str, Any]:
        raw = json.loads(self._obj_path(aid).read_bytes())
        return raw["artifact_type"], raw["payload"]

    def has_object(self, aid: str) -> bool:
        return self._obj_path(aid).exists()

    # ---- index ---------------------------------------------------------------------------
    def _index_path(self, experiment_id: str) -> Path:
        if experiment_id == CONFIG_SCOPE:
            d = self.root / "config"
            d.mkdir(parents=True, exist_ok=True)
            return d / "index.jsonl"
        d = self.root / "experiments" / experiment_id.replace(":", "_")
        d.mkdir(parents=True, exist_ok=True)
        return d / "index.jsonl"

    def _append(self, experiment_id: str, record: dict[str, Any]) -> None:
        pending: dict[str, list[dict[str, Any]]] | None = getattr(self._txn, "pending", None)
        if pending is not None:  # inside transaction(): collected, written on commit
            pending.setdefault(experiment_id, []).append(dict(record, txn=self._txn.id))
            return
        record = dict(record, recorded_at=time.time())
        line = json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"
        with self._lock, self._index_path(experiment_id).open("a", encoding="utf-8") as f:
            f.write(line)  # one write per record; readers only take newline-terminated lines

    @contextmanager
    def transaction(self) -> Iterator[str]:
        """Group index records (SR-09). Objects are written immediately (content-addressed, idempotent); the index
        records of each scope are written in one write call followed by a `txn_commit` record. Readers ignore
        records of a transaction without its commit record. Nested calls join the outer transaction."""
        if getattr(self._txn, "pending", None) is not None:
            yield self._txn.id
            return
        with self._lock:
            self._txn.pending = {}
            self._txn.id = "txn:" + uuid.uuid4().hex
            try:
                yield self._txn.id
                pending, tid = self._txn.pending, self._txn.id
            finally:
                self._txn.pending = None
            now = time.time()
            for exp, recs in pending.items():
                lines = [json.dumps(dict(r, recorded_at=now), ensure_ascii=False, sort_keys=True) for r in recs]
                lines.append(json.dumps({"kind": "txn_commit", "experiment_id": exp, "txn": tid, "n": len(recs),
                                         "recorded_at": now}, ensure_ascii=False, sort_keys=True))
                with self._index_path(exp).open("a", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")

    def _pending(self, experiment_id: str) -> list[dict[str, Any]]:
        pending: dict[str, list[dict[str, Any]]] | None = getattr(self._txn, "pending", None)
        return list(pending.get(experiment_id, [])) if pending is not None else []

    @staticmethod
    def _complete_lines(p: Path) -> list[str]:
        """Records of an append-only index that are completely written. Every record ends with a newline; a last
        line without one is an append still in progress (concurrent run) and is not yet part of the index (IC-18)."""
        text = p.read_text(encoding="utf-8")
        return [line for line in text.split("\n")[:-1] if line]

    def index(self, experiment_id: str) -> list[dict[str, Any]]:
        p = self._index_path(experiment_id)
        if not p.exists():
            return self._pending(experiment_id)
        recs = [json.loads(line) for line in self._complete_lines(p)]
        if any("txn" in r for r in recs):  # S₁ transactions: keep committed groups only, drop commit markers
            done = {r["txn"] for r in recs if r.get("kind") == "txn_commit"}
            recs = [r for r in recs if r.get("kind") != "txn_commit" and ("txn" not in r or r["txn"] in done)]
        return recs + self._pending(experiment_id)

    def experiments(self) -> list[str]:
        out = []
        for d in sorted((self.root / "experiments").iterdir()):
            if (d / "index.jsonl").exists():
                lines = self._complete_lines(d / "index.jsonl")
                if lines:
                    out.append(json.loads(lines[0])["experiment_id"])
        return out

    # ---- envelopes -----------------------------------------------------------------------
    def put(self, *, experiment_id: str | None, artifact_type: str, payload: BaseModel, logical_key: str,
            tick: int | None, provenance: Provenance) -> EnvelopeBase:
        model_cls = ALL_TYPES[artifact_type]
        if not isinstance(payload, model_cls):
            raise TypeError(f"payload for {artifact_type} must be {model_cls.__name__}")
        pj = payload_json(payload)
        aid = make_artifact_id(artifact_type, pj)
        with self._lock:
            self._write_object(aid, artifact_type, pj)
            # experiment-free artifacts (S₁ configuration, library revisions) go to the configuration index (C-06)
            scope = experiment_id if experiment_id is not None else CONFIG_SCOPE
            same = [r for r in self.index(scope) if r.get("kind") == "artifact"
                    and r["artifact_type"] == artifact_type and r["logical_key"] == logical_key]
            if same and same[-1]["artifact_id"] == aid:
                return self.envelope(experiment_id, aid, artifact_type, logical_key, same[-1]["revision"], tick,
                                     provenance, payload)
            revision = len(same)
            env = self.envelope(experiment_id, aid, artifact_type, logical_key, revision, tick, provenance,
                                payload)
            self._append(scope, {
                "kind": "artifact", "experiment_id": experiment_id, "artifact_id": aid,
                "artifact_type": artifact_type, "logical_key": logical_key, "revision": revision,
                "tick": tick, "content_hash": env.content_hash,
                "provenance": provenance.model_dump(mode="json")})
            return env

    def envelope(self, experiment_id: str | None, aid: str, artifact_type: str, logical_key: str,
                 revision: int, tick: int | None, provenance: Provenance, payload: BaseModel) -> EnvelopeBase:
        cls = ALL_ENVELOPES[artifact_type]
        return cls(schema_version=schema_version_of(artifact_type), experiment_id=experiment_id,  # type: ignore[call-arg]
                   artifact_id=aid, artifact_type=artifact_type, revision=revision, logical_key=logical_key,
                   tick=tick, provenance=provenance, payload=payload,
                   content_hash=content_hash(payload_json(payload)))

    def load_payload(self, aid: str, artifact_type: str) -> BaseModel:
        stored_type, pj = self.read_object(aid)
        if stored_type != artifact_type:
            raise TypeError(f"{aid} is {stored_type}, not {artifact_type}")
        return ALL_TYPES[artifact_type].model_validate_json(json.dumps(pj))

    def entries(self, experiment_id: str, artifact_type: str | None = None) -> list[dict[str, Any]]:
        return [r for r in self.index(experiment_id) if r.get("kind") == "artifact"
                and (artifact_type is None or r["artifact_type"] == artifact_type)]

    def latest(self, experiment_id: str, artifact_type: str, logical_key: str) -> dict[str, Any] | None:
        same = [r for r in self.entries(experiment_id, artifact_type) if r["logical_key"] == logical_key]
        return same[-1] if same else None

    def ref(self, aid: str, artifact_type: str) -> ArtifactRef:
        _, pj = self.read_object(aid)
        return ArtifactRef(artifact_id=aid, artifact_type=artifact_type, content_hash=content_hash(pj))

    # ---- stage events & access log -------------------------------------------------------
    def stage(self, experiment_id: str, event: StageEvent) -> None:
        self._append(experiment_id, {"kind": "stage", "experiment_id": experiment_id,
                                     "event": event.model_dump(mode="json")})

    def stage_events(self, experiment_id: str) -> list[StageEvent]:
        return [StageEvent.model_validate_json(json.dumps(r["event"])) for r in self.index(experiment_id)
                if r.get("kind") == "stage"]

    def next_stage_seq(self, experiment_id: str) -> int:
        return len(self.stage_events(experiment_id))

    def log_access(self, experiment_id: str | None, field: FieldId, artifact_type: str, op: str) -> None:
        if experiment_id is None:
            with self._lock:
                self.memory_access.append({"kind": "access", "field": field.value, "artifact_type": artifact_type,
                                           "op": op})
                del self.memory_access[:-10000]
            return
        self._append(experiment_id, {"kind": "access", "experiment_id": experiment_id, "field": field.value,
                                     "artifact_type": artifact_type, "op": op})

    def meta(self, experiment_id: str, data: dict[str, Any]) -> None:
        self._append(experiment_id, {"kind": "meta", "experiment_id": experiment_id, **data})

    def metas(self, experiment_id: str) -> list[dict[str, Any]]:
        return [r for r in self.index(experiment_id) if r.get("kind") == "meta"]

    # ---- S₁: StageEvent v2, slot plans, configuration index ------------------------------------------
    def stage_v2(self, experiment_id: str, event: dict[str, Any]) -> dict[str, Any]:
        """Append a v2 stage event; `seq` is assigned under the store lock (atomic per index, C-30)."""
        with self._lock:
            seq = sum(1 for r in self.index(experiment_id) if r.get("kind") == "stage_v2")
            ev = dict(event, seq=seq)
            self._append(experiment_id, {"kind": "stage_v2", "experiment_id": experiment_id, "event": ev})
            return ev

    def stage_events_v2(self, experiment_id: str) -> list[dict[str, Any]]:
        return [r["event"] for r in self.index(experiment_id) if r.get("kind") == "stage_v2"]

    def put_slot_plan(self, experiment_id: str, plan: dict[str, Any]) -> None:
        self._append(experiment_id, {"kind": "slot_plan", "experiment_id": experiment_id, "plan": plan})

    def slot_plans(self, experiment_id: str) -> list[dict[str, Any]]:
        return [r["plan"] for r in self.index(experiment_id) if r.get("kind") == "slot_plan"]

    def config_entries(self, artifact_type: str | None = None) -> list[dict[str, Any]]:
        """Entries of experiment-free artifacts (configuration index)."""
        return self.entries(CONFIG_SCOPE, artifact_type)

    def config_latest(self, artifact_type: str, logical_key: str) -> dict[str, Any] | None:
        return self.latest(CONFIG_SCOPE, artifact_type, logical_key)

    # ---- S₁: idempotency records (v1.1 14.1, 04.4) ----------------------------------------------------
    def idem_get(self, key: str) -> dict[str, Any] | None:
        hits = [r for r in self.index(CONFIG_SCOPE) if r.get("kind") == "idem" and r["key"] == key]
        return hits[-1] if hits else None

    def idem_put(self, key: str, digest: str, status: int, body: Any) -> None:
        self._append(CONFIG_SCOPE, {"kind": "idem", "experiment_id": None, "key": key, "digest": digest,
                                    "status": status, "body": body})
