"""Data rules DR-01…DR-07 (S₁.1 v1.1 09.5), applied to canonical definition payloads in addition to the S₀
validators. DR-01/02 ask for an owner review (REVIEW), the others are hard (FAIL)."""

from __future__ import annotations

import re
from typing import Any

from ..contracts.data import DefinitionKind, RuleResult
from ..contracts.f01 import RelationType
from ..core.canon_s1 import CanonError, check_collisions
from ..core.ids import STABLE_ID
from ..core.unicode import nfc

COORD = re.compile(r"(?<![\d.])-?\d{1,3}\.\d{3,}\s*[,;/ ]\s*-?\d{1,3}\.\d{3,}(?![\d.])|\b\d{1,3}°\s*\d{1,2}['′]")
ADDRESS = re.compile(r"\b[\wäöüß\-]+(straße|strasse|str\.|street|st\.|road|rd\.|weg|allee|platz|gasse|avenue)\s+\d+\w?\b"
                     r"|\b\d{5}\s+[A-ZÄÖÜ][a-zäöüß]+", re.IGNORECASE)
ID_KEYS = re.compile(r"(_id|_ref|^source|^target|^subject_refs|^applies_to|^requires|^permits|^scope|^observes"
                     r"|^visible_nodes|^visible_relations|^visible_rules|^service_function_refs|^attribute_ref)$")


def _strings(v: Any, path: str = "$") -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, str):
                out.append((f"{path}.{k}", k, x))
            else:
                out += _strings(x, f"{path}.{k}")
            if isinstance(x, list) and all(isinstance(i, str) for i in x):
                out += [(f"{path}.{k}[{i}]", k, s) for i, s in enumerate(x)]
    elif isinstance(v, list):
        for i, x in enumerate(v):
            out += _strings(x, f"{path}[{i}]")
    return out


def data_rules(kind: DefinitionKind, payload: dict[str, Any], from_mapping: bool) -> tuple[RuleResult, ...]:
    strings = _strings(payload)
    res: list[RuleResult] = []
    coords = [(p, s) for p, _, s in strings if COORD.search(s)]
    res.append(RuleResult(rule_id="DR-01", result="REVIEW" if coords else "PASS",
                          evidence=f"{len(coords)} value(s) look like coordinates" if coords else "",
                          path=coords[0][0] if coords else "$"))
    addr = [(p, s) for p, _, s in strings if ADDRESS.search(s)]
    res.append(RuleResult(rule_id="DR-02", result="REVIEW" if addr else "PASS",
                          evidence=f"{len(addr)} value(s) look like addresses" if addr else "",
                          path=addr[0][0] if addr else "$"))
    bad_ids = [(p, s) for p, k, s in strings if ID_KEYS.search(k) and k not in ("label",) and not s.startswith("sha256:")
               and not STABLE_ID.match(s)]
    res.append(RuleResult(rule_id="DR-03", result="FAIL" if bad_ids else "PASS",
                          evidence=f"not a StableId: {bad_ids[0][1]!r}" if bad_ids else "",
                          path=bad_ids[0][0] if bad_ids else "$"))
    if kind is DefinitionKind.TOPOLOGY:
        allowed = {r.value for r in RelationType}
        bad = [r.get("relation_type") for r in payload.get("relations", []) if r.get("relation_type") not in allowed]
        res.append(RuleResult(rule_id="DR-04", result="FAIL" if bad else "PASS",
                              evidence=f"relation types outside the S₀ set: {sorted(map(str, bad))}" if bad else ""))
    else:
        res.append(RuleResult(rule_id="DR-04", result="NOT_APPLICABLE"))
    res.append(RuleResult(rule_id="DR-05", result="PASS" if from_mapping else "NOT_APPLICABLE",
                          evidence="intake rejects UNMAPPED/AMBIGUOUS required fields" if from_mapping else ""))
    res.append(RuleResult(rule_id="DR-06", result="NOT_APPLICABLE"))  # set from the weight validation
    try:
        check_collisions(payload)
        non_nfc = [p for p, _, s in strings if nfc(s) != s]
        res.append(RuleResult(rule_id="DR-07", result="FAIL" if non_nfc else "PASS",
                              evidence="strings must be NFC" if non_nfc else "", path=non_nfc[0] if non_nfc else "$"))
    except CanonError as e:
        res.append(RuleResult(rule_id="DR-07", result="FAIL", evidence=str(e)))
    return tuple(res)
