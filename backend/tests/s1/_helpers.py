"""Shared helpers for S₁ tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from app.contracts.common import load
from app.contracts.f03 import ExperimentDefinition
from app.experiments.orchestrator import CreateRequest, Orchestrator
from app.store import ArtifactStore

BASE = dict(scenario_id="scn:fx_base", observation_config_id="ocfg:fx_partial", target_definition_id="tgt:fx")


def s1_experiment(root: Path, stability_tick: int = 5, **kw: Any) -> tuple[Orchestrator, str]:
    """Create and run an S₁-mode experiment from the fixture catalog (synchronous)."""
    orch = Orchestrator(ArtifactStore(root))
    defs, edef = orch.build_definition(CreateRequest(**{**BASE, **kw}))
    d = edef.model_dump(mode="json")
    d["stability"] = {"enabled": True, "tick": stability_tick}
    exp = orch.create_from(defs, load(ExperimentDefinition, d), s1=True)
    orch.run(exp)
    return orch, exp
