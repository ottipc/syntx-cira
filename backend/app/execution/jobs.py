"""Durable jobs in one process (v1.1 08.7, PM-A, FB-07 job path).

Every state change is an immutable `job_event` (F08, experiment-free, configuration index). A restart marks every
job that was not terminal as INTERRUPTED; resuming is an explicit owner action, never automatic.
"""

from __future__ import annotations

import queue
import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field

from ..contracts.common import ErrorCodeC, ErrorRecord, FieldId, RecoveryAction
from ..contracts.execution import JOB_TERMINAL, JobEvent, JobState, JobTaskSpec
from ..store import ArtifactStore, FieldWriter
from .clock import now_iso


@dataclass
class JobContext:
    job_id: str
    task: JobTaskSpec
    cancel_event: threading.Event = field(default_factory=threading.Event)

    @property
    def cancelled(self) -> bool:
        return self.cancel_event.is_set()


@dataclass(frozen=True)
class JobOutcome:
    state: JobState
    error: ErrorRecord | None = None
    counts: tuple[tuple[str, int], ...] = ()


Handler = Callable[[JobContext], JobOutcome]


class JobQueue:
    def __init__(self, store: ArtifactStore, workers: int = 2, max_inflight: int = 4, start: bool = True,
                 inline: bool = False) -> None:
        """`inline=True` (no background execution, e.g. tests and `background=False`): submit runs the handler
        synchronously in the caller's thread; the event sequence is the same."""
        self.store = store
        self.max_inflight = max_inflight
        self._handlers: dict[str, Handler] = {}
        self._q: queue.Queue[JobContext | None] = queue.Queue()
        self._ctx: dict[str, JobContext] = {}
        self._lock = threading.Lock()
        self._writer = FieldWriter(store, FieldId.F08, None, "cira.execution.jobs", "1.0.0")
        self._threads: list[threading.Thread] = []
        self.inline = inline
        if start and not inline:
            for i in range(workers):
                th = threading.Thread(target=self._work, daemon=True, name=f"cira-job-{i}")
                th.start()
                self._threads.append(th)

    # ---- registration / submission ------------------------------------------------------------------
    def register(self, kind: str, handler: Handler) -> None:
        self._handlers[kind] = handler

    def submit(self, task: JobTaskSpec) -> str:
        job_id = "job:" + uuid.uuid4().hex
        ctx = JobContext(job_id=job_id, task=task)
        with self._lock:
            self._ctx[job_id] = ctx
        self._event(job_id, task, JobState.QUEUED)
        if self.inline:
            self._run(ctx)
        else:
            self._q.put(ctx)
        return job_id

    def cancel(self, job_id: str) -> bool:
        with self._lock:
            ctx = self._ctx.get(job_id)
        state = self.state(job_id)
        if state is None or state in JOB_TERMINAL:
            return False
        if ctx is None:  # interrupted job of an earlier process
            self._event(job_id, self._task_of(job_id), JobState.CANCELLED)
            return True
        ctx.cancel_event.set()
        if state is JobState.QUEUED:
            self._event(job_id, ctx.task, JobState.CANCELLED)
        return True

    def resume(self, job_id: str) -> bool:
        """Explicit owner decision to re-queue an INTERRUPTED job (v1.1 08.7)."""
        if self.state(job_id) is not JobState.INTERRUPTED:
            return False
        task = self._task_of(job_id)
        ctx = JobContext(job_id=job_id, task=task)
        with self._lock:
            self._ctx[job_id] = ctx
        self._event(job_id, task, JobState.QUEUED)
        if self.inline:
            self._run(ctx)
        else:
            self._q.put(ctx)
        return True

    def recover_on_start(self) -> list[str]:
        """Every non-terminal job of an earlier process becomes INTERRUPTED (no automatic resume)."""
        out = []
        for job_id, ev in sorted(self._latest().items()):
            if ev.state not in JOB_TERMINAL and ev.state is not JobState.INTERRUPTED and job_id not in self._ctx:
                self._event(job_id, ev.task, JobState.INTERRUPTED, ErrorRecord(
                    code=ErrorCodeC.INTERRUPTED, field=FieldId.F08, message="process restarted while the job was open",
                    recovery=RecoveryAction.RESUME_DECISION))
                out.append(job_id)
        return out

    def drain(self, timeout: float = 30.0) -> None:
        """Wait until the queue is empty (tests, shutdown)."""
        done = threading.Event()

        def waiter() -> None:
            self._q.join()
            done.set()
        threading.Thread(target=waiter, daemon=True).start()
        done.wait(timeout)

    # ---- reading ------------------------------------------------------------------------------------
    def events(self, job_id: str) -> list[JobEvent]:
        out = []
        for e in self.store.config_entries("job_event"):
            if e["logical_key"].startswith(f"{job_id}:"):
                p = self.store.load_payload(e["artifact_id"], "job_event")
                assert isinstance(p, JobEvent)
                out.append(p)
        return sorted(out, key=lambda x: x.seq)

    def state(self, job_id: str) -> JobState | None:
        evs = self.events(job_id)
        return evs[-1].state if evs else None

    def _latest(self) -> dict[str, JobEvent]:
        out: dict[str, JobEvent] = {}
        for e in self.store.config_entries("job_event"):
            p = self.store.load_payload(e["artifact_id"], "job_event")
            assert isinstance(p, JobEvent)
            if p.job_id not in out or p.seq > out[p.job_id].seq:
                out[p.job_id] = p
        return out

    def _task_of(self, job_id: str) -> JobTaskSpec:
        return self.events(job_id)[0].task

    # ---- internals ----------------------------------------------------------------------------------
    def _event(self, job_id: str, task: JobTaskSpec, state: JobState, error: ErrorRecord | None = None,
               counts: tuple[tuple[str, int], ...] = ()) -> JobEvent:
        with self.store.transaction():
            seq = len(self.events(job_id))
            ev = JobEvent(job_id=job_id, task=task, seq=seq, state=state, error=error, counts=counts, at=now_iso())
            self._writer.put("job_event", ev, f"{job_id}:{seq}", None)
        return ev

    def _work(self) -> None:
        while True:
            ctx = self._q.get()
            try:
                if ctx is None:
                    return
                self._run(ctx)
            finally:
                self._q.task_done()

    def _run(self, ctx: JobContext) -> None:
        if ctx.cancelled or self.state(ctx.job_id) is JobState.CANCELLED:
            return
        handler = self._handlers.get(ctx.task.kind)
        if handler is None:
            self._event(ctx.job_id, ctx.task, JobState.FAILED, ErrorRecord(
                code=ErrorCodeC.SCHEMA_VIOLATION, field=FieldId.F08, message=f"no handler for {ctx.task.kind}",
                recovery=RecoveryAction.RESUME_DECISION))
            return
        self._event(ctx.job_id, ctx.task, JobState.RUNNING)
        try:
            out = handler(ctx)
        except Exception as e:  # noqa: BLE001 — a failing handler must still produce a terminal event
            out = JobOutcome(JobState.FAILED, ErrorRecord(code=ErrorCodeC.SCHEMA_VIOLATION, field=FieldId.F08,
                                                          message=f"{type(e).__name__}: {str(e)[:300]}",
                                                          recovery=RecoveryAction.RESUME_DECISION))
        state = JobState.CANCELLED if ctx.cancelled and out.state is not JobState.COMPLETED else out.state
        self._event(ctx.job_id, ctx.task, state, out.error, out.counts)
        with self._lock:
            self._ctx.pop(ctx.job_id, None)

    def workers_alive(self) -> int:
        return sum(1 for t in self._threads if t.is_alive())

    def stop(self) -> None:
        for _ in self._threads:
            self._q.put(None)
