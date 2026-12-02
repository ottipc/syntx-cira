"""F10 DATA contracts (S₁.1 v1.1 09). The canonical JSON is exactly the serialisation of the S₀ definition contracts;
F10 adds only sources, mappings, revision records, validation reports, snapshots and intake events."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, ErrorRecord, Frozen, StableId, Text
from .s1_common import ConfigTime, ContentRef, DatasetOrigin, ExecTime, Label, VersionedId, ui


class DefinitionKind(str, Enum):
    TOPOLOGY = "TOPOLOGY"
    GOVERNANCE = "GOVERNANCE"
    SCENARIO = "SCENARIO"
    ANNOTATIONS = "ANNOTATIONS"
    OBSERVATION_CONFIG = "OBSERVATION_CONFIG"
    TARGET = "TARGET"
    WEIGHT_SET = "WEIGHT_SET"


# (native artifact type, native writer field, id field in the native payload) — v1.1 09.6, C-02
NATIVE: dict[DefinitionKind, tuple[str, str, str | None]] = {
    DefinitionKind.TOPOLOGY: ("topology_definition", "F01", "topology_id"),
    DefinitionKind.GOVERNANCE: ("governance_definition", "F02", "governance_id"),
    DefinitionKind.SCENARIO: ("scenario_definition", "F03", "scenario_id"),
    DefinitionKind.ANNOTATIONS: ("consistency_annotation_set", "F03", None),
    DefinitionKind.OBSERVATION_CONFIG: ("observation_config", "F04", "config_id"),
    DefinitionKind.TARGET: ("target_definition", "F04", "target_id"),
    DefinitionKind.WEIGHT_SET: ("weight_set", "F06", "weight_set_id"),
}
K = DefinitionKind
# REF = content reference inside the payload, VAL = binding only through a validator (v1.1 09.6, C-23)
DEPENDS_ON: dict[DefinitionKind, tuple[tuple[DefinitionKind, Literal["REF", "VAL"]], ...]] = {
    K.TOPOLOGY: (), K.GOVERNANCE: ((K.TOPOLOGY, "REF"),),
    K.SCENARIO: ((K.TOPOLOGY, "REF"), (K.GOVERNANCE, "REF")), K.ANNOTATIONS: ((K.SCENARIO, "REF"),),
    K.OBSERVATION_CONFIG: ((K.TOPOLOGY, "VAL"), (K.GOVERNANCE, "VAL")),
    K.TARGET: ((K.TOPOLOGY, "VAL"), (K.GOVERNANCE, "VAL"), (K.OBSERVATION_CONFIG, "VAL")),
    K.WEIGHT_SET: ((K.TOPOLOGY, "VAL"),),
}
ORDER: tuple[DefinitionKind, ...] = (K.TOPOLOGY, K.GOVERNANCE, K.SCENARIO, K.ANNOTATIONS, K.OBSERVATION_CONFIG,
                                     K.TARGET, K.WEIGHT_SET)
REF_FIELDS: dict[DefinitionKind, dict[DefinitionKind, str]] = {
    K.GOVERNANCE: {K.TOPOLOGY: "topology_ref"},
    K.SCENARIO: {K.TOPOLOGY: "topology_ref", K.GOVERNANCE: "governance_ref"},
    K.ANNOTATIONS: {K.SCENARIO: "scenario_ref"},
}


# ---- sources ----------------------------------------------------------------------------------------------
class SourceSnapshot(Frozen):
    """Type source_snapshot (F10): the uploaded bytes, immutable."""

    format: Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,31}$")]
    size_bytes: Annotated[int, Field(ge=0)]
    body_sha256: ContentHash
    body_b64: str
    label: Label
    origin: DatasetOrigin
    uploaded_at: ExecTime


class ParseLimits(Frozen):
    max_bytes: Annotated[int, Field(ge=1)] = 10_485_760
    max_depth: Annotated[int, Field(ge=1)] = 64
    max_nodes: Annotated[int, Field(ge=1)] = 1_000_000


# ---- mapping ----------------------------------------------------------------------------------------------
NullPolicy = Literal["REJECT", "EXPLICIT_UNKNOWN", "NOT_APPLICABLE_IF_DECLARED"]
PathText = Annotated[str, StringConstraints(min_length=1, max_length=500)]


class FieldRule(Frozen):
    target_path: Annotated[PathText, Field(json_schema_extra=ui(1, "text", help="field in the canonical element"))]
    source_path: Annotated[PathText | None, Field(json_schema_extra=ui(2, "path-picker",
                                                                       help="$ = document, @ = element"))] = None
    transform: Annotated[str, Field(json_schema_extra=ui(3, "select"))] = "identity"
    args: Annotated[dict[str, Any], Field(json_schema_extra=ui(4, "json"))] = {}
    null_policy: Annotated[NullPolicy, Field(json_schema_extra=ui(5, "select"))] = "REJECT"
    required: Annotated[bool, Field(json_schema_extra=ui(6, "checkbox"))] = True


class CollectionRule(Frozen):
    target_collection: Annotated[PathText, Field(json_schema_extra=ui(1, "text",
                                                                      help="e.g. topology.nodes or attributes"))]
    source_iterator: Annotated[PathText, Field(json_schema_extra=ui(2, "path-picker", help="e.g. $.assets[*]"))]
    key_rule: Annotated[FieldRule, Field(json_schema_extra=ui(3, "json"))]
    fields: Annotated[tuple[FieldRule, ...], Field(json_schema_extra=ui(4, "list"))] = ()
    children: Annotated[tuple["CollectionRule", ...], Field(json_schema_extra=ui(5, "list",
                                                                                help="nested collections"))] = ()


TargetKind = Literal["TOPOLOGY", "GOVERNANCE", "SCENARIO", "ANNOTATIONS", "OBSERVATION_CONFIG", "TARGET", "WEIGHT_SET"]


class MappingSpec(Frozen):
    """Type mapping_spec (F10): declarative source → canonical mapping, revisioned."""

    id: VersionedId
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    source_format: Annotated[str, Field(json_schema_extra=ui(2, "select"))]
    targets: Annotated[tuple[TargetKind, ...], Field(min_length=1, json_schema_extra=ui(3, "list"))]
    collections: Annotated[tuple[CollectionRule, ...], Field(json_schema_extra=ui(4, "list"))] = ()
    scalars: Annotated[tuple[FieldRule, ...], Field(json_schema_extra=ui(5, "list"))] = ()
    unmapped_policy: Annotated[Literal["REPORT", "REJECT"], Field(json_schema_extra=ui(6, "select"))] = "REPORT"


class MappingSpecInput(Frozen):
    id: Annotated[StableId | None, Field(json_schema_extra=ui(0, "text", "identity",
                                                              help="empty: new mapping; existing id: new revision"))] = None
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    source_format: Annotated[str, Field(json_schema_extra=ui(2, "select"))] = "json"
    targets: Annotated[tuple[TargetKind, ...], Field(min_length=1, json_schema_extra=ui(3, "list"))]
    collections: Annotated[tuple[CollectionRule, ...], Field(json_schema_extra=ui(4, "list"))] = ()
    scalars: Annotated[tuple[FieldRule, ...], Field(json_schema_extra=ui(5, "list"))] = ()
    unmapped_policy: Annotated[Literal["REPORT", "REJECT"], Field(json_schema_extra=ui(6, "select"))] = "REPORT"


Disposition = Literal["MAPPED", "EXCLUDED", "UNMAPPED", "AMBIGUOUS", "LOSSY_DECLARED"]


class MappingResult(Frozen):
    """Result of a mapping run; the canonical part holds S₀ definition payloads (JSON) per kind."""

    canonical: dict[str, Any]
    dispositions: tuple[tuple[str, Disposition], ...]
    errors: tuple[ErrorRecord, ...]
    preview: bool = False


# ---- validation -------------------------------------------------------------------------------------------
class RuleResult(Frozen):
    rule_id: str
    result: Literal["PASS", "FAIL", "REVIEW", "NOT_APPLICABLE"]
    evidence: Text = ""
    path: str = "$"


class CompatibilityResult(Frozen):
    base: ContentRef
    base_kind: DefinitionKind
    binding: Literal["REF", "VAL"]
    result: Literal["COMPATIBLE", "INCOMPATIBLE", "UNVERIFIED"]
    violations: tuple[Text, ...] = ()


class WeightValidation(Frozen):
    structure: Literal["VALID", "INVALID"]
    mass: Literal["POSITIVE", "ZERO", "NOT_APPLICABLE"]
    explicit_weights: int
    applicable_attributes: int
    total_mass_n: int
    total_mass_d: int
    problems: tuple[Text, ...] = ()


class ValidationReport(Frozen):
    """Type validation_report (F10)."""

    subject: ContentRef
    kind: DefinitionKind
    validator_versions: tuple[tuple[str, str], ...]
    s0_results: tuple[RuleResult, ...]
    data_results: tuple[RuleResult, ...]
    compatibility: tuple[CompatibilityResult, ...]
    weight_validation: WeightValidation | None = None
    status: Literal["VALID", "INVALID", "REVIEW"]


# ---- definitions ------------------------------------------------------------------------------------------
DefinitionStatus = Literal["DRAFT", "VALID", "INVALID", "REVIEW", "FROZEN", "STALE_BASE", "RETIRED"]


class DefinitionRevision(Frozen):
    """Type definition_revision (F10). Status changes are new records of the same logical key; the content of a
    revision never changes (a new content is a new revision)."""

    kind: DefinitionKind
    id: VersionedId
    parent_revision: Annotated[int, Field(ge=0)] | None = None
    native_ref: ContentRef
    origin: DatasetOrigin
    derivation: Literal["AUTHORED", "FROM_FIXTURE", "FROM_SNAPSHOT", "FROM_MAPPING", "FROM_REVISION"]
    derived_from: ContentRef | None = None
    bases: tuple[CompatibilityResult, ...] = ()
    validation: ContentRef | None = None
    status: DefinitionStatus
    frozen_at: ConfigTime | None = None
    frozen_note: Text | None = None

    @model_validator(mode="after")
    def _frozen(self) -> "DefinitionRevision":
        if (self.status == "FROZEN") != (self.frozen_at is not None) and self.status != "RETIRED":
            raise ValueError("frozen_at is set exactly for FROZEN revisions")
        return self


class DefinitionSet(Frozen):
    topology: ContentRef
    governance: ContentRef
    scenario: ContentRef
    observation_config: ContentRef
    target: ContentRef
    weight_set: ContentRef
    annotations: ContentRef | None = None
    revisions: tuple[tuple[DefinitionKind, VersionedId], ...]
    closure: Literal["CLOSED", "OPEN_DEPENDENCY", "STALE"]
    problems: tuple[Text, ...] = ()
    origin: DatasetOrigin
    set_hash: ContentHash


class DatasetSnapshot(Frozen):
    """Type dataset_snapshot (F10): frozen, closed definition set with its sources and mappings."""

    snapshot_hash: ContentHash
    label: Label
    definitions: DefinitionSet
    sources: tuple[ContentRef, ...] = ()
    mappings: tuple[ContentRef, ...] = ()
    fixture_basis: tuple[StableId, ...] | None = None
    baseline_pin: str | None = None
    created_at: ConfigTime


class DatasetUseView(Frozen):
    """Carrier T36 (F10 → F08): no snapshot content."""

    snapshot_hash: ContentHash
    origin: DatasetOrigin
    definition_status_ok: bool


class IntakeEvent(Frozen):
    """Type intake_event (F10)."""

    intake_id: StableId
    seq: Annotated[int, Field(ge=0)]
    status: Literal["CREATED", "UPLOADED", "PARSED", "MAPPED", "VALIDATED", "DEFINITIONS_CREATED", "CANCELLED",
                    "FAILED"]
    source: ContentRef | None = None
    mapping: ContentRef | None = None
    result_definitions: tuple[ContentRef, ...] = ()
    dispositions: tuple[tuple[str, Disposition], ...] = ()
    errors: tuple[ErrorRecord, ...] = ()
    at: ExecTime


# ---- inputs -----------------------------------------------------------------------------------------------
class SourceInput(Frozen):
    format: Annotated[str, Field(json_schema_extra=ui(1, "select"))] = "json"
    label: Annotated[Label, Field(json_schema_extra=ui(2, "text"))]
    origin: Annotated[DatasetOrigin, Field(json_schema_extra=ui(3, "select",
                                                                help="CUSTOMER unless the data is synthetic"))] = \
        DatasetOrigin.CUSTOMER
    body_b64: Annotated[str, Field(min_length=1, json_schema_extra=ui(4, "textarea", help="file content, base64"))]


class DefinitionInput(Frozen):
    kind: Annotated[DefinitionKind, Field(json_schema_extra=ui(1, "select"))]
    payload: Annotated[dict[str, Any] | None, Field(json_schema_extra=ui(2, "json"))] = None
    origin: Annotated[DatasetOrigin | None, Field(json_schema_extra=ui(3, "select"))] = None
    derive_from_fixture: Annotated[str | None, Field(json_schema_extra=ui(4, "text"))] = None
    derive_from_revision: Annotated[VersionedId | None, Field(json_schema_extra=ui(5, "ref-picker",
                                                                                  ref_kind="definition"))] = None
    library_id: Annotated[StableId | None, Field(json_schema_extra=ui(6, "text", help="only for ANNOTATIONS"))] = None


class ValidateInput(Frozen):
    revision: Annotated[int | None, Field(ge=0, json_schema_extra=ui(1, "number"))] = None
    bases: Annotated[dict[DefinitionKind, VersionedId], Field(json_schema_extra=ui(2, "json"))] = {}


class FreezeInput(Frozen):
    revision: Annotated[int, Field(ge=0, json_schema_extra=ui(1, "number"))]
    note: Annotated[Text | None, Field(max_length=2000, json_schema_extra=ui(2, "textarea"))] = None


class SnapshotInput(Frozen):
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    definitions: Annotated[dict[DefinitionKind, VersionedId], Field(json_schema_extra=ui(2, "json"))]
    sources: Annotated[tuple[ContentHash, ...], Field(json_schema_extra=ui(3, "list", ref_kind="source"))] = ()
    mappings: Annotated[tuple[VersionedId, ...], Field(json_schema_extra=ui(4, "list", ref_kind="mapping"))] = ()


class ThetaPreviewInput(Frozen):
    definitions: Annotated[dict[DefinitionKind, VersionedId], Field(json_schema_extra=ui(1, "json"))]
    max_ticks: Annotated[int | None, Field(ge=1, json_schema_extra=ui(2, "number"))] = None


class IntakeInput(Frozen):
    source: Annotated[ContentHash, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="source"))]
    mapping: Annotated[VersionedId, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="mapping"))]


class MappingPreviewInput(Frozen):
    source: Annotated[ContentHash, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="source"))]
    revision: Annotated[int | None, Field(ge=0, json_schema_extra=ui(2, "number"))] = None
    sample: Annotated[int, Field(ge=1, le=1000, json_schema_extra=ui(3, "number"))] = 50


class ThetaTick(Frozen):
    tick: Annotated[int, Field(ge=0)]
    known: int
    unknown: int
    not_applicable: int
    bundle: Literal["AVAILABLE", "CONTEXT_INCOMPLETE"]
    serialization_profile: str | None = None
    observations_used: int | None = None
    bytes_used: int | None = None
    m06_projection_n: int | None = None
    m06_projection_d: int | None = None


class PreviewLimits(Frozen):
    """The limits the preview was computed under (PreviewEnvelope.limits, v1.1 14.1; T-5 / ADR-S1-09 #5)."""

    max_nodes: int
    max_ticks: int


class ThetaPreview(Frozen):
    """Preview, never persisted, never sent to F05/F08 (v1.1 09.8)."""

    kind: Literal["PREVIEW"] = "PREVIEW"
    limits: PreviewLimits | None = None
    visible_nodes: tuple[StableId, ...]
    observable_attributes: int
    ticks: tuple[ThetaTick, ...]
    target_validity: Literal["VALID", "INVALID", "NOT_APPLICABLE"]
    target_problems: tuple[Text, ...] = ()
