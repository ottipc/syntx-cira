"""F05 LIVE contracts (S₁.1 v1.1 06.3, 07). Imports only contracts.common, s1_common, f04_public, f05 (L1).

P1: EngineProfile (written by F05) and CompilerBindingView (the only F05 view of a binding, carrier T20).
P3: ModelRequest, ProviderRequestRecord (T19), DirectionResultDocument, ModelEvidence, InvocationEvidenceView (T20),
LiveSweepRecord. Nothing here carries a wall clock, an approval, a credential or a call protocol entry.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints

from pydantic import model_validator

from .common import ContentHash, ErrorRecord, Frozen, StableId, Text, Tick
from .f05 import SweepDirection, SweepOutput, TargetAssessment, TerminationRecord, TraceStep
from .s1_common import ContentRef, Label, VersionedId, ui

Instructions = Annotated[Text, StringConstraints(min_length=1, max_length=40000)]


class TextPolicy(str, Enum):
    """Declared profile condition for display texts in the engine input; not an anonymisation (v1.1 06.3, MI-09)."""

    FULL_PUBLIC_DECLARATION = "FULL_PUBLIC_DECLARATION"
    OMIT_OPTIONAL_DISPLAY_LABELS = "OMIT_OPTIONAL_DISPLAY_LABELS"


class EngineProfile(Frozen):
    """Type engine_profile (writer F05). SFE style: mandate, laws, falsifiers — one text per direction."""

    id: VersionedId
    purpose: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    forward_instructions: Annotated[Instructions, Field(json_schema_extra=ui(2, "textarea", "instructions"))]
    inverse_instructions: Annotated[Instructions, Field(json_schema_extra=ui(3, "textarea", "instructions"))]
    input_projection_version: Literal["eip/1"] = "eip/1"
    text_policy: Annotated[TextPolicy, Field(json_schema_extra=ui(4, "select"))]
    output_document_version: Literal["cira.direction_result/1.0.0"] = "cira.direction_result/1.0.0"
    reference_policy: Literal["STRICT_OBSERVED_AND_OWN_TRACE"] = "STRICT_OBSERVED_AND_OWN_TRACE"
    merge_capability: Annotated[bool, Field(json_schema_extra=ui(5, "checkbox"))] = False


class CompilerBindingView(Frozen):
    """The only part of an execution binding F05 may see (T20): no endpoint, no credential, no limits."""

    binding_hash: ContentHash
    family_id: str
    model_id: str
    parameters: dict[str, Any]
    profile: ContentRef


class EngineProfileInput(Frozen):
    id: Annotated[str | None, Field(pattern=r"^[a-z]+:[a-z0-9][a-z0-9_.:/\-]{0,190}$",
                                    json_schema_extra=ui(0, "text", "identity",
                                                         help="empty: new profile; existing id: new revision"))] = None
    purpose: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    forward_instructions: Annotated[Instructions, Field(json_schema_extra=ui(2, "textarea", "instructions"))]
    inverse_instructions: Annotated[Instructions, Field(json_schema_extra=ui(3, "textarea", "instructions"))]
    text_policy: Annotated[TextPolicy, Field(json_schema_extra=ui(4, "select"))] = \
        TextPolicy.OMIT_OPTIONAL_DISPLAY_LABELS  # v1.1 A.2 (OD-12.a): new profiles start with the narrower policy
    merge_capability: Annotated[bool, Field(json_schema_extra=ui(5, "checkbox"))] = False


# ---- P3: model request (v1.1 07.3) ------------------------------------------------------------------------------
DIRECTION_RESULT_VERSION = "cira.direction_result/1.0.0"


class MessagePart(Frozen):
    """One message part. Data strings travel only in DATA_JSON parts, never inside instruction text (07.1)."""

    role: Literal["system", "user"]
    kind: Literal["INSTRUCTION", "DATA_JSON"]
    content: Annotated[str, StringConstraints(min_length=1, max_length=4_000_000)]


class ModelRequest(Frozen):
    """Everything that is model-effective — and nothing else (no ids, hashes, correlation, credentials)."""

    family_id: str
    model_id: str
    messages: tuple[MessagePart, ...]
    parameters: dict[str, Any]
    output_schema_semantics: Literal["cira.direction_result/1.0.0"] = "cira.direction_result/1.0.0"


class CallCorrelation(Frozen):
    experiment_id: StableId
    cell_id: StableId | None = None
    direction: SweepDirection
    tick: Tick
    attempt: Annotated[int, Field(ge=0)]


class ProviderRequestRecord(Frozen):
    """Type provider_request (writer F05, carrier T19). `request_hash` = H₁('model_request', ModelRequest) and does
    not contain the correlation (L5′: equal public bundles ⇒ equal request hashes)."""

    correlation: CallCorrelation
    binding_hash: ContentHash
    profile: ContentRef
    engine_input_hash: ContentHash
    model_request: ModelRequest
    request_hash: ContentHash


# ---- P3: direction result document (v1.1 07.4) ------------------------------------------------------------------
class ProposalDraftDoc(Frozen):
    proposal_id: StableId
    subject_refs: tuple[StableId, ...]
    description_from_engine: Text


class DirectionResultDocument(Frozen):
    """What a model must return for exactly one direction. Strict: no extra keys, no coercion, no default step ids."""

    document_version: Literal["cira.direction_result/1.0.0"]
    direction: SweepDirection
    output: SweepOutput
    trace: tuple[TraceStep, ...]
    termination: TerminationRecord
    target_assessment: tuple[TargetAssessment, ...] | None = None
    proposals: tuple[ProposalDraftDoc, ...] = ()
    merged: SweepOutput | None = None

    @model_validator(mode="after")
    def _direction(self) -> "DirectionResultDocument":
        if self.direction is SweepDirection.FORWARD and (self.target_assessment is not None or self.proposals):
            raise ValueError("a FORWARD document carries neither target_assessment nor proposals (T08)")
        if self.direction is SweepDirection.INVERSE and self.target_assessment is None:
            raise ValueError("an INVERSE document needs target_assessment")
        return self


# ---- P3: execution evidence visible to F05 (v1.1 07.5, carrier T20) ------------------------------------------------
class ModelEvidence(Frozen):
    """Per direction and attempt, immutable. Never derived from an IMPORT engine_version (07.5)."""

    requested_model_id: str
    reported_model_id: str  # provider string, or "UNKNOWN" / "NOT_APPLICABLE"
    evidence_kind: Literal["PINNED_ATTESTED", "CLAIM_REPORTED", "NOT_REPORTED", "FIXTURE_STATIC",
                           "IMPORTED_METADATA"]


ResponseKind = Literal["RECEIVED", "NO_RESPONSE", "REJECTED_BEFORE_SEND", "SEND_UNCERTAIN"]
Finish = Literal["STOP", "LENGTH", "CONTENT_FILTER", "UNKNOWN", "NOT_APPLICABLE"]


class InvocationEvidenceView(Frozen):
    """T20: what F05 learns about one invocation — no wall clock, no approval, no credential, no call protocol."""

    response_kind: ResponseKind
    raw_ref: ContentRef | None = None
    finish: Finish = "NOT_APPLICABLE"
    model_evidence: ModelEvidence | None = None
    semantic_error: ErrorRecord | None = None

    @model_validator(mode="after")
    def _inv(self) -> "InvocationEvidenceView":
        if (self.response_kind == "RECEIVED") != (self.raw_ref is not None):
            raise ValueError("raw_ref is required exactly for RECEIVED")
        if self.response_kind == "REJECTED_BEFORE_SEND" and self.model_evidence is not None:
            raise ValueError("no model evidence without a send")
        if self.response_kind != "RECEIVED" and self.semantic_error is None:
            raise ValueError("a non-RECEIVED invocation carries its error")
        return self


Disposition = Literal["ACCEPTED", "REJECTED_OUTPUT", "REJECTED_EVIDENCE", "REJECTED_CAPABILITY", "REFUSED",
                      "NOT_SENT", "NO_RESULT", "UNCERTAIN"]
Validation = Literal["VALID", "EVIDENCE_INVALID", "OUTPUT_INVALID", "CAPABILITY_VIOLATION", "NOT_APPLICABLE"]


class LiveSweepRecord(Frozen):
    """Type live_sweep_record (writer F05): exactly one per LIVE direction and attempt, linked to the unchanged S₀
    SweepRun by `sweep_id` (C-16)."""

    correlation: CallCorrelation
    sweep_id: StableId
    binding_hash: ContentHash
    request_hash: ContentHash | None = None
    response_kind: ResponseKind
    model_evidence: ModelEvidence | None = None
    disposition: Disposition
    validation: Validation
    violations: tuple[tuple[str, str], ...] = ()
    raw_ref: ContentRef | None = None
