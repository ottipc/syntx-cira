"""Experiment configuration (S₁.1 v1.1 10.1): a frozen dataset snapshot + adapter + (LIVE) binding + plan.

F09 writes the configuration and materialises it into S₀ definitions and an S₀ `ExperimentDefinition`
(`adapter.kind = LIVE`, `config_ref = bind:<hex>`) for `Orchestrator.create_from` — the existing entry point that
takes any definitions (C-21, C-22). F09 reads bindings and snapshots with its own capability; it never reads
credentials, approvals' internals or call content (02.2).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, Literal

from pydantic import BaseModel, ValidationError

from ..contracts.common import FieldId, load, make_ref
from ..contracts.data import DefinitionKind as K
from ..contracts.experiment import ExperimentConfig, ExperimentConfigInput
from ..contracts.f01 import TopologyDefinition
from ..contracts.f03 import ExperimentDefinition, MetricConfig, ScenarioDefinition
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, scientific
from ..core.canon_s1 import domain_hash
from ..core.errors import CiraError, ErrorCode
from ..data import DefinitionService
from ..store import ArtifactStore, FieldReader, FieldWriter
from ..strategies import ref as sref
from ..topology import seal

DEFINITION_VERSION = "1.0.2"  # S₀ ExperimentDefinition.definition_version (orchestrator VERSION)
TYPE_OF = {K.TOPOLOGY: "topology_definition", K.GOVERNANCE: "governance_definition", K.SCENARIO: "scenario_definition",
           K.ANNOTATIONS: "consistency_annotation_set", K.OBSERVATION_CONFIG: "observation_config",
           K.TARGET: "target_definition", K.WEIGHT_SET: "weight_set"}


def _bad(code: ErrorCode, msg: str) -> CiraError:
    return CiraError(code, msg, field="F09")


class ConfigService:
    def __init__(self, store: ArtifactStore, definitions: DefinitionService) -> None:
        self.store = store
        self.definitions = definitions
        self._r = FieldReader(store, FieldId.F09)
        self._w = FieldWriter(store, FieldId.F09, None, "cira.study.config", "1.0.0")

    # ---- reading ----------------------------------------------------------------------------------------
    def get(self, config_hash: str) -> ExperimentConfig:
        e = self.store.config_latest("experiment_config", f"xcfg:{config_hash.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"experiment configuration {config_hash} not found")
        c = self._r.get(e["artifact_id"], "experiment_config")
        assert isinstance(c, ExperimentConfig)
        return c

    def ref(self, config_hash: str) -> ContentRef:
        e = self.store.config_latest("experiment_config", f"xcfg:{config_hash.split(':')[-1]}")
        if e is None:
            raise _bad(ErrorCode.NOT_FOUND, f"experiment configuration {config_hash} not found")
        return ContentRef(artifact_type="experiment_config", schema_version=schema_version_of("experiment_config"),
                          content_hash=e["content_hash"], locator=e["artifact_id"])

    def binding_exists(self, binding_hash: str) -> bool:
        return self.store.config_latest("execution_binding", f"bind:{binding_hash.split(':')[-1]}") is not None

    def snapshot_hash(self, cfg: ExperimentConfig) -> str:
        snap = self._r.get(cfg.snapshot.locator, "dataset_snapshot")
        return snap.snapshot_hash  # type: ignore[attr-defined, no-any-return]

    def models(self, cfg: ExperimentConfig) -> dict[K, BaseModel]:
        snap = self.definitions.get_snapshot(self.snapshot_hash(cfg))
        return self.definitions.models_of(dict(snap.definitions.revisions))

    # ---- creation ---------------------------------------------------------------------------------------
    def create(self, body: dict[str, Any]) -> ExperimentConfig:
        try:
            inp = ExperimentConfigInput.model_validate_json(json.dumps(body, ensure_ascii=False))
        except ValidationError as e:
            raise CiraError(ErrorCode.SCHEMA_VIOLATION, "experiment configuration invalid", field="F09",
                            details=tuple(("body", f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
                                          for err in e.errors()[:30])) from None
        snap = self.definitions.get_snapshot(inp.snapshot)
        uv = self.definitions.use_view(snap.snapshot_hash)
        if snap.definitions.closure != "CLOSED" or not uv.definition_status_ok:
            raise _bad(ErrorCode.DEFINITION_NOT_FROZEN, "the snapshot is not a CLOSED set of FROZEN definitions")
        snap_e = self.store.config_latest("dataset_snapshot", f"snap:{snap.snapshot_hash.split(':')[1]}")
        assert snap_e is not None
        snap_ref = ContentRef(artifact_type="dataset_snapshot", schema_version=schema_version_of("dataset_snapshot"),
                              content_hash=snap_e["content_hash"], locator=snap_e["artifact_id"])
        models = self.definitions.models_of(dict(snap.definitions.revisions))
        scn = models[K.SCENARIO]
        assert isinstance(scn, ScenarioDefinition)
        n = scn.tick_count
        ticks: tuple[int, ...] | Literal["ALL"] = "ALL" if inp.sweep_ticks == "ALL" else tuple(inp.sweep_ticks)
        planned = list(range(n)) if ticks == "ALL" else list(ticks)
        if ticks != "ALL" and (not planned or planned != sorted(set(planned)) or planned[-1] >= n):
            raise _bad(ErrorCode.PLAN_INVALID, f"sweep_ticks must be ascending ticks in 0…{n - 1}")
        if inp.stability_tick != "DISABLED" and inp.stability_tick not in planned:
            raise _bad(ErrorCode.PLAN_INVALID, "the stability tick must be one of the planned sweep ticks")
        binding = inp.binding
        if inp.adapter == "LIVE":
            if binding is None or not self.binding_exists(binding):
                raise _bad(ErrorCode.PLAN_INVALID, "LIVE needs an existing sealed binding")
        elif binding is not None:
            raise _bad(ErrorCode.PLAN_INVALID, "a binding is only used by adapter LIVE")
        ws = models[K.WEIGHT_SET]
        mc = load(MetricConfig, {
            "weight_set_ref": ws.weight_set_id,  # type: ignore[attr-defined]
            "comparison_tick": None,
            "hypothesis_policy": sref("metrics.hypothesis_policy").model_dump(),
            "coverage_weighting": sref("metrics.coverage_weighting").model_dump(),
            "service_function_spaces": sref("metrics.service_function_spaces").model_dump(),
            "closure_basis": sref("metrics.closure_basis").model_dump(),
            "stability_source": sref("metrics.stability_source").model_dump(),
            "gap_matcher": sref("metrics.gap_matcher").model_dump()})
        core = {"snapshot": list(scientific(snap_ref)), "adapter": inp.adapter, "forward_binding": binding,
                "inverse_binding": binding, "reference_mode": "EMULATED",
                "sweep_ticks": ticks if ticks == "ALL" else list(ticks), "stability_tick": inp.stability_tick,
                "metric_config": mc.model_dump(mode="json")}
        h = domain_hash("experiment_config", "1", core)
        cfg = ExperimentConfig(label=inp.label, snapshot=snap_ref, adapter=inp.adapter, forward_binding=binding,
                               inverse_binding=binding, sweep_ticks=ticks, stability_tick=inp.stability_tick,
                               metric_config=mc, config_hash=h)
        existing = self.store.config_latest("experiment_config", f"xcfg:{h.split(':')[1]}")
        if existing is not None:
            return self.get(h)
        with self.store.transaction():
            self._w.put("experiment_config", cfg, f"xcfg:{h.split(':')[1]}", None)
        return cfg

    # ---- materialisation into S₀ ------------------------------------------------------------------------
    def materialize(self, cfg: ExperimentConfig, fixture_config_for: Callable[[str], str],
                    operator_registry: Callable[[], BaseModel]) -> tuple[dict[str, BaseModel], ExperimentDefinition]:
        models = self.models(cfg)
        topo = models[K.TOPOLOGY]
        scn = models[K.SCENARIO]
        assert isinstance(topo, TopologyDefinition) and isinstance(scn, ScenarioDefinition)
        defs: dict[str, BaseModel] = {TYPE_OF[k]: m for k, m in models.items()}
        defs["immutable_topology"] = seal(topo)
        if cfg.adapter == "LIVE":
            config_ref = f"bind:{cfg.forward_binding.split(':')[1]}"  # type: ignore[union-attr]
        elif cfg.adapter == "FIXTURE":
            config_ref = fixture_config_for(scn.scenario_id)
            defs["operator_registry"] = operator_registry()
        else:
            config_ref = "adcfg:import"
        edef = load(ExperimentDefinition, {
            "definition_version": DEFINITION_VERSION,
            "scenario_ref": make_ref("scenario_definition", scn).model_dump(),
            "observation_config_ref": make_ref("observation_config", models[K.OBSERVATION_CONFIG]).model_dump(),
            "target_definition_ref": make_ref("target_definition", models[K.TARGET]).model_dump(),
            "adapter": {"kind": cfg.adapter, "config_ref": config_ref, "merge_policy": sref("merge.policy").model_dump()},
            "sweep_schedule": {"mode": "EVERY_TICK", "ticks": []} if cfg.sweep_ticks == "ALL"
            else {"mode": "EXPLICIT", "ticks": list(cfg.sweep_ticks)},
            "stability": {"enabled": False, "tick": None} if cfg.stability_tick == "DISABLED"
            else {"enabled": True, "tick": cfg.stability_tick},
            "metric_config": cfg.metric_config.model_dump(mode="json"),
            "observation_strategy": {"budget_unit": sref("observation.budget_unit").model_dump()},
            "label": cfg.label})
        return defs, edef
