"""Mapping engine (S₁.1 v1.1 09.3, 09.4): source JSON tree → canonical JSON = S₀ definition payloads.

Rules: every value that reaches the canonical JSON comes from a declared rule; nothing is repaired or guessed.
Missing values follow the rule's null policy; unlisted enum values, duplicate keys and multiple matches for a
scalar are errors (AMBIGUOUS). `{"$def": "<KIND>"}` placeholders are replaced by the content reference of the
definition of that kind built in the same run (dependency order, C-23).
"""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, ValidationError

from ..contracts.common import ErrorCodeC, ErrorRecord, FieldId, RecoveryAction, load, make_ref
from ..contracts.data import NATIVE, ORDER, CollectionRule, DefinitionKind, Disposition, FieldRule, MappingResult, \
    MappingSpec
from ..contracts.registry import ARTIFACT_TYPES
from ..plugins import MappingContext, PluginRegistry, PluginUnknown, TransformError, check_form
from .paths import PathError, evaluate, leaves, set_path

KIND_KEY = {k: k.value.lower() for k in DefinitionKind}
KEY_KIND = {v: k for k, v in KIND_KEY.items()}


def _err(msg: str) -> ErrorRecord:
    return ErrorRecord(code=ErrorCodeC.MAPPING_INVALID, field=FieldId.F10, message=msg[:1000],
                       recovery=RecoveryAction.REVISE_MAPPING)


class _Run:
    def __init__(self, spec: MappingSpec, root: Any, reg: PluginRegistry, pseudonym: Any, sample: int | None) -> None:
        self.spec, self.root, self.reg, self.pseudonym, self.sample = spec, root, reg, pseudonym, sample
        self.read: set[str] = set()
        self.disp: list[tuple[str, Disposition]] = []
        self.errors: list[ErrorRecord] = []
        self.out: dict[str, Any] = {}

    def _eval(self, path: str, el: Any, el_path: str) -> list[tuple[str, Any]]:
        return evaluate(path, self.root, el, el_path)

    def field(self, rule: FieldRule, el: Any, el_path: str, target: dict[str, Any], tpath: str) -> Any:
        collect = rule.target_path.endswith("[]")
        tkey = rule.target_path[:-2] if collect else rule.target_path
        where = f"{tpath}.{tkey}" if tpath else tkey
        try:
            t = self.reg.transform(rule.transform)
        except PluginUnknown as e:
            self.errors.append(_err(f"{where}: {e}"))
            return None
        problems = check_form(t.args_model, rule.args)
        if problems:
            self.errors.append(_err(f"{where}: transform args: {'; '.join(problems)}"))
            return None
        args = t.args_model.model_validate_json(json.dumps(rule.args))
        matches: list[tuple[str, Any]] = []
        if rule.source_path is not None:
            try:
                matches = self._eval(rule.source_path, el, el_path)
            except PathError as e:
                self.errors.append(_err(f"{where}: {e}"))
                return None
            self.read.update(p for p, _ in matches)
        if not collect and len(matches) > 1:
            self.disp.append((where, "AMBIGUOUS"))
            self.errors.append(_err(f"{where}: {len(matches)} values for a single field ({rule.source_path})"))
            return None
        values = [v for _, v in matches] if rule.source_path is not None else [None]
        if not collect and (not values or values[0] is None) and rule.source_path is not None:
            return self._null(rule, where, target, tkey)

        def ctx_read(p: str) -> Any:
            got = self._eval(p, el, el_path)
            self.read.update(q for q, _ in got)
            if len(got) > 1:
                raise TransformError(f"{p}: multiple values")
            return got[0][1] if got else None
        ctx = MappingContext(root=self.root, element=el, pseudonym=self.pseudonym, read=ctx_read)
        try:
            res = [t.apply(v, args, ctx) for v in values] if collect else t.apply(values[0], args, ctx)
        except (TransformError, PathError) as e:
            self.errors.append(_err(f"{where}: {e}"))
            return None
        set_path(target, tkey, res)
        self.disp.append((where, "MAPPED"))
        return res

    def _null(self, rule: FieldRule, where: str, target: dict[str, Any], tkey: str) -> None:
        if rule.null_policy == "REJECT":
            if rule.required:
                self.disp.append((where, "UNMAPPED"))
                self.errors.append(_err(f"{where}: no value at {rule.source_path} (null policy REJECT)"))
            else:
                self.disp.append((where, "EXCLUDED"))
        elif rule.null_policy == "EXPLICIT_UNKNOWN":
            set_path(target, tkey, None)
            self.disp.append((where, "LOSSY_DECLARED"))
        else:
            self.disp.append((where, "EXCLUDED"))
        return None

    def collection(self, rule: CollectionRule, el: Any, el_path: str, target: dict[str, Any], tpath: str) -> None:
        where = f"{tpath}.{rule.target_collection}" if tpath else rule.target_collection
        try:
            items = self._eval(rule.source_iterator, el, el_path)
        except PathError as e:
            self.errors.append(_err(f"{where}: {e}"))
            return
        if self.sample is not None:
            items = items[: self.sample]
        out: list[dict[str, Any]] = []
        keys: dict[Any, str] = {}
        for p, item in items:
            elem: dict[str, Any] = {}
            key = self.field(rule.key_rule, item, p, elem, f"{where}[{len(out)}]")
            if key is None:
                continue
            if json.dumps(key, sort_keys=True) in keys:
                self.disp.append((f"{where}[{len(out)}]", "AMBIGUOUS"))
                self.errors.append(_err(f"{where}: duplicate key {key!r} from {p} and {keys[json.dumps(key, sort_keys=True)]}"))
                continue
            keys[json.dumps(key, sort_keys=True)] = p
            for fr in rule.fields:
                self.field(fr, item, p, elem, f"{where}[{len(out)}]")
            for ch in rule.children:
                self.collection(ch, item, p, elem, f"{where}[{len(out)}]")
            out.append(elem)
        try:
            set_path(target, rule.target_collection, out)
        except PathError as e:
            self.errors.append(_err(f"{where}: {e}"))

    def run(self) -> MappingResult:
        canon: dict[str, Any] = {KIND_KEY[DefinitionKind(k)]: {} for k in self.spec.targets}
        for fr in self.spec.scalars:
            if not self._target_ok(fr.target_path):
                continue
            self.field(fr, None, "@", canon, "")
        for cr in self.spec.collections:
            if not self._target_ok(cr.target_collection):
                continue
            self.collection(cr, None, "@", canon, "")
        unread = [p for p in leaves(self.root) if not any(p == r or p.startswith(r + ".") or p.startswith(r + "[")
                                                          for r in self.read)]
        if self.sample is None:
            self.disp += [(p, "UNMAPPED") for p in unread]
            if unread and self.spec.unmapped_policy == "REJECT":
                self.errors.append(_err(f"{len(unread)} source values are not mapped (unmapped_policy REJECT), "
                                        f"e.g. {unread[0]}"))
        built = self._build(canon)
        return MappingResult(canonical=built, dispositions=tuple(self.disp), errors=tuple(self.errors),
                             preview=self.sample is not None)

    def _target_ok(self, path: str) -> bool:
        head = path.split(".")[0]
        if head not in KEY_KIND or KEY_KIND[head].value not in self.spec.targets:
            self.errors.append(_err(f"target {path!r} is not inside a declared target kind {list(self.spec.targets)}"))
            return False
        return True

    def _build(self, canon: dict[str, Any]) -> dict[str, Any]:
        models: dict[DefinitionKind, BaseModel] = {}
        out: dict[str, Any] = {}
        for kind in ORDER:
            key = KIND_KEY[kind]
            if key not in canon:
                continue
            payload = self._resolve(canon[key], models, key)
            t = NATIVE[kind][0]
            try:
                m = load(ARTIFACT_TYPES[t], payload)
            except ValidationError as e:
                for err in e.errors()[:20]:
                    self.errors.append(_err(f"{key}.{'.'.join(str(x) for x in err['loc'])}: {err['msg']}"))
                out[key] = payload
                continue
            models[kind] = m
            out[key] = m.model_dump(mode="json")
        return out

    def _resolve(self, v: Any, models: dict[DefinitionKind, BaseModel], where: str) -> Any:
        if isinstance(v, dict):
            if set(v) == {"$def"}:
                try:
                    k = DefinitionKind(v["$def"])
                except ValueError:
                    self.errors.append(_err(f"{where}: unknown $def kind {v['$def']!r}"))
                    return v
                if k not in models:
                    self.errors.append(_err(f"{where}: $def {k.value} is not built in this mapping (yet)"))
                    return v
                return make_ref(NATIVE[k][0], models[k]).model_dump(mode="json")
            return {k: self._resolve(x, models, f"{where}.{k}") for k, x in v.items()}
        if isinstance(v, list):
            return [self._resolve(x, models, where) for x in v]
        return v


def apply_mapping(root: Any, spec: MappingSpec, reg: PluginRegistry, pseudonym: Any = None,
                  sample: int | None = None) -> MappingResult:
    """Run a mapping; `sample` limits collection items and marks the result as preview (never persisted)."""
    return _Run(spec, root, reg, pseudonym, sample).run()
