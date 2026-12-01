"""LiveAdapter (S₁.1 v1.1 07.7): the S₀ EngineAdapter protocol, unchanged, with kind LIVE.

Per direction: EIP/1 → compile → port.record_request → port.invoke → (RECEIVED: transduce → validate) → result.
Executed but rejected (refusal, invalid output, invalid evidence, merge without capability) ⇒ AdapterResult with
error + termination ERROR ⇒ SweepRun FAILED without a result. Not sent or not answered ⇒ error only ⇒ BLOCKED.
Every direction and attempt ends with exactly one live_sweep_record. No wall clock in this path.
"""

from __future__ import annotations

from ...contracts.common import (AdapterKind, ErrorCodeC, ErrorRecord, FieldId, RecoveryAction, load)
from ...contracts.f04_public import ObservationBundle, TargetDefinition
from ...contracts.f05 import (AdapterDescriptor, OperatorRegistry, SweepDirection, TerminationReason,
                              TerminationRecord)
from ...contracts.f05_live import (CallCorrelation, CompilerBindingView, Disposition, EngineProfile,
                                   InvocationEvidenceView, LiveSweepRecord, ProviderRequestRecord, Validation)
from ...core.ids import sweep_id
from ..compiler import PromptCompiler, request_hash
from ..evidence import EvidenceValidator
from ..live_port import LivePort
from ..projection import EipError, engine_input_hash, engine_input_projection
from ..protocol import AdapterResult, ProposalDraft
from ..transducer import OutputTransducer, TransduceError


def _err(code: ErrorCodeC, tick: int, msg: str, rec: RecoveryAction = RecoveryAction.RESWEEP) -> ErrorRecord:
    return ErrorRecord(code=code, field=FieldId.F05, tick=tick, message=msg[:500], recovery=rec)


class LiveAdapter:
    def __init__(self, view: CompilerBindingView, profile: EngineProfile, correlation_base: CallCorrelation,
                 port: LivePort) -> None:
        self.view = view
        self.profile = profile
        self.base = correlation_base
        self.port = port
        self.compiler = PromptCompiler()
        self.transducer = OutputTransducer()
        self.validator = EvidenceValidator()
        self._d = load(AdapterDescriptor, {
            "adapter_id": "adapter.live", "kind": AdapterKind.LIVE.value, "adapter_version": "1.0.0",
            "engine_version": None, "is_fixture": False,
            "capabilities": {"forward": True, "inverse": True, "merge": profile.merge_capability, "trace": True}})

    @property
    def descriptor(self) -> AdapterDescriptor:
        return self._d

    def available(self) -> bool:
        return self.port.available()

    def registry(self) -> OperatorRegistry | None:
        return None  # labels are LABEL_UNAVAILABLE for LIVE (DEP-08)

    def forward(self, bundle: ObservationBundle, attempt: int) -> AdapterResult:
        return self._run(SweepDirection.FORWARD, bundle, None, attempt)

    def inverse(self, bundle: ObservationBundle, target: TargetDefinition, attempt: int) -> AdapterResult:
        return self._run(SweepDirection.INVERSE, bundle, target, attempt)

    # ---- one direction -------------------------------------------------------------------------------------
    def _run(self, d: SweepDirection, bundle: ObservationBundle, target: TargetDefinition | None,
             attempt: int) -> AdapterResult:
        t = bundle.up_to_tick
        corr = self.base.model_copy(update={"direction": d, "tick": t, "attempt": attempt})
        sid = sweep_id(d.value, t, attempt)

        def record(disposition: Disposition, validation: Validation, ev: InvocationEvidenceView | None,
                   rh: str | None, violations: tuple[tuple[str, str], ...] = ()) -> None:
            self.port.record_sweep(LiveSweepRecord(
                correlation=corr, sweep_id=sid, binding_hash=self.view.binding_hash, request_hash=rh,
                response_kind=ev.response_kind if ev is not None else "REJECTED_BEFORE_SEND",
                model_evidence=ev.model_evidence if ev is not None else None, disposition=disposition,
                validation=validation, violations=violations[:200], raw_ref=ev.raw_ref if ev is not None else None))

        try:
            eip = engine_input_projection(bundle, target, d, self.profile)
            mreq = self.compiler.compile(eip, d, self.profile, self.view)
        except (EipError, ValueError) as e:
            record("NOT_SENT", "NOT_APPLICABLE", None, None, (("engine_input", str(e)[:300]),))
            return AdapterResult(error=_err(ErrorCodeC.SCHEMA_VIOLATION, t, f"engine input not expressible: {e}",
                                            RecoveryAction.RESERIALIZE))
        rh = request_hash(mreq)
        req = ProviderRequestRecord(correlation=corr, binding_hash=self.view.binding_hash, profile=self.view.profile,
                                    engine_input_hash=engine_input_hash(eip), model_request=mreq, request_hash=rh)
        self.port.record_request(req)
        ev = self.port.invoke(req)
        if ev.response_kind != "RECEIVED":
            assert ev.semantic_error is not None
            disp: Disposition = {"REJECTED_BEFORE_SEND": "NOT_SENT", "SEND_UNCERTAIN": "UNCERTAIN"}.get(
                ev.response_kind, "NO_RESULT")  # type: ignore[assignment]
            record(disp, "NOT_APPLICABLE", ev, rh)
            return AdapterResult(error=ev.semantic_error)

        def failed(code: ErrorCodeC, msg: str, disposition: Disposition, validation: Validation,
                   violations: tuple[tuple[str, str], ...] = ()) -> AdapterResult:
            record(disposition, validation, ev, rh, violations)
            return AdapterResult(error=_err(code, t, msg),
                                 termination=TerminationRecord(reason=TerminationReason.ERROR, steps_executed=0,
                                                               engine_message=f"rejected: {code.value}"))

        if ev.finish == "CONTENT_FILTER":
            return failed(ErrorCodeC.MODEL_REFUSED, "the model refused the request", "REFUSED", "NOT_APPLICABLE")
        assert ev.raw_ref is not None
        doc = self.transducer.to_document(self.port.raw_text(ev.raw_ref), d)
        if isinstance(doc, TransduceError):
            return failed(ErrorCodeC.OUTPUT_INVALID, f"{doc.kind}: {doc.detail}", "REJECTED_OUTPUT", "OUTPUT_INVALID",
                          ((doc.kind, doc.detail[:300]),))
        status, violations = self.validator.validate(doc, eip, corr, ev.raw_ref)
        if violations:
            return failed(ErrorCodeC.EVIDENCE_INVALID, f"{len(violations)} evidence violation(s): "
                          f"{violations[0][0]}: {violations[0][1]}", "REJECTED_EVIDENCE", "EVIDENCE_INVALID",
                          violations)
        if doc.merged is not None and (not self.profile.merge_capability or d is SweepDirection.FORWARD):
            return failed(ErrorCodeC.CAPABILITY_VIOLATION, "merged output without the declared merge capability"
                          if not self.profile.merge_capability else "merged output only from the INVERSE direction",
                          "REJECTED_CAPABILITY", "CAPABILITY_VIOLATION", (("merged", "not permitted"),))
        term = doc.termination
        if ev.finish == "LENGTH":  # valid but cut by the output limit ⇒ PARTIAL (v1.1 08.5)
            term = TerminationRecord(reason=TerminationReason.TRUNCATED, steps_executed=term.steps_executed,
                                     budget=term.budget, last_step_seq=term.last_step_seq,
                                     engine_message="output limit reached")
        record("ACCEPTED", "VALID", ev, rh)
        return AdapterResult(output=doc.output, steps=doc.trace, termination=term,
                             target_assessment=doc.target_assessment or (),
                             proposals=tuple(ProposalDraft(p.proposal_id, p.subject_refs, p.description_from_engine)
                                             for p in doc.proposals),
                             merged=doc.merged)
