"""S₁ artifact type registry (v1.1 04.2, C-26, C-27).

The S₀ registry (`registry.py`, 27 types, global CONTRACT_VERSION 1.0.2, AnyEnvelope, ExperimentBundle) stays
unchanged. S₁ types get their own schema version per type and are known to the store through ALL_TYPES; they never
enter the S₀ bundle union. Types are registered in the phase that introduces them (P0: job_event; P1: AI configuration; P2: data configuration;
P3: LIVE execution and the single experiment configuration; P4: series, condition evidence, comparison, F06
companion artifacts — 27 S₁ types, 54 with S₀).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, create_model

from .ai import CredentialRef, ExecutionBinding, ModelConfig, ParameterSet, ProviderConfig
from .data import DatasetSnapshot, DefinitionRevision, IntakeEvent, MappingSpec, SourceSnapshot, ValidationReport
from .execution import CallRecord, JobEvent, RawResponse, RunApproval
from .eligibility import MeasurementEligibility, MetricCoverageRecord, StabilityEvidence
from .experiment import (ConditionManifest, ExperimentConfig, RealizationAttestation, SeriesCellEvent,
                         SeriesComparisonReport, SeriesDefinition)
from .f05_live import EngineProfile, LiveSweepRecord, ProviderRequestRecord
from .registry import ARTIFACT_TYPES, ENVELOPES, EnvelopeBase, schema_version

S1_ARTIFACT_TYPES: dict[str, type[BaseModel]] = {
    "job_event": JobEvent,
    # P1 — AI configuration (v1.1 06)
    "provider_config": ProviderConfig,
    "model_config": ModelConfig,
    "parameter_set": ParameterSet,
    "credential_ref": CredentialRef,
    "execution_binding": ExecutionBinding,
    "engine_profile": EngineProfile,
    # P2 — data configuration (v1.1 09)
    "source_snapshot": SourceSnapshot,
    "mapping_spec": MappingSpec,
    "intake_event": IntakeEvent,
    "definition_revision": DefinitionRevision,
    "validation_report": ValidationReport,
    "dataset_snapshot": DatasetSnapshot,
    # P3 — LIVE execution (v1.1 07, 08) and the experiment configuration it starts from (10.1)
    "provider_request": ProviderRequestRecord,
    "live_sweep_record": LiveSweepRecord,
    "run_approval": RunApproval,
    "call_record": CallRecord,
    "raw_response": RawResponse,
    "experiment_config": ExperimentConfig,
    # P4 — series and comparison (v1.1 10.2–10.6), F06 companions (10.8a)
    "series_definition": SeriesDefinition,
    "series_cell_event": SeriesCellEvent,
    "condition_manifest": ConditionManifest,
    "realization_attestation": RealizationAttestation,
    "series_comparison_report": SeriesComparisonReport,
    "measurement_eligibility": MeasurementEligibility,
    "stability_evidence": StabilityEvidence,
    "metric_coverage_record": MetricCoverageRecord,
}
assert len(S1_ARTIFACT_TYPES) == 27, "v1.1 04.2: 27 S₁ types"
S1_SCHEMA_VERSIONS: dict[str, str] = {t: "1.0.0" for t in S1_ARTIFACT_TYPES}
assert set(S1_ARTIFACT_TYPES) == set(S1_SCHEMA_VERSIONS)
assert not set(S1_ARTIFACT_TYPES) & set(ARTIFACT_TYPES)

S1_ENVELOPES: dict[str, type[EnvelopeBase]] = {
    name: create_model(f"Envelope{''.join(p.capitalize() for p in name.split('_'))}", __base__=EnvelopeBase,
                       artifact_type=(Literal[name], ...), payload=(model, ...))
    for name, model in S1_ARTIFACT_TYPES.items()
}

ALL_TYPES: dict[str, type[BaseModel]] = {**ARTIFACT_TYPES, **S1_ARTIFACT_TYPES}
ALL_ENVELOPES: dict[str, type[EnvelopeBase]] = {**ENVELOPES, **S1_ENVELOPES}


def is_s1_type(artifact_type: str) -> bool:
    return artifact_type in S1_ARTIFACT_TYPES


def schema_version_of(artifact_type: str) -> str:
    """S₀ types keep cira.<type>/1.0.2; S₁ types carry their own version."""
    if artifact_type in S1_SCHEMA_VERSIONS:
        return f"cira.{artifact_type}/{S1_SCHEMA_VERSIONS[artifact_type]}"
    return schema_version(artifact_type)
