"""Prompt compiler (S₁.1 v1.1 07.3, 07.7). Pure: EIP + profile + compiler view ⇒ ModelRequest.

Instruction text = the profile's direction instructions (SFE style: mandate, laws, falsifiers) plus a fixed output
contract. Data travels only as one DATA_JSON part — canonical JSON of the EIP — and is never interpolated into
instruction text. Nothing in the request identifies the experiment, the run, the binding or the call.
"""

from __future__ import annotations

from typing import Any

from ..contracts.f05 import SweepDirection
from ..contracts.f05_live import CompilerBindingView, EngineProfile, MessagePart, ModelRequest
from ..core.canon_s1 import domain_hash
from ..core.canonical_json import canonical_str

OUTPUT_CONTRACT = """Output contract (cira.direction_result/1.0.0). Answer with exactly one JSON object and nothing else:
{"document_version": "cira.direction_result/1.0.0", "direction": <the direction of the engine input>,
 "output": {"values": [{"attribute_ref", "status": DETERMINED|UNDETERMINED|NOT_APPLICABLE, "value"?,
                        "epistemic_class"?, "derived_from"?: [...], "reference_status"?}],
            "relations"?: [...], "gaps"?: [...], "open_relations"?: [...]},
 "trace": [{"step_id": "step:<local>", "step_seq": <int>, "epistemic_class", "input_refs"?, "output_refs"?,
            "operator_ref"?, "sigma_ref"?, "engine_note"?}],
 "termination": {"reason": CONVERGED|ENGINE_REPORTED_STOP|BUDGET_EXHAUSTED|ERROR, "steps_executed": <int>},
 "target_assessment": [{"goal_id", "status": MET|NOT_MET|UNDETERMINED, "derived_from"?}]   (INVERSE only),
 "proposals"?: [{"proposal_id", "subject_refs", "description_from_engine"}]                   (INVERSE only)}
Laws: refer only to identifiers present in the engine input or to step_ids of your own trace. A value with
epistemic_class SOURCE_OBSERVATION equals the observed value it is derived from. DETERMINED needs a value and an
epistemic class other than OPEN_REFERENCE; whatever is not determinable stays UNDETERMINED. No extra keys."""


def request_hash(req: ModelRequest) -> str:
    """H₁('model_request', ModelRequest) — no correlation, no binding (L5′)."""
    return domain_hash("model_request", "1", req.model_dump(mode="json"))


class PromptCompiler:
    def compile(self, eip: dict[str, Any], direction: SweepDirection, profile: EngineProfile,
                view: CompilerBindingView) -> ModelRequest:
        if eip.get("direction") != direction.value:
            raise ValueError("engine input direction differs from the compiled direction")
        instructions = profile.forward_instructions if direction is SweepDirection.FORWARD \
            else profile.inverse_instructions
        return ModelRequest(
            family_id=view.family_id, model_id=view.model_id,
            messages=(MessagePart(role="system", kind="INSTRUCTION", content=instructions + "\n\n" + OUTPUT_CONTRACT),
                      MessagePart(role="user", kind="DATA_JSON", content=canonical_str(eip))),
            parameters=dict(sorted(view.parameters.items())))
