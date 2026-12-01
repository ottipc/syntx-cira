"""EIP/1 — the engine input projection (S₁.1 v1.1 07.1). A typed whitelist over the public observation bundle.

Field by field, only what 07.1 lists leaves F05 for a model. Excluded in every form: artifact ids, hashes, envelope,
experiment/run/job ids, F06 values, manifest, costs, credentials, bundle key, budget usage, serialisation profile,
context versions. Contexts go in exactly as F04 serialised them; F05 reduces nothing (MI-09). Display texts follow
the profile's text policy, which is a declared condition, not an anonymisation. An unknown predicate variant is a
rejection, never a silent drop.
"""

from __future__ import annotations

from typing import Any

from ..contracts.f02 import And, Eq, Implies, In, Not, Or, Rule, TransitionIn
from ..contracts.f04_public import ObservationBundle, TargetDefinition
from ..contracts.f05 import SweepDirection
from ..contracts.f05_live import EngineProfile, TextPolicy
from ..core.canon_s1 import domain_hash

EIP_VERSION = "eip/1"


class EipError(ValueError):
    """The bundle contains something EIP/1 cannot express (e.g. an unknown predicate variant)."""


def _predicate(p: object) -> dict[str, Any]:
    if isinstance(p, Eq):
        d: dict[str, Any] = {"op": "eq", "attr": p.attr, "value": p.value}
        return d | ({"at": p.at.value} if p.at is not None else {})
    if isinstance(p, In):
        d = {"op": "in", "attr": p.attr, "values": list(p.values)}
        return d | ({"at": p.at.value} if p.at is not None else {})
    if isinstance(p, Not):
        return {"op": "not", "arg": _predicate(p.arg)}
    if isinstance(p, And):
        return {"op": "and", "args": [_predicate(a) for a in p.args]}
    if isinstance(p, Or):
        return {"op": "or", "args": [_predicate(a) for a in p.args]}
    if isinstance(p, Implies):
        return {"op": "implies", "if": _predicate(p.if_), "then": _predicate(p.then)}
    if isinstance(p, TransitionIn):
        return {"op": "transition_in", "attr": p.attr,
                "allowed": [{"from": x.from_, "to": x.to} for x in p.allowed]}
    raise EipError(f"predicate variant {type(p).__name__} is not part of EIP/1")


def _rule(r: Rule, full: bool) -> dict[str, Any]:
    d: dict[str, Any] = {"rule_id": r.rule_id, "version": r.version, "kind": r.kind.value, "scope": list(r.scope),
                         "applies_to": list(r.applies_to), "requires": list(r.requires),
                         "permits": list(r.permits), "valid_from_tick": r.valid_from_tick,
                         "valid_until_tick": r.valid_until_tick, "expression": _predicate(r.expression)}
    if full and r.description:
        d["description"] = r.description
    return d


def engine_input_projection(bundle: ObservationBundle, target: TargetDefinition | None,
                            direction: SweepDirection, profile: EngineProfile) -> dict[str, Any]:
    """EIP/1 of one direction. FORWARD never sees the target; INVERSE sees only its goals (no author)."""
    if direction is SweepDirection.FORWARD and target is not None:
        raise EipError("FORWARD receives no target (T08)")
    if direction is SweepDirection.INVERSE and target is None:
        raise EipError("INVERSE needs the observation-based target")
    full = profile.text_policy is TextPolicy.FULL_PUBLIC_DECLARATION
    topo = bundle.observable_topology
    nodes = []
    for n in sorted(topo.nodes, key=lambda x: x.node_id):
        nd: dict[str, Any] = {"node_id": n.node_id, "node_type": n.node_type, "version": n.version,
                              "attributes": [{"attribute_id": a.attribute_id, "name": a.name,
                                              "domain_ref": a.domain_ref, "applicability": a.applicability.value}
                                             for a in sorted(n.attributes, key=lambda x: x.attribute_id)]}
        if full:
            nd["label"] = n.label
        nodes.append(nd)
    eip: dict[str, Any] = {
        "eip_version": EIP_VERSION,
        "direction": direction.value,
        "up_to_tick": bundle.up_to_tick,
        "topology": {
            "nodes": nodes,
            "relations": [{"relation_id": r.relation_id, "relation_type": r.relation_type.value, "source": r.source,
                           "target": r.target, "version": r.version}
                          for r in sorted(topo.relations, key=lambda x: x.relation_id)],
            "value_domains": [{"domain_id": d.domain_id, "version": d.version, "symbols": list(d.symbols)}
                              for d in sorted(topo.value_domains, key=lambda x: x.domain_id)]},
        "rules": [_rule(r, full) for r in sorted(bundle.observable_rules.rules, key=lambda x: x.rule_id)],
        # ordered sequences stay in their order (05.1): contexts by sequence, observations as F04 serialised them
        "contexts": [{"sequence": c.sequence, "tick": c.tick,
                      "observations": [{"observation_id": o.observation_id, "source_id": o.source_id, "tick": o.tick,
                                        "observed_at_tick": o.observed_at_tick, "attribute_ref": o.attribute_ref,
                                        "status": o.status.value, "value": o.value, "references": list(o.references)}
                                       for o in c.observations]}
                     for c in bundle.contexts],
        "source_register": [{"source_id": e.source_id, "first_tick": e.first_tick, "last_tick": e.last_tick,
                             "continuity": e.continuity.value,
                             "gaps": [g.model_dump(mode="json") for g in e.gaps]}
                            for e in sorted(bundle.source_register.entries, key=lambda x: x.source_id)],
    }
    if target is not None:
        eip["target"] = {"goals": [{"goal_id": g.goal_id, "subject_ref": g.subject_ref, "property": g.property.value,
                                    "rule_ref": g.rule_ref, "value": g.value}
                                   for g in sorted(target.goals, key=lambda x: x.goal_id)]}
    return eip


def engine_input_hash(eip: dict[str, Any]) -> str:
    return domain_hash("engine_input", "1", eip)


def public_ids(eip: dict[str, Any]) -> dict[str, set[str]]:
    """Identifiers an engine may refer to (evidence validation, 07.4)."""
    obs = {o["observation_id"] for c in eip["contexts"] for o in c["observations"]}
    attrs = {a["attribute_id"] for n in eip["topology"]["nodes"] for a in n["attributes"]}
    return {"observations": obs, "attributes": attrs,
            "nodes": {n["node_id"] for n in eip["topology"]["nodes"]},
            "relations": {r["relation_id"] for r in eip["topology"]["relations"]},
            "rules": {r["rule_id"] for r in eip["rules"]},
            "goals": {g["goal_id"] for g in eip.get("target", {}).get("goals", [])}}
