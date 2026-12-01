"""F09_EXPERIMENT_CONFIGURATION (S₁.1 v1.1 10). Package named `study` because `app.experiments` is the S₀
orchestrator (C-11 of the I0 reconciliation). P3: single experiment configuration (10.1); series, manifests,
comparison and statistics follow in P4."""

from .config import ConfigService

__all__ = ["ConfigService"]
