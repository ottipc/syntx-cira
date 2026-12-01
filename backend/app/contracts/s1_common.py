"""Shared S₁ contract types (v1.1 05.1). Imports only core and contracts.common; S₀ types stay unchanged."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, Frozen, Rational, SchemaVersion, StableId, Text


class VersionedId(Frozen):
    id: StableId
    revision: Annotated[int, Field(ge=0)]

    def key(self) -> str:
        return f"{self.id}:r{self.revision}"


class ContentRef(Frozen):
    """Reference to stored content. `locator` resolves it in the CAS and never enters a scientific hash."""

    artifact_type: str
    schema_version: SchemaVersion
    content_hash: ContentHash
    locator: StableId


def scientific(ref: ContentRef) -> tuple[str, str, str]:
    """The part of a reference that may enter scientific hashes (SR-04)."""
    return (ref.artifact_type, ref.schema_version, ref.content_hash)


class Tri(str, Enum):
    YES = "YES"
    NO = "NO"
    UNKNOWN = "UNKNOWN"


class SignedRational(Frozen):
    """Signed exact rational for differences (SR-05); S₀ `Rational` stays non-negative."""

    sign: Literal[-1, 0, 1]
    magnitude: Rational

    @model_validator(mode="after")
    def _zero(self) -> "SignedRational":
        if (self.sign == 0) != (self.magnitude.n == 0):
            raise ValueError("sign = 0 ⇔ magnitude = 0")
        return self


class DatasetOrigin(str, Enum):
    """Origin class of a dataset (v1.1 09.7). Distinct from the S₀ provenance enum DataOrigin (C-32)."""

    SYNTHETIC = "SYNTHETIC"
    CUSTOMER = "CUSTOMER"


TIME_DOMAIN_KEY = "x-cira-time-domain"
# Contracts stay clock-free (TX08): timestamps are UTC ISO-8601 strings produced by execution/clock.py.
_ISO_UTC = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?Z$"
ExecTime = Annotated[str, StringConstraints(pattern=_ISO_UTC), Field(json_schema_extra={TIME_DOMAIN_KEY: "T_exec"})]
ConfigTime = Annotated[str, StringConstraints(pattern=_ISO_UTC), Field(json_schema_extra={TIME_DOMAIN_KEY: "T_cfg"})]


# ---- UI annotations for schema-driven forms (v1.1 14.3, INV-24) -------------------------------------------
UI_KEY = "x-cira-ui"
Widget = Literal["text", "textarea", "select", "secret", "json", "ref-picker", "path-picker", "number", "checkbox",
                 "list"]
REF_KINDS = frozenset({"provider", "model", "parameter_set", "profile", "binding", "credential", "snapshot",
                       "source", "mapping", "definition", "experiment_config", "approval", "series",
                       "definition:TOPOLOGY", "definition:GOVERNANCE", "definition:SCENARIO", "definition:ANNOTATIONS",
                       "definition:OBSERVATION_CONFIG", "definition:TARGET", "definition:WEIGHT_SET"})
WIDGETS = frozenset(Widget.__args__)  # type: ignore[attr-defined]


def ui(order: int, widget: str, group: str = "main", ref_kind: str | None = None,
       help: str | None = None) -> dict[str, Any]:  # noqa: A002
    """`json_schema_extra` for a form field: purely presentational, never semantics."""
    d: dict[str, Any] = {"order": order, "widget": widget, "group": group}
    if ref_kind is not None:
        d["ref_kind"] = ref_kind
    if help is not None:
        d["help"] = help
    return {UI_KEY: d}


Endpoint = Annotated[str, StringConstraints(pattern=r"^https?://[A-Za-z0-9.\-\[\]:]+(/[^\s]*)?$", max_length=2048)]
Label = Annotated[Text, StringConstraints(min_length=1, max_length=200)]
