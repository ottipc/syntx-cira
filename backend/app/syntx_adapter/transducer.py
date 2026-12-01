"""Output transducer (S₁.1 v1.1 07.4, 07.7): model text ⇒ DirectionResultDocument. Pure, no repair.

Accepted is exactly one JSON object — the whole text, or exactly one top-level object inside otherwise free text
(e.g. a fenced block). Its content is never modified: no key renaming, no coercion, no defaults, no trimming of
values. Duplicate keys are rejected before a dict is formed. A `{` that does not start a well-formed object makes
the structure ambiguous: the response counts as NO_JSON (nested objects of a broken document are never promoted).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Literal

from pydantic import ValidationError

from ..contracts.f05 import SweepDirection
from ..contracts.f05_live import DirectionResultDocument
from ..core.canon_s1 import CanonError, loads_strict


@dataclass(frozen=True)
class TransduceError:
    kind: Literal["NO_JSON", "MULTIPLE_JSON", "SCHEMA", "DIRECTION"]
    detail: str


def _objects(text: str) -> list[str] | None:
    """Top-level JSON objects in `text` (balanced by the JSON decoder itself); None ⇔ a malformed object start."""
    dec = json.JSONDecoder()
    out: list[str] = []
    i = 0
    while True:
        j = text.find("{", i)
        if j < 0:
            return out
        try:
            _, end = dec.raw_decode(text, j)
        except ValueError:
            return None
        out.append(text[j:end])
        i = end


class OutputTransducer:
    def to_document(self, text: str, direction: SweepDirection) -> DirectionResultDocument | TransduceError:
        candidates = _objects(text)
        if candidates is None:
            return TransduceError("NO_JSON", "malformed JSON object in the response")
        if not candidates:
            return TransduceError("NO_JSON", "no JSON object in the response")
        if len(candidates) > 1:
            return TransduceError("MULTIPLE_JSON", f"{len(candidates)} JSON objects in the response")
        try:
            loads_strict(candidates[0])
            doc = DirectionResultDocument.model_validate_json(candidates[0], strict=True)
        except CanonError as e:
            return TransduceError("SCHEMA", str(e)[:300])
        except ValidationError as e:
            return TransduceError("SCHEMA", "; ".join(f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}"
                                                      for err in e.errors()[:10])[:600])
        except ValueError as e:
            return TransduceError("SCHEMA", str(e)[:300])
        if doc.direction is not direction:
            return TransduceError("DIRECTION", f"document is {doc.direction.value}, expected {direction.value}")
        return doc
