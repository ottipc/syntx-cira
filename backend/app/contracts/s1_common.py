"""Shared S₁ contract types (v1.1 05.1). Imports only core and contracts.common; S₀ types stay unchanged."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from .common import ContentHash, Frozen, Rational, SchemaVersion, StableId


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
