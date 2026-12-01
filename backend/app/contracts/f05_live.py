"""F05 LIVE contracts (S₁.1 v1.1 06.3, 07). Imports only contracts.common, s1_common (and later f04_public, f05).

P1: EngineProfile (written by F05) and CompilerBindingView (the only F05 view of a binding, carrier T20).
ModelRequest, ProviderRequestRecord, DirectionResultDocument, LiveSweepRecord, InvocationEvidenceView follow in P3.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints

from .common import ContentHash, Frozen, Text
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
