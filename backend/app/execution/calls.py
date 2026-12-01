"""Call protocol (S₁.1 v1.1 08.4, 13.5): one immutable `call_record` event per state change of one call key.

`append_call_event` is idempotent for the same event id and payload, a CONFLICT for the same event id with another
payload or a stale expected sequence, and admits only the transitions of 13.5. The limit ledger of an approval is a
pure function of these events (reservation fields), so reservations, consumption and releases are as durable as the
protocol itself. `recover_on_start` applies the crash matrix of 13.5.
"""

from __future__ import annotations

import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from ..contracts.common import ErrorCodeC, FieldId
from ..contracts.execution import CALL_TERMINAL, CALL_TRANSITIONS, CallKey, CallRecord, DispatchState
from ..contracts.f05_live import CallCorrelation
from ..core.errors import CiraError, ErrorCode
from ..core.hashing import sha256_hex
from ..store import ArtifactStore, FieldReader, FieldWriter
from .clock import now_iso


def call_event_id(c: CallCorrelation, transport_try: int) -> str:
    raw = f"{c.experiment_id}|{c.cell_id or '-'}|t{c.tick}|{c.direction.value}|a{c.attempt}|x{transport_try}"
    return "call:" + sha256_hex(raw.encode("utf-8"))[:32]


def make_key(c: CallCorrelation, transport_try: int) -> CallKey:
    return CallKey(experiment_id=c.experiment_id, cell_id=c.cell_id, tick=c.tick, direction=c.direction,
                   attempt=c.attempt, transport_try=transport_try, call_event_id=call_event_id(c, transport_try))


@dataclass(frozen=True)
class Usage:
    calls_used: int = 0
    calls_reserved: int = 0
    out_used: int = 0
    out_reserved: int = 0
    in_used: int = 0
    in_reserved: int = 0
    unknown_usage: int = 0  # consumed calls whose token usage the provider did not report (counted at reservation)

    def as_dict(self) -> dict[str, int]:
        return dict(self.__dict__)


class CallProtocol:
    def __init__(self, store: ArtifactStore) -> None:
        self.store = store
        self._lock = threading.RLock()
        self._where: dict[str, str] = {}  # call_event_id → experiment (process cache; the store is the truth)

    # ---- reading ------------------------------------------------------------------------------------------
    def records(self, exp: str) -> list[CallRecord]:
        out = []
        r = FieldReader(self.store, FieldId.F08, exp)
        for e in self.store.entries(exp, "call_record"):
            rec = r.get(e["artifact_id"], "call_record")
            assert isinstance(rec, CallRecord)
            out.append(rec)
        return out

    def calls(self, exp: str) -> dict[str, list[CallRecord]]:
        """call_event_id → events ordered by event_seq."""
        out: dict[str, list[CallRecord]] = {}
        for rec in self.records(exp):
            out.setdefault(rec.call_key.call_event_id, []).append(rec)
            self._where[rec.call_key.call_event_id] = exp
        return {k: sorted(v, key=lambda x: x.event_seq) for k, v in out.items()}

    def events(self, exp: str, cid: str) -> list[CallRecord]:
        return self.calls(exp).get(cid, [])

    def tries(self, c: CallCorrelation) -> list[list[CallRecord]]:
        """All transport tries of one correlation (slot), ordered by transport_try."""
        out = []
        for evs in self.calls(c.experiment_id).values():
            k = evs[0].call_key
            if (k.cell_id, k.tick, k.direction, k.attempt) == (c.cell_id, c.tick, c.direction, c.attempt):
                out.append(evs)
        return sorted(out, key=lambda evs: evs[0].call_key.transport_try)

    def locate(self, cid: str) -> str | None:
        if cid in self._where:
            return self._where[cid]
        for exp in self.store.experiments():
            if any(e["logical_key"] == cid for e in self.store.entries(exp, "call_record")):
                self._where[cid] = exp
                return exp
        return None

    def experiments_with_calls(self) -> Iterator[str]:
        for exp in self.store.experiments():
            if self.store.entries(exp, "call_record"):
                yield exp

    # ---- writing ------------------------------------------------------------------------------------------
    @contextmanager
    def txn(self) -> Iterator[None]:
        """Protocol lock first, then the store transaction — the one lock order used everywhere (no inversion)."""
        with self._lock, self.store.transaction():
            yield

    def append_call_event(self, key: CallKey, expected_seq: int | None, event_id: str, payload: CallRecord) -> CallRecord:
        """v1.1 08.4. Must be called inside a store transaction or alone (it opens none of its own)."""
        exp = key.experiment_id
        with self._lock:
            evs = self.events(exp, key.call_event_id)
            same = next((e for e in evs if e.event_id == event_id), None)
            if same is not None:
                if same == payload:
                    return same
                raise CiraError(ErrorCode.CONFLICT, f"event {event_id} exists with another payload", field="F08")
            last = evs[-1] if evs else None
            if (last.event_seq if last else None) != expected_seq:
                raise CiraError(ErrorCode.CONFLICT, f"expected seq {expected_seq}, protocol is at "
                                                    f"{last.event_seq if last else None}", field="F08")
            if payload.state not in CALL_TRANSITIONS.get(last.state if last else None, frozenset()):
                raise CiraError(ErrorCode.CONFLICT, f"transition {last.state.value if last else '—'} → "
                                                    f"{payload.state.value} not allowed (13.5)", field="F08")
            if payload.event_seq != (0 if last is None else last.event_seq + 1) or payload.call_key != key:
                raise CiraError(ErrorCode.CONFLICT, "event_seq or call key inconsistent", field="F08")
            FieldWriter(self.store, FieldId.F08, exp, "cira.execution.calls", "1.0.0").put(
                "call_record", payload, key.call_event_id, key.tick)
            self._where[key.call_event_id] = exp
            return payload

    def first(self, key: CallKey, **fields: Any) -> CallRecord:
        rec = CallRecord(call_key=key, event_id="cev:" + uuid.uuid4().hex, event_seq=0, previous_seq=None,
                         state=DispatchState.PREPARED, observed_at=now_iso(), **fields)
        return self.append_call_event(key, None, rec.event_id, rec)

    def next(self, prev: CallRecord, state: DispatchState, **changes: Any) -> CallRecord:
        """Next event of the same call key; unchanged fields are carried over from the previous event."""
        base = prev.model_dump()
        base.update(event_id="cev:" + uuid.uuid4().hex, event_seq=prev.event_seq + 1,
                    previous_seq=prev.event_seq, state=state, observed_at=now_iso())
        for k in ("outcome", "reason", "resolution"):
            base[k] = None
        base.update(changes)
        rec = CallRecord.model_validate(base)
        return self.append_call_event(prev.call_key, prev.event_seq, rec.event_id, rec)

    # ---- ledger -------------------------------------------------------------------------------------------
    def usage(self, approval_locator: str, experiments: list[str]) -> Usage:
        u = Usage()
        vals = u.as_dict()
        for exp in experiments:
            for evs in self.calls(exp).values():
                last = evs[-1]
                if last.approval is None or last.approval.locator != approval_locator:
                    continue
                if last.reservation == "RESERVED":
                    vals["calls_reserved"] += 1
                    vals["out_reserved"] += last.reserved_output_tokens
                    vals["in_reserved"] += last.reserved_input_tokens
                elif last.reservation == "CONSUMED":
                    vals["calls_used"] += 1
                    out_t, in_t = last.usage_output_tokens, last.usage_input_tokens
                    vals["out_used"] += out_t if isinstance(out_t, int) else last.reserved_output_tokens
                    vals["in_used"] += in_t if isinstance(in_t, int) else last.reserved_input_tokens
                    if not isinstance(out_t, int):
                        vals["unknown_usage"] += 1
        return Usage(**vals)

    # ---- crash matrix (13.5) ------------------------------------------------------------------------------
    def recover_on_start(self) -> dict[str, int]:
        n = {"prepared_to_not_sent": 0, "intent_to_sent_unknown": 0, "sent_confirmed_to_terminal": 0}
        for exp in list(self.experiments_with_calls()):
            for evs in self.calls(exp).values():
                last = evs[-1]
                if last.state is DispatchState.PREPARED:
                    self.next(last, DispatchState.NOT_SENT_GUARD, reason=ErrorCodeC.INTERRUPTED, outcome="CANCELLED")
                    n["prepared_to_not_sent"] += 1
                elif last.state is DispatchState.DISPATCH_INTENT:
                    self.next(last, DispatchState.SENT_UNKNOWN, reason=ErrorCodeC.DISPATCH_UNCERTAIN, outcome="UNKNOWN")
                    n["intent_to_sent_unknown"] += 1
                elif last.state is DispatchState.SENT_CONFIRMED:
                    self.next(last, DispatchState.TERMINAL_ERROR, reason=ErrorCodeC.DISPATCH_UNCERTAIN,
                              outcome="UNKNOWN", reservation="CONSUMED")
                    n["sent_confirmed_to_terminal"] += 1
        return n


def is_terminal(rec: CallRecord) -> bool:
    return rec.state in CALL_TERMINAL
