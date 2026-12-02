"""Execution service (S₁.1 v1.1 08.3–08.7): the only code that sends a model request.

Per slot (correlation): reuse a captured response (no second send), block on an uncertain send until the owner
reconciles, otherwise open a new transport try. Per try: PREPARED → guards (1)–(5) → rate → (6) reservation +
DISPATCH_INTENT in one transaction under the approval lock → send → protocol event per observed phase. Transport
retries only after NOT_SENT_CONFIRMED or a provider-declared "not processed", within `transport_max_sends`; an
uncertain send is never retried automatically. F05 gets back only the InvocationEvidenceView (T20).
"""

from __future__ import annotations

import base64
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ..contracts.ai import ModelConfig, ParameterSet, ProviderConfig
from ..contracts.common import ErrorCodeC, ErrorRecord, FieldId, RecoveryAction
from ..contracts.data import DatasetUseView
from ..contracts.execution import CallRecord, DispatchState, RawResponse, RunApproval
from ..contracts.f05_live import InvocationEvidenceView, ModelEvidence, ProviderRequestRecord
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef, DatasetOrigin
from ..core.canon_s1 import domain_hash
from ..plugins import PluginRegistry, PluginUnknown
from ..plugins.base import ProviderError, ProviderResponse, TransportFailure, WireRequest, WireResponse
from ..store import ArtifactStore, FieldReader, FieldWriter
from .ai_config import AIConfigService
from .approval import ApprovalService
from .calls import CallProtocol, make_key
from .egress import allowed
from .ratelimit import RateLimiter
from .transport import HttpTransport
from .vault import Vault, VaultUnavailable

RETRY_BACKOFF_S = 1.0  # first retry without Retry-After waits 1 s, then 2 s
RAW_HEADERS = frozenset({"content-type", "content-length", "retry-after", "x-request-id", "openai-processing-ms",
                         "openai-model"})
RECOVERY = {ErrorCodeC.NOT_APPROVED: RecoveryAction.APPROVE_RUN, ErrorCodeC.LIMIT_REACHED: RecoveryAction.APPROVE_RUN,
            ErrorCodeC.CUSTOMER_DATA_NOT_ALLOWED: RecoveryAction.APPROVE_RUN,
            ErrorCodeC.DISPATCH_UNCERTAIN: RecoveryAction.RECONCILE_DISPATCH,
            ErrorCodeC.CREDENTIAL_INVALID: RecoveryAction.PROVIDE_CREDENTIAL,
            ErrorCodeC.INTERRUPTED: RecoveryAction.RESUME_DECISION,
            ErrorCodeC.DEFINITION_NOT_FROZEN: RecoveryAction.REVISE_DEFINITION,
            ErrorCodeC.CONTEXT_EXCEEDS_ENGINE: RecoveryAction.REVISE_DEFINITION,
            ErrorCodeC.CONTEXT_UNVERIFIED: RecoveryAction.REVISE_DEFINITION}
OUTCOME_REASON = {"RATE_LIMITED": ErrorCodeC.RATE_LIMITED, "AUTH_FAILED": ErrorCodeC.CREDENTIAL_INVALID,
                  "QUOTA_EXHAUSTED": ErrorCodeC.PROVIDER_QUOTA_EXHAUSTED, "PROVIDER_ERROR": ErrorCodeC.PROVIDER_ERROR}


@dataclass
class RunContext:
    """What F08 needs to judge one run (handed in by the composition root; never seen by F05)."""

    experiment_id: str
    approval_id: str | None
    subject_hash: str
    plan_hash: str
    binding_hash: str
    use_view: Callable[[], DatasetUseView]
    cancel: threading.Event = field(default_factory=threading.Event)


class _Guard(Exception):
    def __init__(self, code: ErrorCodeC, msg: str) -> None:
        super().__init__(msg)
        self.code, self.msg = code, msg


def _error(code: ErrorCodeC, tick: int, msg: str) -> ErrorRecord:
    return ErrorRecord(code=code, field=FieldId.F08, tick=tick, message=msg[:300],
                       recovery=RECOVERY.get(code, RecoveryAction.WAIT_AND_RETRY))


def request_hash_of(req: ProviderRequestRecord) -> str:
    return domain_hash("model_request", "1", req.model_request.model_dump(mode="json"))


class ExecutionService:
    def __init__(self, store: ArtifactStore, ai: AIConfigService, plugins: PluginRegistry, vault: Vault,
                 approvals: ApprovalService, calls: CallProtocol, egress_allowlist: tuple[str, ...] = (),
                 max_inflight: int = 4, rate: RateLimiter | None = None,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        self.store, self.ai, self.plugins, self.vault = store, ai, plugins, vault
        self.approvals, self.calls = approvals, calls
        self.egress = egress_allowlist
        self.http = HttpTransport()
        self.rate = rate or RateLimiter()
        self.sleep = sleep
        self._inflight = threading.BoundedSemaphore(max_inflight)
        self._approval_locks: dict[str, threading.Lock] = {}
        self._slot_locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def _lock(self, table: dict[str, threading.Lock], key: str) -> threading.Lock:
        with self._guard:
            return table.setdefault(key, threading.Lock())

    # ---- T20 helpers ----------------------------------------------------------------------------------------
    def _raw_ref(self, exp: str, env: Any) -> ContentRef:
        return ContentRef(artifact_type="raw_response", schema_version=schema_version_of("raw_response"),
                          content_hash=env.content_hash, locator=env.artifact_id)

    def response_text(self, ref: ContentRef, family_id: str) -> str:
        raw = FieldReader(self.store, FieldId.F08).get(ref.locator, "raw_response")
        assert isinstance(raw, RawResponse)
        parsed = self.plugins.provider(family_id).from_wire(
            WireResponse(raw.status_code, raw.headers, base64.b64decode(raw.body_b64)))
        return parsed.text if isinstance(parsed, ProviderResponse) else ""

    def _view_of(self, rec: CallRecord) -> InvocationEvidenceView:
        """Evidence view of a try that already ended (reuse on resume; no second send)."""
        t = rec.call_key.tick
        if rec.state is DispatchState.RESPONSE_CAPTURED:
            return InvocationEvidenceView(response_kind="RECEIVED", raw_ref=rec.raw_ref,
                                          finish=rec.finish if rec.finish in ("STOP", "LENGTH", "CONTENT_FILTER")
                                          else "UNKNOWN",  # type: ignore[arg-type]
                                          model_evidence=rec.model_evidence)
        if rec.state is DispatchState.SENT_UNKNOWN or rec.reason is ErrorCodeC.DISPATCH_UNCERTAIN:
            return InvocationEvidenceView(response_kind="SEND_UNCERTAIN", semantic_error=_error(
                ErrorCodeC.DISPATCH_UNCERTAIN, t, "send outcome unknown; owner reconciliation required"))
        if rec.state is DispatchState.NOT_SENT_GUARD:
            code = rec.reason or ErrorCodeC.NOT_APPROVED
            return InvocationEvidenceView(response_kind="REJECTED_BEFORE_SEND",
                                          semantic_error=_error(code, t, f"not sent: {code.value}"))
        code = rec.reason or ErrorCodeC.PROVIDER_ERROR
        return InvocationEvidenceView(response_kind="NO_RESPONSE", model_evidence=None,
                                      semantic_error=_error(code, t, f"no usable response: {code.value}"))

    # ---- guards 08.3 (1)–(5) and 08.6 ---------------------------------------------------------------------
    def _parts(self, binding_hash: str) -> tuple[Any, ProviderConfig, ModelConfig, ParameterSet, Any]:
        b = self.ai.binding(binding_hash)
        prov, mdl, par = self.ai._resolve(b.provider), self.ai._resolve(b.model), self.ai._resolve(b.parameters)
        assert isinstance(prov, ProviderConfig) and isinstance(mdl, ModelConfig) and isinstance(par, ParameterSet)
        try:
            plugin = self.plugins.provider(b.plugin_family)
        except PluginUnknown:
            raise _Guard(ErrorCodeC.NOT_APPROVED, f"plugin {b.plugin_family} not registered") from None
        return b, prov, mdl, par, plugin


    def _check(self, req: ProviderRequestRecord, run: RunContext, b: Any, prov: ProviderConfig, mdl: ModelConfig,
               par: ParameterSet, plugin: Any) -> tuple[RunApproval, int, int]:
        if run.cancel.is_set():
            raise _Guard(ErrorCodeC.INTERRUPTED, "run cancelled by the owner")
        if req.request_hash != request_hash_of(req) or req.binding_hash != run.binding_hash:  # (1)
            raise _Guard(ErrorCodeC.NOT_APPROVED, "request changed after compilation")
        if run.approval_id is None:  # (2)
            raise _Guard(ErrorCodeC.NOT_APPROVED, "no run approval")
        appr = self.approvals.get(run.approval_id)
        if appr.decision != "APPROVED" or appr.status != "ACTIVE":
            raise _Guard(ErrorCodeC.NOT_APPROVED, f"approval is {appr.decision}/{appr.status}")
        if appr.subject.content_hash != run.subject_hash or appr.plan_hash != run.plan_hash:
            raise _Guard(ErrorCodeC.NOT_APPROVED, "approval covers another subject or plan")
        if b.binding_hash not in appr.bindings:
            raise _Guard(ErrorCodeC.NOT_APPROVED, "approval does not cover this binding")
        if b.credential is not None and (b.credential, b.credential_version) not in appr.credential_versions:
            raise _Guard(ErrorCodeC.NOT_APPROVED, "credential version changed since the approval (rotation)")
        uv = run.use_view()  # (3)
        if not uv.definition_status_ok:
            raise _Guard(ErrorCodeC.DEFINITION_NOT_FROZEN, "a definition of the snapshot is no longer FROZEN")
        if uv.origin is DatasetOrigin.CUSTOMER and not (prov.customer_data_allowed and appr.customer_data):
            raise _Guard(ErrorCodeC.CUSTOMER_DATA_NOT_ALLOWED, "customer data not released for this endpoint/approval")
        if prov.auth_scheme != "NONE":  # (5)
            act = self.ai.active_version(b.credential or "")
            if act is None or act.secret_version != b.credential_version or \
                    self.vault.state(act.id, act.secret_version) != "COMMITTED":
                raise _Guard(ErrorCodeC.CREDENTIAL_INVALID, "sealed credential version is not active")
        if b.plugin_family != "fake" and not allowed(prov.endpoint, self.egress):
            raise _Guard(ErrorCodeC.NOT_APPROVED, "endpoint host not in CIRA_EGRESS_ALLOWLIST")
        n_in = plugin.count_tokens_locally(req.model_request, mdl)  # 08.6
        max_out = plugin.output_bound(mdl, par)
        if mdl.context_bound == "NONE" or n_in is None:
            raise _Guard(ErrorCodeC.CONTEXT_UNVERIFIED, "no declared context bound / no local token count")
        if max_out is None:
            raise _Guard(ErrorCodeC.CONTEXT_UNVERIFIED, "output bound unknown (output limit parameter / model maximum)")
        if isinstance(mdl.context_window_tokens, int) and n_in + max_out > mdl.context_window_tokens:
            raise _Guard(ErrorCodeC.CONTEXT_EXCEEDS_ENGINE,
                         f"input {n_in} + output {max_out} tokens exceed the window {mdl.context_window_tokens}")
        self._limit(appr, n_in, max_out)  # (4) preview; repeated under the lock before the reservation
        return appr, n_in, max_out

    def _limit(self, appr: RunApproval, n_in: int, max_out: int) -> None:
        u = self.approvals.usage(appr.id)
        lim = appr.limits
        if u.calls_used + u.calls_reserved + 1 > lim.max_calls:
            raise _Guard(ErrorCodeC.LIMIT_REACHED, "call limit of the approval reached")
        if u.out_used + u.out_reserved + max_out > lim.max_output_tokens_total:
            raise _Guard(ErrorCodeC.LIMIT_REACHED, "output token limit of the approval reached")
        if lim.max_input_tokens_total is not None and u.in_used + u.in_reserved + n_in > lim.max_input_tokens_total:
            raise _Guard(ErrorCodeC.LIMIT_REACHED, "input token limit of the approval reached")

    # ---- invocation ----------------------------------------------------------------------------------------
    def invoke(self, req: ProviderRequestRecord, request_ref: ContentRef, run: RunContext) -> InvocationEvidenceView:
        c = req.correlation
        slot = f"{c.experiment_id}|{c.cell_id}|{c.tick}|{c.direction.value}|{c.attempt}"
        with self._lock(self._slot_locks, slot):
            tries = self.calls.tries(c)
            sends = sum(1 for evs in tries if any(e.state is DispatchState.DISPATCH_INTENT for e in evs))
            if tries:
                last = tries[-1][-1]
                authorized = last.resolution == "AUTHORIZE_RESEND" or any(
                    m.get("resend_authorized") == last.call_key.call_event_id for m in self.store.metas(c.experiment_id))
                if last.state is DispatchState.RESPONSE_CAPTURED:
                    return self._view_of(last)
                if last.state in (DispatchState.SENT_UNKNOWN, DispatchState.TERMINAL_ERROR) and not authorized:
                    return self._view_of(last)
                if last.state not in (DispatchState.NOT_SENT_GUARD, DispatchState.NOT_SENT_CONFIRMED,
                                      DispatchState.TERMINAL_ERROR):
                    return self._view_of(last)  # an open try of another process — never sent twice
            n = len(tries)
            while True:
                view, retry = self._try(req, request_ref, run, n, sends)
                if not retry:
                    return view
                n, sends = n + 1, sends + 1

    def _try(self, req: ProviderRequestRecord, request_ref: ContentRef, run: RunContext, n: int,
             sends: int) -> tuple[InvocationEvidenceView, bool]:
        c = req.correlation
        key = make_key(c, n)
        try:
            b, prov, mdl, par, plugin = self._parts(run.binding_hash)
        except _Guard as g:
            b = self.ai.binding(run.binding_hash)
            plugin = None
            rec = self.calls.first(key, request_ref=request_ref, request_hash=req.request_hash,
                                   binding_hash=req.binding_hash, credential=b.credential,
                                   credential_version=b.credential_version)
            self.calls.next(rec, DispatchState.NOT_SENT_GUARD, reason=g.code)
            return InvocationEvidenceView(response_kind="REJECTED_BEFORE_SEND",
                                          semantic_error=_error(g.code, c.tick, g.msg)), False
        appr_ref = self.approvals.ref(run.approval_id) if run.approval_id else None
        rec = self.calls.first(key, request_ref=request_ref, request_hash=req.request_hash,
                               binding_hash=req.binding_hash, credential=b.credential,
                               credential_version=b.credential_version, approval=appr_ref)

        def guard_fail(code: ErrorCodeC, msg: str) -> tuple[InvocationEvidenceView, bool]:
            self.calls.next(rec, DispatchState.NOT_SENT_GUARD, reason=code)
            return InvocationEvidenceView(response_kind="REJECTED_BEFORE_SEND",
                                          semantic_error=_error(code, c.tick, msg)), False

        if sends >= b.transport_max_sends:
            return guard_fail(ErrorCodeC.PROVIDER_ERROR, f"transport_max_sends ({b.transport_max_sends}) used up")
        try:
            appr, n_in, max_out = self._check(req, run, b, prov, mdl, par, plugin)
        except _Guard as g:
            return guard_fail(g.code, g.msg)
        if not self.rate.acquire((prov.endpoint, b.credential or "-"), prov.rate_limit_rpm, prov.rate_limit_tpm,
                                 n_in + max_out, float(appr.limits.timeout_s)):
            return guard_fail(ErrorCodeC.RATE_LIMITED, "rate limit of the endpoint not free within the timeout")
        with self._lock(self._approval_locks, appr.id):  # (4) + (6) atomic against concurrent slots (INV-15)
            try:
                self._limit(appr, n_in, max_out)
            except _Guard as g:
                return guard_fail(g.code, g.msg)
            with self.calls.txn():
                rec = self.calls.next(rec, DispatchState.DISPATCH_INTENT, reservation="RESERVED",
                                      reserved_output_tokens=max_out, reserved_input_tokens=n_in)
        return self._send(req, rec, b, prov, mdl, plugin, appr, sends)

    def _headers(self, prov: ProviderConfig, b: Any) -> dict[str, str]:
        if prov.auth_scheme == "NONE":
            return {}
        secret = self.vault.get(b.credential, b.credential_version)
        if prov.auth_scheme == "BEARER":
            return {"Authorization": f"Bearer {secret}"}
        return {prov.auth_header_name or "X-Api-Key": secret}

    def _store_raw(self, rec: CallRecord, resp: WireResponse, truncated: bool) -> ContentRef:
        raw = RawResponse(call_key=rec.call_key, status_code=resp.status,
                          headers=tuple(sorted((k.lower(), v) for k, v in resp.headers if k.lower() in RAW_HEADERS)),
                          body_b64=base64.b64encode(resp.body).decode("ascii"), size_bytes=len(resp.body),
                          truncated=truncated)
        env = FieldWriter(self.store, FieldId.F08, rec.call_key.experiment_id, "cira.execution.dispatch", "1.0.0").put(
            "raw_response", raw, "raw:" + rec.call_key.call_event_id.split(":")[1], rec.call_key.tick)
        return self._raw_ref(rec.call_key.experiment_id, env)

    def _send(self, req: ProviderRequestRecord, rec: CallRecord, b: Any, prov: ProviderConfig, mdl: ModelConfig,
              plugin: Any, appr: RunApproval, sends: int) -> tuple[InvocationEvidenceView, bool]:
        t = rec.call_key.tick
        state = {"rec": rec}
        try:
            wire = plugin.to_wire(req.model_request, prov, mdl)
            wire = WireRequest(wire.url, tuple(sorted({**dict(wire.headers), **self._headers(prov, b)}.items())),
                               wire.body)
        except (VaultUnavailable, KeyError, ValueError):
            state["rec"] = self.calls.next(rec, DispatchState.NOT_SENT_CONFIRMED, reservation="RELEASED",
                                           outcome="AUTH_FAILED", reason=ErrorCodeC.CREDENTIAL_INVALID)
            return InvocationEvidenceView(response_kind="NO_RESPONSE", semantic_error=_error(
                ErrorCodeC.CREDENTIAL_INVALID, t, "credential not readable from the vault")), False

        def on_status(code: int) -> None:
            state["rec"] = self.calls.next(state["rec"], DispatchState.SENT_CONFIRMED)

        transport = plugin.transport() or self.http
        with self._inflight:
            res = transport.send(wire, float(appr.limits.timeout_s), appr.limits.max_response_bytes, on_status)
        cur = state["rec"]
        retry_ok = sends + 1 < b.transport_max_sends
        if isinstance(res, TransportFailure):
            if res.stage == "BEFORE_CONNECT":
                outcome = "TIMEOUT" if res.kind == "TIMEOUT" else "TRANSPORT_ERROR"
                code = ErrorCodeC.PROVIDER_TIMEOUT if res.kind == "TIMEOUT" else ErrorCodeC.PROVIDER_ERROR
                self.calls.next(cur, DispatchState.NOT_SENT_CONFIRMED, reservation="RELEASED", outcome=outcome,
                                reason=code)
                return InvocationEvidenceView(response_kind="NO_RESPONSE", semantic_error=_error(
                    code, t, f"not sent ({res.kind.lower()})")), retry_ok
            if res.stage == "AFTER_CONNECT":
                self.calls.next(cur, DispatchState.SENT_UNKNOWN, outcome="TIMEOUT" if res.kind == "TIMEOUT"
                                else "UNKNOWN", reason=ErrorCodeC.DISPATCH_UNCERTAIN)
                return InvocationEvidenceView(response_kind="SEND_UNCERTAIN", semantic_error=_error(
                    ErrorCodeC.DISPATCH_UNCERTAIN, t, "connection lost before the status line")), False
            with self.calls.txn():  # AFTER_STATUS: sent, body lost or too large
                raw_ref = self._store_raw(cur, res.partial, True) if res.partial is not None else None
                self.calls.next(cur, DispatchState.TERMINAL_ERROR, reservation="CONSUMED", outcome="UNKNOWN",
                                reason=ErrorCodeC.PROVIDER_ERROR, raw_ref=raw_ref, usage_input_tokens="UNKNOWN",
                                usage_output_tokens="UNKNOWN")
            return InvocationEvidenceView(response_kind="NO_RESPONSE", semantic_error=_error(
                ErrorCodeC.PROVIDER_ERROR, t, f"response incomplete ({res.kind.lower()})")), False
        parsed = plugin.from_wire(res)
        with self.calls.txn():
            raw_ref = self._store_raw(cur, res, False)
            if isinstance(parsed, ProviderError):
                code = OUTCOME_REASON[parsed.kind]
                self.calls.next(cur, DispatchState.TERMINAL_ERROR, outcome=parsed.kind, reason=code, raw_ref=raw_ref,
                                reservation="RELEASED" if parsed.retryable_unprocessed else "CONSUMED",
                                usage_input_tokens="UNKNOWN", usage_output_tokens="UNKNOWN")
            else:
                ev = self._evidence(prov, mdl, plugin, parsed)
                self.calls.next(cur, DispatchState.RESPONSE_CAPTURED, reservation="CONSUMED", raw_ref=raw_ref,
                                outcome="REFUSED" if parsed.finish == "CONTENT_FILTER" else "RECEIVED",
                                model_evidence=ev, finish=parsed.finish,
                                usage_input_tokens=parsed.usage_in if parsed.usage_in is not None else "UNKNOWN",
                                usage_output_tokens=parsed.usage_out if parsed.usage_out is not None else "UNKNOWN")
        if isinstance(parsed, ProviderError):
            if parsed.retryable_unprocessed and retry_ok:
                ra = next((v for k, v in res.headers if k.lower() == "retry-after"), None)
                # Retry-After when given; otherwise exponential backoff, so the retries do not run into the same
                # limit within milliseconds
                wait = float(ra) if ra is not None and ra.strip().isdigit() else RETRY_BACKOFF_S * 2 ** sends
                self.sleep(min(wait, float(appr.limits.timeout_s)))
                return InvocationEvidenceView(response_kind="NO_RESPONSE", semantic_error=_error(
                    code, t, parsed.message or code.value)), True
            return InvocationEvidenceView(response_kind="NO_RESPONSE", semantic_error=_error(
                code, t, parsed.message or code.value)), False
        return InvocationEvidenceView(response_kind="RECEIVED", raw_ref=raw_ref, finish=parsed.finish,
                                      model_evidence=ev), False

    @staticmethod
    def _evidence(prov: ProviderConfig, mdl: ModelConfig, plugin: Any, parsed: ProviderResponse) -> ModelEvidence:
        rep = parsed.reported_model_id
        if rep is None:
            return ModelEvidence(requested_model_id=mdl.model_id, reported_model_id="UNKNOWN",
                                 evidence_kind="NOT_REPORTED")
        pinned = mdl.pinning == "PINNED" and plugin.attests_pinned(prov, mdl, rep)
        return ModelEvidence(requested_model_id=mdl.model_id, reported_model_id=rep,
                             evidence_kind="PINNED_ATTESTED" if pinned else "CLAIM_REPORTED")

    # ---- owner reconciliation (13.5, #55) ------------------------------------------------------------------
    def reconcile(self, cid: str, action: str) -> CallRecord:
        from ..core.errors import CiraError, ErrorCode
        exp = self.calls.locate(cid)
        if exp is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"call {cid} not found", field="F08", subjects=(cid,))
        last = self.calls.events(exp, cid)[-1]
        if action == "MARK_NOT_SENT":
            if last.state is not DispatchState.SENT_UNKNOWN:
                raise CiraError(ErrorCode.CONFLICT, f"MARK_NOT_SENT needs SENT_UNKNOWN, call is {last.state.value}",
                                field="F08")
            return self.calls.next(last, DispatchState.NOT_SENT_CONFIRMED, reservation="RELEASED",
                                   outcome="CANCELLED", resolution="MARK_NOT_SENT")
        if action == "ABANDON":
            if last.state is not DispatchState.SENT_UNKNOWN:
                raise CiraError(ErrorCode.CONFLICT, f"ABANDON needs SENT_UNKNOWN, call is {last.state.value}",
                                field="F08")
            return self.calls.next(last, DispatchState.TERMINAL_ERROR, reservation="CONSUMED", outcome="UNKNOWN",
                                   reason=ErrorCodeC.DISPATCH_UNCERTAIN, resolution="ABANDON")
        if action == "AUTHORIZE_RESEND":
            if any(evs[0].call_key.transport_try > last.call_key.transport_try
                   for evs in self.calls.tries(_corr(last))):
                raise CiraError(ErrorCode.CONFLICT, "a later transport try exists already", field="F08")
            if last.state is DispatchState.SENT_UNKNOWN:
                return self.calls.next(last, DispatchState.TERMINAL_ERROR, reservation="CONSUMED", outcome="UNKNOWN",
                                       reason=ErrorCodeC.DISPATCH_UNCERTAIN, resolution="AUTHORIZE_RESEND")
            if last.state is DispatchState.TERMINAL_ERROR and last.outcome == "UNKNOWN" and last.resolution is None:
                self.store.meta(exp, {"resend_authorized": cid})  # terminal events stay terminal (13.5)
                return last
            raise CiraError(ErrorCode.CONFLICT, f"AUTHORIZE_RESEND needs SENT_UNKNOWN or TERMINAL_ERROR(UNKNOWN), "
                                                f"call is {last.state.value}", field="F08")
        raise CiraError(ErrorCode.SCHEMA_VIOLATION, f"unknown action {action}", field="F08")


def _corr(rec: CallRecord) -> Any:
    from ..contracts.f05_live import CallCorrelation
    k = rec.call_key
    return CallCorrelation(experiment_id=k.experiment_id, cell_id=k.cell_id, direction=k.direction, tick=k.tick,
                           attempt=k.attempt)
