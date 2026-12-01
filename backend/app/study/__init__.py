"""F09_EXPERIMENT_CONFIGURATION (S₁.1 v1.1 10). Package named `study` because `app.experiments` is the S₀
orchestrator (C-11 of the I0 reconciliation). P3: single experiment configuration (10.1). P4: series and cell plan
(10.2–10.4), condition manifest and realization attestation (10.5), comparison and replicate statistics (10.5/10.6)."""

from .comparison import ComparisonService, assess
from .config import ConfigService
from .evidence import EvidenceService
from .series import SeriesService

__all__ = ["ConfigService", "SeriesService", "EvidenceService", "ComparisonService", "assess"]
