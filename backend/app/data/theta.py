"""Θ preview (S₁.1 v1.1 09.8): pure composition of F03 emulation and F04 observation for chosen definition
revisions. Nothing is stored, no bundle enters the store, nothing reaches F05/F08. Lives in F10 because
`app.observation` must not import `app.emulator` (import rules, C-17)."""

from __future__ import annotations

from fractions import Fraction

from ..contracts.common import Applicability, ObservationStatus
from ..contracts.data import PreviewLimits, ThetaPreview, ThetaTick
from ..contracts.f01 import TopologyDefinition
from ..contracts.f02 import GovernanceDefinition
from ..contracts.f03 import ScenarioDefinition
from ..contracts.f04_public import TargetDefinition
from ..contracts.f04_record import ObservationConfig
from ..contracts.f06 import WeightSet
from ..core.errors import CiraError
from ..emulator import run_scenario
from ..observation import observable_rules, observable_topology, observe, validate_target
from ..topology import seal


class PreviewLimit(ValueError):
    """PREVIEW_LIMIT_EXCEEDED"""


def theta_preview(topo: TopologyDefinition, gov: GovernanceDefinition, scn: ScenarioDefinition,
                  cfg: ObservationConfig, target: TargetDefinition | None, weights: WeightSet | None,
                  max_ticks: int, max_nodes: int) -> ThetaPreview:
    if len(topo.nodes) > max_nodes:
        raise PreviewLimit(f"topology has {len(topo.nodes)} nodes > preview limit {max_nodes}")
    if scn.tick_count > max_ticks:
        raise PreviewLimit(f"scenario has {scn.tick_count} ticks > preview limit {max_ticks}")
    it = seal(topo)
    emu = run_scenario(scn, it, gov)
    run = observe(cfg, it, gov, emu.states)
    w_default = Fraction(weights.default_weight.n, weights.default_weight.d) if weights else Fraction(1)
    w = {e.attribute_ref: Fraction(e.weight.n, e.weight.d) for e in (weights.weights if weights else ())}
    ticks = []
    for to in run.ticks:
        obs = {o.attribute_ref: o.status for o in to.context.observations}
        st = emu.states[to.tick]
        applicable = [v.attribute_ref for v in st.values if v.applicability is Applicability.APPLICABLE]
        ref_mass = sum((w.get(a, w_default) for a in applicable), Fraction(0))
        obs_mass = sum((w.get(a, w_default) for a in applicable if obs.get(a) is ObservationStatus.KNOWN), Fraction(0))
        frac = (obs_mass / ref_mass) if ref_mass else None
        ticks.append(ThetaTick(
            tick=to.tick, known=sum(1 for s in obs.values() if s is ObservationStatus.KNOWN),
            unknown=sum(1 for s in obs.values() if s is ObservationStatus.UNKNOWN),
            not_applicable=sum(1 for s in obs.values() if s is ObservationStatus.NOT_APPLICABLE),
            bundle="AVAILABLE" if to.bundle is not None else "CONTEXT_INCOMPLETE",
            serialization_profile=to.bundle.serialization_profile if to.bundle else None,
            observations_used=to.bundle.budget_usage.observations if to.bundle else None,
            bytes_used=to.bundle.budget_usage.bytes if to.bundle else None,
            m06_projection_n=frac.numerator if frac is not None else None,
            m06_projection_d=frac.denominator if frac is not None else None))
    validity: str = "NOT_APPLICABLE"
    problems: tuple[str, ...] = ()
    if target is not None:
        try:
            validate_target(target, observable_topology(cfg, it), observable_rules(cfg, gov))
            validity = "VALID"
        except CiraError as e:
            validity, problems = "INVALID", (e.message[:1000],)
    return ThetaPreview(limits=PreviewLimits(max_nodes=max_nodes, max_ticks=max_ticks),
                        visible_nodes=tuple(sorted(n.node_id for n in run.observable_topology.nodes)),
                        observable_attributes=sum(len(n.attributes) for n in run.observable_topology.nodes),
                        ticks=tuple(ticks), target_validity=validity, target_problems=problems)  # type: ignore[arg-type]
