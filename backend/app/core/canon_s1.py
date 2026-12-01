"""S₁ input canon (v1.1 05.1, 05.2): strict JSON parsing and domain-separated hashes.

S₀ `canonical_json` stays byte-identical; this module only adds the checks S₁ needs before a value is hashed:
duplicate keys and keys that collide after NFC normalisation are rejected *before* a dict is formed.
"""

from __future__ import annotations

import json
from typing import Any

from .canonical_json import canonical_bytes
from .hashing import sha256_hex
from .unicode import nfc


class CanonError(ValueError):
    """Input is not canonicalisable (duplicate key, NFC key collision, non-finite number)."""


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    seen: dict[str, str] = {}
    out: dict[str, Any] = {}
    for k, v in pairs:
        n = nfc(k)
        if n in seen:
            kind = "duplicate key" if seen[n] == k else "keys collide after NFC"
            raise CanonError(f"{kind}: {k!r}")
        seen[n] = k
        out[k] = v
    return out


def _reject_constant(name: str) -> Any:
    raise CanonError(f"non-finite number {name}")


def loads_strict(text: str | bytes) -> Any:
    """json.loads that rejects duplicate keys, NFC key collisions and NaN/Infinity."""
    return json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)


def check_collisions(value: Any, path: str = "$") -> None:
    """Same check for an already formed Python value (keys of nested dicts)."""
    if isinstance(value, dict):
        seen: set[str] = set()
        for k, v in value.items():
            n = nfc(str(k))
            if n in seen:
                raise CanonError(f"keys collide after NFC at {path}: {k!r}")
            seen.add(n)
            check_collisions(v, f"{path}.{k}")
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            check_collisions(v, f"{path}[{i}]")


def canon_v(value: Any) -> bytes:
    """Canon_v = S₀ canonical_json ∘ pre_v (collision check). Sets must be passed already sorted by the caller."""
    check_collisions(value)
    return canonical_bytes(value)


def domain_hash(tag: str, version: str, value: Any) -> str:
    """H_v(tag, obj) = sha256( UTF8("cira:s1:" ‖ tag ‖ ":" ‖ v) ‖ 0x00 ‖ Canon_v(obj) ) — v1.1 05.2.

    Domain separation makes two S₁ identities of different kinds never equal, even for equal payloads, and keeps
    S₀ content_hash / artifact_id untouched.
    """
    if ":" in tag or not tag:
        raise CanonError("tag must be non-empty and must not contain ':'")
    prefix = f"cira:s1:{tag}:{version}".encode("utf-8")
    return "sha256:" + sha256_hex(prefix + b"\x00" + canon_v(value))
