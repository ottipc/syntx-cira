"""F08 EXECUTION contracts (v1.1 08). P0: jobs · P3: run approval, limits, call protocol, raw responses.
Imports only contracts.common, s1_common, f05 and f05_live (never the other way round, L1)."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, ErrorCodeC, ErrorRecord, Frozen, StableId, Text, Tick
from .f05 import SweepDirection
from .f05_live import ModelEvidence
from .s1_common import ContentRef, ExecTime, VersionedId, ui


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


# ---- P3: run approval and limits (v1.1 08.2) ----------------------------------------------------------------------
class ExecutionLimits(Frozen):
    """Calls and tokens only; money is out of scope (v1.1 00.2)."""

    max_calls: Annotated[int, Field(ge=1, le=1_000_000, json_schema_extra=ui(1, "number", "limits"))]
    max_output_tokens_total: Annotated[int, Field(ge=1, le=10**10, json_schema_extra=ui(2, "number", "limits"))]
    max_input_tokens_total: Annotated[int | None, Field(ge=1, le=10**11,
                                                        json_schema_extra=ui(3, "number", "limits"))] = None
    timeout_s: Annotated[int, Field(ge=1, le=600, json_schema_extra=ui(4, "number", "limits"))] = 120
    max_response_bytes: Annotated[int, Field(ge=1024, le=64 * 1024 * 1024,
                                             json_schema_extra=ui(5, "number", "limits"))] = 2_097_152
    max_inflight: Annotated[int, Field(ge=1, le=64, json_schema_extra=ui(6, "number", "limits"))] = 4


class RunApproval(Frozen):
    """Type run_approval (writer F08, logical key = id). Covers exactly one plan hash; a status change is a new
    revision of the same key. EXHAUSTED is derived on read from the call protocol (ADR-S1-05)."""

    id: StableId
    subject: ContentRef
    plan_hash: ContentHash
    bindings: tuple[ContentHash, ...]
    credential_versions: tuple[tuple[StableId, int], ...]
    limits: ExecutionLimits
    customer_data: bool
    decided_by: Literal["OWNER"] = "OWNER"
    decision: Literal["APPROVED", "REJECTED"]
    rationale: Text
    decided_at: ExecTime
    status: Literal["ACTIVE", "EXHAUSTED", "REVOKED"]

    @model_validator(mode="after")
    def _rejected(self) -> "RunApproval":
        if self.decision == "REJECTED" and self.status == "ACTIVE":
            raise ValueError("a rejected approval is never ACTIVE")
        return self


class ApprovalInput(Frozen):
    """Form: approve or reject a run of one subject (experiment configuration in P3, series in P4)."""

    subject_kind: Annotated[Literal["experiment_config", "series_definition"],
                            Field(json_schema_extra=ui(1, "select"))] = "experiment_config"
    subject: Annotated[ContentHash | None, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="experiment_config"))] \
        = None
    series: Annotated[VersionedId | None, Field(json_schema_extra=ui(7, "ref-picker", ref_kind="series",
                                                                     help="series revision (subject_kind series)"))] \
        = None
    limits: Annotated[ExecutionLimits, Field(json_schema_extra=ui(3, "json", "limits"))]
    customer_data: Annotated[bool, Field(json_schema_extra=ui(4, "checkbox", "data",
                                                             help="needed for CUSTOMER snapshots"))] = False
    decision: Annotated[Literal["APPROVED", "REJECTED"], Field(json_schema_extra=ui(5, "select"))] = "APPROVED"
    rationale: Annotated[Text, StringConstraints(min_length=1, max_length=2000),
                         Field(json_schema_extra=ui(6, "textarea"))]

    @model_validator(mode="after")
    def _subject(self) -> "ApprovalInput":
        if (self.subject_kind == "experiment_config") != (self.subject is not None) or \
                (self.subject_kind == "series_definition") != (self.series is not None):
            raise ValueError("experiment_config needs `subject`, series_definition needs `series`")
        return self


# ---- P3: call protocol (v1.1 08.4, 13.5) ---------------------------------------------------------------------------
class DispatchState(str, Enum):
    PREPARED = "PREPARED"
    NOT_SENT_GUARD = "NOT_SENT_GUARD"
    DISPATCH_INTENT = "DISPATCH_INTENT"
    NOT_SENT_CONFIRMED = "NOT_SENT_CONFIRMED"
    SENT_CONFIRMED = "SENT_CONFIRMED"
    SENT_UNKNOWN = "SENT_UNKNOWN"
    RESPONSE_CAPTURED = "RESPONSE_CAPTURED"
    TERMINAL_ERROR = "TERMINAL_ERROR"


CALL_TERMINAL = frozenset({DispatchState.NOT_SENT_GUARD, DispatchState.NOT_SENT_CONFIRMED,
                           DispatchState.RESPONSE_CAPTURED, DispatchState.TERMINAL_ERROR})

# allowed transitions (v1.1 13.5); None = first event of a call key
CALL_TRANSITIONS: dict[DispatchState | None, frozenset[DispatchState]] = {
    None: frozenset({DispatchState.PREPARED}),
    DispatchState.PREPARED: frozenset({DispatchState.NOT_SENT_GUARD, DispatchState.DISPATCH_INTENT}),
    DispatchState.DISPATCH_INTENT: frozenset({DispatchState.NOT_SENT_CONFIRMED, DispatchState.SENT_CONFIRMED,
                                              DispatchState.SENT_UNKNOWN}),
    DispatchState.SENT_CONFIRMED: frozenset({DispatchState.RESPONSE_CAPTURED, DispatchState.TERMINAL_ERROR}),
    DispatchState.SENT_UNKNOWN: frozenset({DispatchState.NOT_SENT_CONFIRMED, DispatchState.TERMINAL_ERROR}),
}

Outcome = Literal["RECEIVED", "TRANSPORT_ERROR", "TIMEOUT", "RATE_LIMITED", "AUTH_FAILED", "QUOTA_EXHAUSTED",
                  "PROVIDER_ERROR", "REFUSED", "CANCELLED", "UNKNOWN"]


class CallKey(Frozen):
    experiment_id: StableId
    cell_id: StableId | None = None
    tick: Tick
    direction: SweepDirection
    attempt: Annotated[int, Field(ge=0)]
    transport_try: Annotated[int, Field(ge=0)]
    call_event_id: StableId  # call:<hex> — derived from the other fields, used in URLs (#54, #55)


class CallRecord(Frozen):
    """Type call_record (writer F08): one immutable event per state change of one call key (logical key
    `call:<call_event_id>`, revision = event_seq). The reservation fields make the limit ledger derivable from the
    protocol alone (ADR-S1-05)."""

    call_key: CallKey
    event_id: StableId
    event_seq: Annotated[int, Field(ge=0)]
    previous_seq: Annotated[int, Field(ge=0)] | None = None
    request_ref: ContentRef
    request_hash: ContentHash
    binding_hash: ContentHash
    credential: StableId | None = None
    credential_version: Annotated[int, Field(ge=1)] | None = None
    approval: ContentRef | None = None
    state: DispatchState
    outcome: Outcome | None = None
    reason: ErrorCodeC | None = None
    raw_ref: ContentRef | None = None
    model_evidence: ModelEvidence | None = None
    finish: str | None = None
    usage_input_tokens: int | Literal["UNKNOWN"] | None = None
    usage_output_tokens: int | Literal["UNKNOWN"] | None = None
    reservation: Literal["RESERVED", "CONSUMED", "RELEASED"] | None = None
    reserved_output_tokens: Annotated[int, Field(ge=0)] = 0
    reserved_input_tokens: Annotated[int, Field(ge=0)] = 0
    resolution: Literal["MARK_NOT_SENT", "AUTHORIZE_RESEND", "ABANDON"] | None = None
    observed_at: ExecTime


class RawResponse(Frozen):
    """Type raw_response (writer F08). Only allow-listed headers; never an authorization header."""

    call_key: CallKey
    status_code: int
    headers: tuple[tuple[str, str], ...]
    body_b64: str
    size_bytes: Annotated[int, Field(ge=0)]
    truncated: bool


class ReconcileInput(Frozen):
    action: Annotated[Literal["MARK_NOT_SENT", "AUTHORIZE_RESEND", "ABANDON"], Field(json_schema_extra=ui(1, "select"))]
    note: Annotated[Text, StringConstraints(min_length=1, max_length=2000), Field(json_schema_extra=ui(2, "textarea"))]
