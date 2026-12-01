"""StageEvent envelope v2 and slot keys (v1.1 11.3). S₀ StageEvent stays unchanged; v2 events are stored as
separate index records (kind = "stage_v2") that S₀ readers and the bundle export never see (C-30)."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, model_validator

from .common import ErrorRecord, ExecutionStatus, Frozen, StableId, StageName, Tick
from .f05 import SweepDirection
from .s1_common import ContentRef


class SlotKey(Frozen):
    experiment_id: StableId
    run_section: StableId
    stage: StageName
    tick: Tick | None = None
    direction: SweepDirection | Literal["NOT_APPLICABLE"] = "NOT_APPLICABLE"
    attempt: Annotated[int, Field(ge=0)] | Literal["NOT_APPLICABLE"] = "NOT_APPLICABLE"

    def key(self) -> str:
        d = self.direction if isinstance(self.direction, str) else self.direction.value
        return f"{self.run_section}|{self.stage.value}|t{'-' if self.tick is None else self.tick}|{d}|a{self.attempt}"


class StageEventEnvelopeV2(Frozen):
    schema_version: Literal["cira.stage_event/2.0.0"] = "cira.stage_event/2.0.0"
    experiment_id: StableId
    event_id: StableId
    seq: Annotated[int, Field(ge=0)]
    producer: Literal["ORCHESTRATOR", "HISTORICAL_IMPORT"] = "ORCHESTRATOR"
    scope: Literal["SLOT", "STAGE_AGGREGATE", "SUBJECT"]
    stage: StageName
    slot: SlotKey | None = None
    execution_status: ExecutionStatus | None = None
    lifecycle: Literal["CREATED", "DRAFT", "QUEUED", "RUNNING", "INTERRUPTED", "CANCELLED", "TERMINAL"] | None = None
    error: ErrorRecord | None = None
    outcome_ref: ContentRef | None = None

    @model_validator(mode="after")
    def _slot(self) -> "StageEventEnvelopeV2":
        if (self.scope == "SLOT") != (self.slot is not None):
            raise ValueError("slot is required exactly for scope SLOT")
        if self.slot is not None and (self.slot.experiment_id != self.experiment_id or self.slot.stage != self.stage):
            raise ValueError("slot must belong to the event's experiment and stage")
        return self


class SlotPlan(Frozen):
    """Immutable planned slot space of one run section, written once before execution (v1.1 11.1)."""

    experiment_id: StableId
    run_section: StableId
    slots: tuple[SlotKey, ...]
