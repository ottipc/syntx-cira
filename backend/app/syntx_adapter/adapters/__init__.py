"""Adapter variants (S-02): FixtureAdapter, ImportExportAdapter, LocalAdapter and ApiAdapter (contract-true stubs);
S₁: LiveAdapter (v1.1 07.7) — built only with a LivePort, otherwise it reports ENGINE_UNAVAILABLE."""

from __future__ import annotations

from typing import Any

from ...contracts.common import AdapterKind
from ..protocol import EngineAdapter
from ._stub import StubAdapter
from .api import ApiAdapter
from .fixture import FixtureAdapter
from .import_export import ImportExportAdapter
from .live import LiveAdapter
from .local import LocalAdapter


def make_adapter(kind: AdapterKind, config_ref: str, **kw: Any) -> EngineAdapter:
    if kind is AdapterKind.FIXTURE:
        return FixtureAdapter(config_ref)
    if kind is AdapterKind.IMPORT:
        return ImportExportAdapter(config_ref, kw.get("documents", {}))
    if kind is AdapterKind.LOCAL:
        return LocalAdapter(config_ref)
    if kind is AdapterKind.LIVE:
        factory = kw.get("live")
        if factory is None:  # no execution runtime wired (e.g. S₀ tooling): honest BLOCKED, never a fake result
            return UnwiredLiveAdapter(config_ref)
        return factory(config_ref)  # type: ignore[no-any-return]
    return ApiAdapter(config_ref)


class UnwiredLiveAdapter(StubAdapter):
    KIND = AdapterKind.LIVE
    NAME = "adapter.live"


__all__ = ["make_adapter", "FixtureAdapter", "ImportExportAdapter", "LocalAdapter", "ApiAdapter", "LiveAdapter"]
