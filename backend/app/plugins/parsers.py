"""Source parsers (S₁.1 v1.1 09.2). Each parser turns bytes into a JSON tree; mapping and canonical form never
depend on the source format. Shipped: `json`. CSV/XLSX/XML are further parser plug-ins."""

from __future__ import annotations

from typing import Any

from ..contracts.data import ParseLimits
from ..core.canon_s1 import CanonError, loads_strict
from .base import FormModel


class ParseError(ValueError):
    """Source cannot be parsed within the limits (DR-07 and size/depth/node limits)."""


class NoOptions(FormModel):
    pass


def _measure(v: Any, depth: int, limits: ParseLimits, count: list[int]) -> None:
    count[0] += 1
    if count[0] > limits.max_nodes:
        raise ParseError(f"more than {limits.max_nodes} nodes")
    if depth > limits.max_depth:
        raise ParseError(f"nesting deeper than {limits.max_depth}")
    if isinstance(v, dict):
        for x in v.values():
            _measure(x, depth + 1, limits, count)
    elif isinstance(v, list):
        for x in v:
            _measure(x, depth + 1, limits, count)


class JsonParser:
    format_id = "json"
    version = "1.0.0"
    label = "JSON document"
    options_model: type[FormModel] = NoOptions

    def parse(self, body: bytes, limits: ParseLimits) -> Any:
        if len(body) > limits.max_bytes:
            raise ParseError(f"source larger than {limits.max_bytes} bytes")
        try:
            tree = loads_strict(body.decode("utf-8"))
        except UnicodeDecodeError as e:
            raise ParseError("source is not UTF-8") from e
        except CanonError as e:
            raise ParseError(f"DR-07: {e}") from e
        except ValueError as e:
            raise ParseError(f"not JSON: {str(e)[:200]}") from e
        _measure(tree, 0, limits, [0])
        return tree
