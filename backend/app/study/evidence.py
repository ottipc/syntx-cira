"""Condition manifest and realization attestation of one S₁ experiment (S₁.1 v1.1 10.5). Writer F09.

The manifest records the conditions an experiment was measured under — content hashes only (carriers T21–T24,
read from the store index, never the protected content): configuration without binding, Ω_A per tick, public bundle
per planned tick, target, metric configuration, weights, planned stability tick. It is COMPLETE only when every
planned element is present and every stored definition equals the configured one; equal hashes of incomplete
manifests are no evidence. The attestation records what was executed (time-free): per sweep direction, tick,
attempt, request hash, model evidence and outcome.
"""

from __future__ import annotations

from typing import Any

from ..contracts.common import FieldId
from ..contracts.data import DefinitionKind as K
from ..contracts.experiment import ConditionManifest, ExperimentConfig, RealizationAttestation, RealizedSweep
from ..contracts.f05 import SweepDirection, SweepRun
from ..contracts.f05_live import LiveSweepRecord, ModelEvidence
from ..core.canon_s1 import domain_hash
from ..store import ArtifactStore, FieldReader, FieldWriter
from .config import TYPE_OF, ConfigService

DIR = {"fwd": SweepDirection.FORWARD, "inv": SweepDirection.INVERSE}


def _latest(entries: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for e in entries:
        out[e["logical_key"]] = e
    return out


class EvidenceService:
    def __init__(self, store: ArtifactStore, configs: ConfigService) -> None:
        self.store = store
        self.configs = configs
        self._w = FieldWriter(store, FieldId.F09, None, "cira.study.evidence", "1.0.0")

    def planned_ticks(self, cfg: ExperimentConfig) -> list[int]:
        if cfg.sweep_ticks != "ALL":
            return list(cfg.sweep_ticks)
        scn = self.configs.models(cfg)[K.SCENARIO]
        return list(range(scn.tick_count))  # type: ignore[attr-defined]

    def build_manifest(self, exp: str, cfg: ExperimentConfig) -> ConditionManifest:
        hashes = {t: _latest(self.store.entries(exp, t)) for t in
                  ("actual_state", "observation_bundle", "source_register", "target_definition", "weight_set",
                   *TYPE_OF.values())}
        ticks = self.planned_ticks(cfg)
        violations: list[str] = []
        states = {int(k[1:]): e["content_hash"] for k, e in hashes["actual_state"].items()}
        bundles: list[tuple[int, str]] = []
        for t in ticks:
            b = hashes["observation_bundle"].get(f"t{t}")
            if b is not None:
                bundles.append((t, b["content_hash"]))
            else:
                bundles.append((t, "CONTEXT_INCOMPLETE" if f"t{t}" in hashes["source_register"] else "INPUT_MISSING"))
        # stored S₀ definitions must be exactly the configured ones (snapshot natives, Θ override)
        snap = self.configs.definitions.get_snapshot(self.configs.snapshot_hash(cfg))
        want = {k: self.configs.definitions.revision(k, v).native_ref.content_hash
                for k, v in snap.definitions.revisions}
        theta = self.configs.theta_native(cfg)
        if theta is not None:
            want[K.OBSERVATION_CONFIG] = theta
        for k, h in want.items():
            got = [e["content_hash"] for e in hashes[TYPE_OF[k]].values()]
            if got and h not in got:
                violations.append(f"stored {TYPE_OF[k]} differs from the configured {k.value}")
        target = next(iter(hashes["target_definition"].values()), None)
        ws = next(iter(hashes["weight_set"].values()), None)
        complete = bool(states) and all(t in states for t in ticks) and all(not h.isupper() for _, h in bundles) \
            and target is not None and ws is not None
        status = "INVALID" if violations else ("COMPLETE" if complete else "INCOMPLETE")
        body: dict[str, Any] = {
            "config_hash_without_binding": self.configs.unbound_hash(cfg),
            "actual_state_hash_by_tick": sorted(states.items()),
            "bundle_hash_by_tick": bundles,
            "target_hash": target["content_hash"] if target else "sha256:" + "0" * 64,
            "metric_config_hash": domain_hash("metric_config", "1", cfg.metric_config.model_dump(mode="json")),
            "weight_set_hash": ws["content_hash"] if ws else "sha256:" + "0" * 64,
            "planned_stability_tick": cfg.stability_tick, "status": status, "violations": violations}
        fp = domain_hash("condition_manifest", "1", body)
        m = ConditionManifest.model_validate({**body, "actual_state_hash_by_tick": tuple(tuple(x) for x in
                                                                                           body["actual_state_hash_by_tick"]),
                                              "bundle_hash_by_tick": tuple(tuple(x) for x in bundles),
                                              "violations": tuple(violations), "fingerprint": fp})
        FieldWriter(self.store, FieldId.F09, exp, "cira.study.evidence", "1.0.0").put(
            "condition_manifest", m, f"cman:{exp}", None)
        return m

    def attest(self, exp: str, cfg: ExperimentConfig, manifest: ConditionManifest) -> RealizationAttestation:
        r = FieldReader(self.store, FieldId.F09, exp)
        runs = {k: e for k, e in _latest(self.store.entries(exp, "sweep_run")).items()}
        live = {k[4:]: e for k, e in _latest(self.store.entries(exp, "live_sweep_record")).items()}
        out: list[RealizedSweep] = []
        stab_done: list[bool] = []
        for k, e in sorted(runs.items()):
            run = r.get(e["artifact_id"], "sweep_run")
            assert isinstance(run, SweepRun)
            rh, ev = None, None
            if k in live:
                rec = r.get(live[k]["artifact_id"], "live_sweep_record")
                assert isinstance(rec, LiveSweepRecord)
                rh, ev = rec.request_hash, rec.model_evidence
            elif run.adapter.kind.value == "FIXTURE":
                ref = run.adapter.adapter_id
                ev = ModelEvidence(requested_model_id=ref, reported_model_id=ref, evidence_kind="FIXTURE_STATIC")
            elif run.adapter.kind.value == "IMPORT":
                ev = ModelEvidence(requested_model_id="NOT_APPLICABLE",
                                   reported_model_id=run.adapter.engine_version or "UNKNOWN",
                                   evidence_kind="IMPORTED_METADATA")
            out.append(RealizedSweep(direction=run.direction, tick=run.up_to_tick, attempt=run.attempt,
                                     request_hash=rh, model_evidence=ev, outcome=run.execution_status.value))
            if cfg.stability_tick != "DISABLED" and run.attempt == 1 and run.up_to_tick == cfg.stability_tick:
                stab_done.append(run.execution_status.value in ("COMPLETED", "PARTIAL"))
        st: Any = "DISABLED" if cfg.stability_tick == "DISABLED" else (
            cfg.stability_tick if len(stab_done) == 2 and all(stab_done) else "NOT_REALIZED")
        att = RealizationAttestation(fingerprint=manifest.fingerprint,
                                     sweeps=tuple(sorted(out, key=lambda x: (x.tick, x.attempt, x.direction.value))),
                                     actual_stability_tick=st)
        FieldWriter(self.store, FieldId.F09, exp, "cira.study.evidence", "1.0.0").put(
            "realization_attestation", att, f"ratt:{exp}", None)
        return att

    def manifest(self, exp: str) -> ConditionManifest | None:
        e = self.store.latest(exp, "condition_manifest", f"cman:{exp}")
        if e is None:
            return None
        m = FieldReader(self.store, FieldId.F09, exp).get(e["artifact_id"], "condition_manifest")
        assert isinstance(m, ConditionManifest)
        return m

    def attestation(self, exp: str) -> RealizationAttestation | None:
        e = self.store.latest(exp, "realization_attestation", f"ratt:{exp}")
        if e is None:
            return None
        a = FieldReader(self.store, FieldId.F09, exp).get(e["artifact_id"], "realization_attestation")
        assert isinstance(a, RealizationAttestation)
        return a
