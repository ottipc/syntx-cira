"""Honest status over a planned slot space (v1.1 11.1, FB-19). Pure functions, no store access."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import Enum

from .common import ExecutionStatus

TERMINAL = frozenset({ExecutionStatus.COMPLETED, ExecutionStatus.PARTIAL, ExecutionStatus.FAILED,
                      ExecutionStatus.BLOCKED})


class SubjectStatus(str, Enum):
    """Projected status of an S₁ subject (experiment, series cell). Lifecycle and execution kept apart."""

    NOT_APPLICABLE = "NOT_APPLICABLE"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    INTERRUPTED = "INTERRUPTED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"


def aggregate_terminal(states: Iterable[ExecutionStatus]) -> ExecutionStatus:
    """aggregate_terminal(p₁…pₙ), n ≥ 1, all terminal (v1.1 11.1)."""
    ps = list(states)
    if not ps:
        raise ValueError("aggregate_terminal needs at least one state")
    if any(p not in TERMINAL for p in ps):
        raise ValueError("aggregate_terminal is defined for terminal states only")
    if all(p is ExecutionStatus.COMPLETED for p in ps):
        return ExecutionStatus.COMPLETED
    if any(p in (ExecutionStatus.COMPLETED, ExecutionStatus.PARTIAL) for p in ps):
        return ExecutionStatus.PARTIAL
    if all(p is ExecutionStatus.BLOCKED for p in ps):
        return ExecutionStatus.BLOCKED
    return ExecutionStatus.FAILED


def project_subject_status(planned: Iterable[str], observed: Mapping[str, ExecutionStatus], *,
                           interrupted: bool = False, cancelled: bool = False) -> tuple[SubjectStatus, dict[str, int]]:
    """Project a subject status from the immutable slot plan and the latest status per slot.

    `planned` are slot keys; `observed` maps slot key → latest status (slots outside the plan are ignored).
    Returns the status and counters (planned, terminal, running, not_started).
    """
    plan = list(dict.fromkeys(planned))
    st = {k: observed[k] for k in plan if k in observed}
    running = sum(1 for v in st.values() if v is ExecutionStatus.RUNNING or v is ExecutionStatus.CREATED)
    terminal = [v for v in st.values() if v in TERMINAL]
    counts = {"planned": len(plan), "terminal": len(terminal), "running": running,
              "not_started": len(plan) - len(st)}
    if not plan:
        return SubjectStatus.NOT_APPLICABLE, counts
    if running:
        return SubjectStatus.RUNNING, counts
    if cancelled:
        return (SubjectStatus.PARTIAL if terminal else SubjectStatus.CANCELLED), counts
    if interrupted and len(terminal) < len(plan):
        return SubjectStatus.INTERRUPTED, counts
    if len(terminal) < len(plan):
        return SubjectStatus.QUEUED, counts
    return SubjectStatus(aggregate_terminal(terminal).value), counts
