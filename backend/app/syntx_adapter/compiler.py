"""Prompt compiler (S₁.1 v1.1 07.3, 07.7). Pure: EIP + profile + compiler view ⇒ ModelRequest.

Instruction text = the profile's direction instructions (SFE style: mandate, laws, falsifiers) plus a fixed output
contract. Data travels only as one DATA_JSON part — canonical JSON of the EIP — and is never interpolated into
instruction text. Nothing in the request identifies the experiment, the run, the binding or the call.
"""

from __future__ import annotations

from typing import Any

from ..contracts.f05 import SweepDirection
from ..contracts.f05_live import CompilerBindingView, DirectionResultDocument, EngineProfile, MessagePart, ModelRequest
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
epistemic class other than OPEN_REFERENCE; whatever is not determinable stays UNDETERMINED. No extra keys.
Form rules: (1) A FORWARD document omits the keys target_assessment and proposals entirely: neither null nor [].
(2) In both directions, output.values[].attribute_ref is only an attribute identifier of the engine input
(topology.nodes[].attributes[].attribute_id, attr:<node>/<name>); goals are assessed only in target_assessment."""


def _schema_reference() -> str:
    """Object shapes and closed value sets, generated from DirectionResultDocument (P5.1: the first live run showed a
    value outside a set the contract text did not spell out). Generated, so contract text and schema cannot drift."""
    defs = DirectionResultDocument.model_json_schema()["$defs"]
    enums = {n: d["enum"] for n, d in defs.items() if "enum" in d}
    # TRUNCATED and CANCELLED are set by CIRA, not reported by a model
    enums["TerminationReason"] = [v for v in enums["TerminationReason"] if v not in ("TRUNCATED", "CANCELLED")]

    def kind(prop: dict[str, Any]) -> str:
        for cand in (prop, prop.get("items", {}), *prop.get("anyOf", [])):
            ref = cand.get("$ref") or cand.get("items", {}).get("$ref", "")
            name = ref.rsplit("/", 1)[-1]
            if name:
                return f": {name}" + ("[]" if "items" in cand or cand.get("type") == "array" else "")
        return ""

    shapes = []
    for name, d in sorted(defs.items()):
        if d.get("type") != "object":
            continue
        req = set(d.get("required", []))
        fields = ", ".join(f"{k}{'' if k in req else '?'}{kind(v)}" for k, v in d["properties"].items())
        shapes.append(f"  {name} {{{fields}}}")
    values = [f"  {n} = {'|'.join(map(str, v))}" for n, v in sorted(enums.items())]
    return ("Shapes (field? = optional, X[] = list of X):\n" + "\n".join(shapes) +
            "\noperator_ref is one of the *OperatorRef shapes. Closed value sets (use exactly these strings):\n" +
            "\n".join(values))


OUTPUT_CONTRACT = OUTPUT_CONTRACT + "\n" + _schema_reference()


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
