"""Evidence validation of a direction document against the engine input it answers (S₁.1 v1.1 07.4).

References must resolve inside the engine input or the document's own trace; SOURCE_OBSERVATION values must equal
an observed value of the same attribute; reconstructed attributes must be observable; goals must be the target's.
Tick and attempt come from the correlation, never from the document. The result is a list of violations — nothing
is repaired or dropped.
"""

from __future__ import annotations

from typing import Any

from ..contracts.common import EpistemicClass, ReconstructionStatus
from ..contracts.f05 import SweepDirection, TerminationReason
from ..contracts.f05_live import CallCorrelation, DirectionResultDocument
from ..contracts.s1_common import ContentRef
from .projection import public_ids

ALLOWED_TERMINATION = {TerminationReason.CONVERGED, TerminationReason.ENGINE_REPORTED_STOP,
                       TerminationReason.BUDGET_EXHAUSTED, TerminationReason.ERROR}


class EvidenceValidator:
    def validate(self, doc: DirectionResultDocument, eip: dict[str, Any], c: CallCorrelation,
                 raw_ref: ContentRef | None = None) -> tuple[str, tuple[tuple[str, str], ...]]:
        v: list[tuple[str, str]] = []
        ids = public_ids(eip)
        if doc.direction is not c.direction or eip.get("direction") != c.direction.value:
            v.append(("direction", "document, engine input and correlation disagree"))
        steps = [s.step_id for s in doc.trace]
        if len(set(steps)) != len(steps):
            v.append(("trace", "duplicate step_id"))
        if len({s.step_seq for s in doc.trace}) != len(doc.trace):
            v.append(("trace", "duplicate step_seq"))
        own = set(steps)
        evidence = ids["observations"] | own
        public = ids["observations"] | ids["attributes"] | ids["nodes"] | ids["relations"] | ids["rules"] | own
        if doc.termination.reason not in ALLOWED_TERMINATION:
            v.append(("termination", f"{doc.termination.reason.value} is set by the execution, not by the engine"))
        observed: dict[str, dict[str, Any]] = {o["observation_id"]: o for ctx in eip["contexts"]
                                               for o in ctx["observations"]}
        seen: set[str] = set()
        for val in doc.output.values:
            a = val.attribute_ref
            if a in seen:
                v.append((f"values.{a}", "attribute reconstructed twice"))
            seen.add(a)
            if a not in ids["attributes"]:
                v.append((f"values.{a}", "attribute not in the observable topology"))
            for d in val.derived_from:
                if d not in evidence:
                    v.append((f"values.{a}.derived_from", f"{d} is neither an observation nor an own step"))
            if val.epistemic_class is EpistemicClass.SOURCE_OBSERVATION and \
                    val.status is ReconstructionStatus.DETERMINED:
                same = [observed[d] for d in val.derived_from if d in observed and observed[d]["attribute_ref"] == a]
                if not same:
                    v.append((f"values.{a}", "SOURCE_OBSERVATION without an observation of this attribute"))
                elif any(o["status"] != "KNOWN" or o["value"] != val.value for o in same):
                    v.append((f"values.{a}", "SOURCE_OBSERVATION value differs from the observed value"))
        for rel in doc.output.relations:
            for d in rel.derived_from:
                if d not in evidence:
                    v.append((f"relations.{rel.relation_key}", f"{d} is neither an observation nor an own step"))
            for end in (rel.source, rel.target):
                if end not in ids["nodes"] and end not in ids["attributes"]:
                    v.append((f"relations.{rel.relation_key}", f"{end} is not public"))
        for g in doc.output.gaps:
            for d in g.source_refs:
                if d not in evidence:
                    v.append((f"gaps.{g.gap_id}", f"{d} is neither an observation nor an own step"))
        for s in doc.trace:
            for r in s.input_refs:
                if r not in public:
                    v.append((f"trace.{s.step_id}.input_refs", f"{r} is not in the engine input"))
        if doc.direction is SweepDirection.INVERSE:
            for ta in doc.target_assessment or ():
                if ta.goal_id not in ids["goals"]:
                    v.append((f"target_assessment.{ta.goal_id}", "goal not in the target"))
                for d in ta.derived_from:
                    if d not in evidence:
                        v.append((f"target_assessment.{ta.goal_id}", f"{d} is neither an observation nor an own step"))
            for p in doc.proposals:
                for r in p.subject_refs:
                    if r not in public:
                        v.append((f"proposals.{p.proposal_id}", f"{r} is not in the engine input"))
        return ("EVIDENCE_INVALID" if v else "VALID"), tuple(v)
