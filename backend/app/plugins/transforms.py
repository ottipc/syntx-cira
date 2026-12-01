"""Mapping transforms (S₁.1 v1.1 09.3). Pure and deterministic; arguments are validated against the transform's form
model (UI schema and server validation from the same model)."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
from typing import Annotated, Any, Literal

from pydantic import Field

from ..contracts.s1_common import ui
from .base import FormModel


class TransformError(ValueError):
    """A value cannot be transformed (mapped as error, never silently repaired)."""


@dataclass
class MappingContext:
    root: Any
    element: Any = None
    parents: tuple[Any, ...] = ()
    pseudonym: Callable[[str, str], str] | None = None
    read: Callable[[str], Any] | None = field(default=None, repr=False)  # resolves "$…" / "@…" for id_compose


_ID_OK = re.compile(r"[a-z0-9_.\-]")


def escape_local(text: str) -> str:
    """v1.1 04.1: characters outside [a-z0-9_.-] are written as ~<hex>; letters are lower-cased first."""
    out = []
    for ch in text.lower():
        out.append(ch if _ID_OK.fullmatch(ch) else "~" + ch.encode("utf-8").hex())
    s = "".join(out)
    return s if s and s[0].isalnum() else "x" + s


class Identity:
    transform_id, version, label = "identity", "1.0.0", "take the value as is"

    class Args(FormModel):
        pass

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        return value


class Rename:
    transform_id, version, label = "rename", "1.0.0", "rename keys of an object value"

    class Args(FormModel):
        keys: Annotated[dict[str, str], Field(json_schema_extra=ui(1, "json"))]

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        if not isinstance(value, dict):
            raise TransformError("rename expects an object")
        return {args.keys.get(k, k): v for k, v in value.items()}


class EnumMap:
    transform_id, version, label = "enum_map", "1.0.0", "map values through a table (unlisted ⇒ error)"

    class Args(FormModel):
        table: Annotated[dict[str, str], Field(min_length=1, json_schema_extra=ui(1, "json"))]

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        key = str(value)
        if key not in args.table:
            raise TransformError(f"value {key!r} not in enum table")
        return args.table[key]


class IdCompose:
    transform_id, version, label = "id_compose", "1.0.0", "compose a StableId from fields"

    class Args(FormModel):
        prefix: Annotated[str, Field(pattern=r"^[a-z]+$", json_schema_extra=ui(1, "text"))]
        parts: Annotated[list[str], Field(min_length=1, json_schema_extra=ui(2, "list",
                                                                           help="paths ($… / @…) or literals"))]
        separator: Annotated[Literal["_", ".", "/", "-", ":"], Field(json_schema_extra=ui(3, "select"))] = "_"

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        assert ctx.read is not None
        vals = []
        for p in args.parts:
            v = ctx.read(p) if p[:1] in ("$", "@") else p
            if v is None or isinstance(v, (dict, list)):
                raise TransformError(f"id part {p} is missing or not a scalar")
            vals.append(escape_local(str(v)))
        return f"{args.prefix}:{args.separator.join(vals)}"


class Pseudonymize:
    transform_id, version, label = "pseudonymize", "1.0.0", "stable pseudonym (key in the vault)"

    class Args(FormModel):
        prefix: Annotated[str, Field(pattern=r"^[a-z]+$", json_schema_extra=ui(1, "text"))]
        namespace: Annotated[str, Field(pattern=r"^[a-z0-9_]{1,32}$", json_schema_extra=ui(2, "text"))]

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        if ctx.pseudonym is None:
            raise TransformError("pseudonymize needs the vault (no key available)")
        if value is None or isinstance(value, (dict, list)):
            raise TransformError("pseudonymize expects a scalar")
        return f"{args.prefix}:{ctx.pseudonym(args.namespace, str(value))}"


class Constant:
    transform_id, version, label = "constant", "1.0.0", "fixed value"

    class Args(FormModel):
        value: Annotated[Any, Field(json_schema_extra=ui(1, "json"))]

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        return args.value


class TickMap:
    transform_id, version, label = "tick_map", "1.0.0", "timestamp → tick on a declared grid"

    class Args(FormModel):
        origin: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", json_schema_extra=ui(1, "text"))]
        step_seconds: Annotated[int, Field(ge=1, json_schema_extra=ui(2, "number"))]
        rounding: Annotated[Literal["exact", "floor"], Field(json_schema_extra=ui(3, "select"))] = "exact"

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        try:
            t = datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        except ValueError as e:
            raise TransformError(f"timestamp {value!r} is not YYYY-MM-DDTHH:MM:SSZ") from e
        o = datetime.strptime(args.origin, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        delta = int((t - o).total_seconds())
        if delta < 0:
            raise TransformError("timestamp before the declared origin")
        q, r = divmod(delta, args.step_seconds)
        if r and args.rounding == "exact":
            raise TransformError(f"timestamp {value} is not on the {args.step_seconds}s grid")
        return q


class UnitScale:
    transform_id, version, label = "unit_scale", "1.0.0", "exact rational factor → Rational {n, d}"

    class Args(FormModel):
        numerator: Annotated[int, Field(ge=1, json_schema_extra=ui(1, "number"))]
        denominator: Annotated[int, Field(ge=1, json_schema_extra=ui(2, "number"))] = 1

    args_model: type[FormModel] = Args

    def apply(self, value: Any, args: Any, ctx: MappingContext) -> Any:
        if isinstance(value, bool) or not isinstance(value, (int, str)):
            raise TransformError("unit_scale expects an integer or a decimal string (no binary floats)")
        try:
            x = Fraction(str(value)) * Fraction(args.numerator, args.denominator)
        except (ValueError, ZeroDivisionError) as e:
            raise TransformError(f"not an exact number: {value!r}") from e
        if x < 0:
            raise TransformError("negative values are not representable as Rational")
        return {"n": x.numerator, "d": x.denominator}


TRANSFORMS = (Identity(), Rename(), EnumMap(), IdCompose(), Pseudonymize(), Constant(), TickMap(), UnitScale())
