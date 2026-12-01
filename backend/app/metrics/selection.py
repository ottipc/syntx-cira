"""Metric input selection (S₁.1 v1.1 10.7, COR-09, C-08). Pure; used only for S₁ runs.

The metric kernel already reads attempt-exact values ((t, 0) per tick, (t, 0)/(t, 1) for M10). What S₀ mixes is the
provenance: `input_refs` lists every entry of every attempt and `data_origin` is taken over all reconstructions.
The selection limits both to exactly the slots the metrics read; the metric files stay unchanged.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

RULE = "rule:selection/v1: A,O all ticks (latest revision); R (t,a0) for planned sweep ticks; R (stability,a1)"


@dataclass(frozen=True)
class Selection:
    selected: tuple[tuple[str, str, str], ...]          # (artifact_id, artifact_type, content_hash), sorted
    expected_missing: tuple[str, ...]                    # reconstruction logical keys planned but absent
    origins: frozenset[str]
    rule: str = RULE


def _latest_per_key(entries: Iterable[Mapping[str, Any]]) -> dict[str, Mapping[str, Any]]:
    out: dict[str, Mapping[str, Any]] = {}
    for e in entries:
        out[e["logical_key"]] = e  # index order = revision order
    return out


def select_inputs(entries_by_type: Mapping[str, Sequence[Mapping[str, Any]]], sweep_ticks: Sequence[int],
                  stability_tick: int | None) -> Selection:
    chosen: list[Mapping[str, Any]] = []
    for t in ("actual_state", "observation_record", "observation_bundle"):
        chosen += _latest_per_key(entries_by_type.get(t, ())).values()
    recs = _latest_per_key(entries_by_type.get("reconstruction_result", ()))
    want = [f"t{t}:a0" for t in sweep_ticks] + ([f"t{stability_tick}:a1"] if stability_tick is not None else [])
    missing = tuple(k for k in want if k not in recs)
    picked = [recs[k] for k in want if k in recs]
    chosen += picked
    sel = tuple(sorted({(e["artifact_id"], e["artifact_type"], e["content_hash"]) for e in chosen}))
    origins = frozenset(e["provenance"]["data_origin"] for e in picked)
    return Selection(selected=sel, expected_missing=missing, origins=origins)
