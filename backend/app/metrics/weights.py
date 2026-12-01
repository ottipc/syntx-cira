"""Weight-set validation (S₁.1 v1.1 09.5 DR-06; OD-23.a SPARSE_ALLOWED). Pure F06 port; F06 stays the writer of
`weight_set`. The metric kernel (m01…m11) is not touched."""

from __future__ import annotations

from fractions import Fraction

from ..contracts.common import Applicability
from ..contracts.data import WeightValidation
from ..contracts.f01 import ImmutableTopology
from ..contracts.f06 import WeightSet


def validate_weights(topology: ImmutableTopology, ws: WeightSet) -> WeightValidation:
    decl = {a.attribute_id: a.applicability for n in topology.definition.nodes for a in n.attributes}
    problems: list[str] = []
    seen: set[str] = set()
    for e in ws.weights:
        if e.attribute_ref in seen:
            problems.append(f"{e.attribute_ref}: more than one weight")
        seen.add(e.attribute_ref)
        if e.attribute_ref not in decl:
            problems.append(f"{e.attribute_ref}: not an attribute of the topology")
        elif decl[e.attribute_ref] is Applicability.NOT_APPLICABLE:
            problems.append(f"{e.attribute_ref}: weight on a NOT_APPLICABLE attribute")
    explicit = {e.attribute_ref: Fraction(e.weight.n, e.weight.d) for e in ws.weights}
    default = Fraction(ws.default_weight.n, ws.default_weight.d)
    applicable = [a for a, ap in decl.items() if ap is Applicability.APPLICABLE]
    mass = sum((explicit.get(a, default) for a in applicable), Fraction(0))
    return WeightValidation(
        structure="INVALID" if problems else "VALID",
        mass="NOT_APPLICABLE" if not applicable else ("POSITIVE" if mass > 0 else "ZERO"),
        explicit_weights=len(ws.weights), applicable_attributes=len(applicable),
        total_mass_n=mass.numerator, total_mass_d=mass.denominator, problems=tuple(problems))
