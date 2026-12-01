"""LivePort (S₁.1 v1.1 07.7): the only way the LIVE adapter reaches F08 and the store. Implemented in the
composition root (`app.experiments.live`); `app.syntx_adapter` imports neither store nor execution nor experiments.
Stateless per call: forward and inverse are separate invocations without shared context (L6)."""

from __future__ import annotations

from typing import Protocol

from ..contracts.f05_live import InvocationEvidenceView, LiveSweepRecord, ProviderRequestRecord
from ..contracts.s1_common import ContentRef


class LivePort(Protocol):
    def available(self) -> bool: ...  # R0–R2 of the binding (06.6)

    def record_request(self, req: ProviderRequestRecord) -> None: ...  # provider_request, F05 writer

    def invoke(self, req: ProviderRequestRecord) -> InvocationEvidenceView: ...  # F08 (08.3/08.4), only T20 back

    def raw_text(self, ref: ContentRef) -> str: ...  # model content of a captured raw response (T20)

    def record_sweep(self, rec: LiveSweepRecord) -> None: ...  # live_sweep_record, F05 writer
