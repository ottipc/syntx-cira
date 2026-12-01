"""Plugin registry (S₁.1 v1.1 06.2). Provider families in P1; parsers, transforms and definition kinds follow in P2.
A new family is a new module registered here — no contract change."""

from __future__ import annotations

from typing import Any

from ..contracts.s1_common import UI_KEY
from .base import FormModel, ProviderPlugin, check_form
from .providers.fake import Fake
from .parsers import JsonParser, ParseError
from .providers.openai_compatible import OpenAICompatible
from .transforms import TRANSFORMS, MappingContext, TransformError, escape_local


class PluginUnknown(LookupError):
    """PLUGIN_UNKNOWN"""


def form_schema(model: type[FormModel]) -> dict[str, Any]:
    s = model.model_json_schema(mode="validation")
    props = s.get("properties", {})
    s["x-cira-ui-order"] = sorted(props, key=lambda k: props[k].get(UI_KEY, {}).get("order", 10_000))
    return s


class PluginRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, ProviderPlugin] = {}
        self._parsers: dict[str, Any] = {}
        self._transforms: dict[str, Any] = {}

    def register_provider(self, plugin: ProviderPlugin) -> None:
        if plugin.family_id in self._providers:
            raise ValueError(f"provider family {plugin.family_id} already registered")
        self._providers[plugin.family_id] = plugin

    def provider(self, family_id: str) -> ProviderPlugin:
        try:
            return self._providers[family_id]
        except KeyError:
            raise PluginUnknown(f"provider family {family_id!r} is not registered") from None

    def providers(self) -> tuple[ProviderPlugin, ...]:
        return tuple(self._providers[k] for k in sorted(self._providers))

    # ---- parsers and transforms (v1.1 09.2, 09.3) ----------------------------------------------------
    def register_parser(self, parser: Any) -> None:
        if parser.format_id in self._parsers:
            raise ValueError(f"parser {parser.format_id} already registered")
        self._parsers[parser.format_id] = parser

    def parser(self, format_id: str) -> Any:
        try:
            return self._parsers[format_id]
        except KeyError:
            raise PluginUnknown(f"source format {format_id!r} is not registered") from None

    def parsers(self) -> tuple[Any, ...]:
        return tuple(self._parsers[k] for k in sorted(self._parsers))

    def register_transform(self, t: Any) -> None:
        if t.transform_id in self._transforms:
            raise ValueError(f"transform {t.transform_id} already registered")
        self._transforms[t.transform_id] = t

    def transform(self, transform_id: str) -> Any:
        try:
            return self._transforms[transform_id]
        except KeyError:
            raise PluginUnknown(f"transform {transform_id!r} is not registered") from None

    def transforms(self) -> tuple[Any, ...]:
        return tuple(self._transforms[k] for k in sorted(self._transforms))


def default_registry() -> PluginRegistry:
    r = PluginRegistry()
    r.register_provider(OpenAICompatible())
    r.register_provider(Fake())
    r.register_parser(JsonParser())
    for t in TRANSFORMS:
        r.register_transform(t)
    return r


__all__ = ["PluginRegistry", "PluginUnknown", "ProviderPlugin", "FormModel", "check_form", "form_schema",
           "default_registry", "ParseError", "TransformError", "MappingContext", "escape_local"]
