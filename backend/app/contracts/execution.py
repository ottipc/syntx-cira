"""F08 EXECUTION contracts (v1.1 08). P0 holds the job contracts; approval, call protocol and raw responses follow
in P3. Imports only contracts.common and contracts.s1_common."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import Field

from .common import ErrorRecord, Frozen, StableId
from .s1_common import ContentRef, ExecTime


class JobState(str, Enum):
    QUEUED = "QUEUED"
    PREFLIGHT = "PREFLIGHT"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"
    INTERRUPTED = "INTERRUPTED"


JOB_TERMINAL = frozenset({JobState.COMPLETED, JobState.PARTIAL, JobState.FAILED, JobState.BLOCKED,
                          JobState.CANCELLED})


class JobTaskSpec(Frozen):
    kind: Literal["RUN", "RESWEEP", "SERIES_CELL", "VALIDATE", "INTAKE_MAP", "SNAPSHOT"]
    subject: StableId
    arguments_ref: ContentRef | None = None
    arguments: tuple[tuple[str, str], ...] = ()


class JobEvent(Frozen):
    """Type job_event (F08). One immutable event per job state change; wall clock only in T_exec."""

    job_id: StableId
    task: JobTaskSpec
    seq: Annotated[int, Field(ge=0)]
    state: JobState
    error: ErrorRecord | None = None
    counts: tuple[tuple[str, int], ...] = ()
    at: ExecTime
