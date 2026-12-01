"""F08 AI configuration contracts (S₁.1 v1.1 06.3). Imports only contracts.common, s1_common, f05_live.

Every object is an immutable revision. Settings and parameter values are validated against the JSON schema of the
provider family (plugin); unset parameter values are absent — there are no hidden defaults.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, Frozen, SemVer, StableId
from .s1_common import ConfigTime, ContentRef, Endpoint, Label, Tri, VersionedId, ui

FamilyId = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,63}$")]
ModelIdText = Annotated[str, StringConstraints(min_length=1, max_length=256)]
HeaderName = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9-]{1,64}$")]
TokenCount = Annotated[int, Field(ge=1, le=10_000_000)]


class ProviderConfig(Frozen):
    """Type provider_config (F08): endpoint, auth scheme and family settings of one provider."""

    id: VersionedId
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    family_id: Annotated[FamilyId, Field(json_schema_extra=ui(2, "select"))]
    plugin_version: SemVer
    endpoint: Annotated[Endpoint, Field(json_schema_extra=ui(3, "text"))]
    endpoint_class: Annotated[Literal["PUBLIC_API", "SELF_HOSTED"], Field(json_schema_extra=ui(4, "select"))]
    auth_scheme: Annotated[Literal["BEARER", "HEADER_KEY", "NONE"], Field(json_schema_extra=ui(5, "select"))]
    auth_header_name: Annotated[HeaderName | None, Field(json_schema_extra=ui(6, "text"))] = None
    settings: Annotated[dict[str, Any], Field(json_schema_extra=ui(7, "json", "family"))]
    customer_data_allowed: Annotated[bool, Field(json_schema_extra=ui(8, "checkbox", "data",
                                                                     help="only if legally cleared (T-7)"))] = False
    rate_limit_rpm: Annotated[int | None, Field(ge=1, json_schema_extra=ui(9, "number", "limits"))] = None
    rate_limit_tpm: Annotated[int | None, Field(ge=1, json_schema_extra=ui(10, "number", "limits"))] = None

    @model_validator(mode="after")
    def _auth(self) -> "ProviderConfig":
        if (self.auth_scheme == "HEADER_KEY") != (self.auth_header_name is not None):
            raise ValueError("auth_header_name is required exactly for auth_scheme HEADER_KEY")
        if self.endpoint_class == "PUBLIC_API" and not self.endpoint.startswith("https://"):
            raise ValueError("a PUBLIC_API endpoint must use https")
        return self


class ModelConfig(Frozen):
    """Type model_config (F08). `model_id` is the provider's original string, unencoded."""

    id: VersionedId
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    provider: Annotated[VersionedId, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="provider"))]
    model_id: Annotated[ModelIdText, Field(json_schema_extra=ui(3, "text"))]
    pinning: Annotated[Literal["PINNED", "ALIAS", "UNKNOWN"], Field(json_schema_extra=ui(4, "select"))]
    context_window_tokens: Annotated[TokenCount | Literal["UNKNOWN"], Field(json_schema_extra=ui(5, "number"))]
    max_output_tokens: Annotated[TokenCount | Literal["UNKNOWN"], Field(json_schema_extra=ui(6, "number"))]
    context_bound: Annotated[Literal["DECLARED_BY_PROVIDER", "LOCAL_TOKENIZER", "NONE"],
                             Field(json_schema_extra=ui(7, "select"))]
    settings: Annotated[dict[str, Any], Field(json_schema_extra=ui(8, "json", "family"))]

    @model_validator(mode="after")
    def _bound(self) -> "ModelConfig":
        if self.context_bound == "DECLARED_BY_PROVIDER" and self.context_window_tokens == "UNKNOWN":
            raise ValueError("DECLARED_BY_PROVIDER needs a declared context_window_tokens")
        return self


class ParameterSet(Frozen):
    """Type parameter_set (F08): values validated against the family's parameter schema; absent = not set."""

    id: VersionedId
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    family_id: Annotated[FamilyId, Field(json_schema_extra=ui(2, "select"))]
    values: Annotated[dict[str, Any], Field(json_schema_extra=ui(3, "json", "family"))]


class CredentialStatus(str, Enum):
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"


class CredentialRef(Frozen):
    """Type credential_ref (F08): metadata only; the secret lives in the vault and is never part of an artifact."""

    id: StableId
    provider: StableId
    alias: Label
    secret_version: Annotated[int, Field(ge=1)]
    status: CredentialStatus
    created_at: ConfigTime


class ExecutionBinding(Frozen):
    """Type execution_binding (F08): sealed combination of fixed revisions. The credential version is not part of
    `binding_hash` (rotation changes no scientific condition, but needs a new run approval)."""

    binding_hash: ContentHash
    provider: ContentRef
    model: ContentRef
    parameters: ContentRef
    profile: ContentRef
    credential: StableId | None
    credential_version: Annotated[int, Field(ge=1)] | None
    plugin_family: FamilyId
    plugin_version: SemVer
    transport_max_sends: Annotated[int, Field(ge=1, le=3)] = 3

    @model_validator(mode="after")
    def _cred(self) -> "ExecutionBinding":
        if (self.credential is None) != (self.credential_version is None):
            raise ValueError("credential and credential_version go together")
        return self


class LevelState(str, Enum):
    READY = "READY"
    NOT_READY = "NOT_READY"
    UNKNOWN = "UNKNOWN"
    NOT_EVALUATED = "NOT_EVALUATED"


class ReadinessLevel(Frozen):
    level: Literal["R0", "R1", "R2", "R3", "R4"]
    state: LevelState
    reasons: tuple[str, ...] = ()


class ReadinessReport(Frozen):
    """Preview, never persisted, never a permit (v1.1 06.6, 14.1)."""

    kind: Literal["PREVIEW"] = "PREVIEW"
    binding_hash: ContentHash
    levels: tuple[ReadinessLevel, ...]
    send_permitted: Literal[False] = False


class ProbeResult(Frozen):
    """Result of a metadata probe (no content is sent; v1.1 06.2)."""

    state: LevelState
    reasons: tuple[str, ...] = ()
    models: tuple[str, ...] = ()


class ProviderCapabilities(Frozen):
    """What a provider family declares about itself (v1.1 06.2); UNKNOWN is a value, not a gap."""

    supports_seed: Tri
    reports_resolved_model: Tri
    stateless_by_contract: Tri
    json_mode: Tri
    declares_context_window: Tri


# ---- form inputs (what the UI submits; the server adds id revision and plugin version) ----------------------
OptionalId = Annotated[StableId | None, Field(json_schema_extra=ui(0, "text", "identity",
                                                                    help="empty: new object; existing id: new revision"))]


class ProviderConfigInput(Frozen):
    id: OptionalId = None
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    family_id: Annotated[FamilyId, Field(json_schema_extra=ui(2, "select"))]
    endpoint: Annotated[Endpoint, Field(json_schema_extra=ui(3, "text"))]
    endpoint_class: Annotated[Literal["PUBLIC_API", "SELF_HOSTED"], Field(json_schema_extra=ui(4, "select"))]
    auth_scheme: Annotated[Literal["BEARER", "HEADER_KEY", "NONE"], Field(json_schema_extra=ui(5, "select"))]
    auth_header_name: Annotated[HeaderName | None, Field(json_schema_extra=ui(6, "text"))] = None
    settings: Annotated[dict[str, Any], Field(json_schema_extra=ui(7, "json", "family"))] = {}
    customer_data_allowed: Annotated[bool, Field(json_schema_extra=ui(8, "checkbox", "data",
                                                                     help="only if legally cleared (T-7)"))] = False
    rate_limit_rpm: Annotated[int | None, Field(ge=1, json_schema_extra=ui(9, "number", "limits"))] = None
    rate_limit_tpm: Annotated[int | None, Field(ge=1, json_schema_extra=ui(10, "number", "limits"))] = None


class ModelConfigInput(Frozen):
    id: OptionalId = None
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    provider: Annotated[VersionedId, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="provider"))]
    model_id: Annotated[ModelIdText, Field(json_schema_extra=ui(3, "text"))]
    pinning: Annotated[Literal["PINNED", "ALIAS", "UNKNOWN"], Field(json_schema_extra=ui(4, "select"))]
    context_window_tokens: Annotated[TokenCount | Literal["UNKNOWN"], Field(json_schema_extra=ui(5, "number"))]
    max_output_tokens: Annotated[TokenCount | Literal["UNKNOWN"], Field(json_schema_extra=ui(6, "number"))]
    context_bound: Annotated[Literal["DECLARED_BY_PROVIDER", "LOCAL_TOKENIZER", "NONE"],
                             Field(json_schema_extra=ui(7, "select"))]
    settings: Annotated[dict[str, Any], Field(json_schema_extra=ui(8, "json", "family"))] = {}


class ParameterSetInput(Frozen):
    id: OptionalId = None
    label: Annotated[Label, Field(json_schema_extra=ui(1, "text"))]
    family_id: Annotated[FamilyId, Field(json_schema_extra=ui(2, "select"))]
    values: Annotated[dict[str, Any], Field(json_schema_extra=ui(3, "json", "family"))] = {}


class CredentialInput(Frozen):
    provider: Annotated[StableId, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="provider"))]
    alias: Annotated[Label, Field(json_schema_extra=ui(2, "text"))]
    secret: Annotated[str, Field(min_length=1, max_length=8192, json_schema_extra=ui(3, "secret"))]


class CredentialRotateInput(Frozen):
    secret: Annotated[str, Field(min_length=1, max_length=8192, json_schema_extra=ui(1, "secret"))]


class BindingInput(Frozen):
    provider: Annotated[VersionedId, Field(json_schema_extra=ui(1, "ref-picker", ref_kind="provider"))]
    model: Annotated[VersionedId, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="model"))]
    parameters: Annotated[VersionedId, Field(json_schema_extra=ui(3, "ref-picker", ref_kind="parameter_set"))]
    profile: Annotated[VersionedId, Field(json_schema_extra=ui(4, "ref-picker", ref_kind="profile"))]
    credential: Annotated[StableId | None, Field(json_schema_extra=ui(5, "ref-picker", ref_kind="credential"))] = None


class ProbeInput(Frozen):
    revision: Annotated[int | None, Field(ge=0, json_schema_extra=ui(1, "number"))] = None
    credential: Annotated[StableId | None, Field(json_schema_extra=ui(2, "ref-picker", ref_kind="credential"))] = None
