"""Run approvals (S₁.1 v1.1 08.2, 13.2). F08 records the owner's decision for exactly one plan hash.

F08 never reads the subject's content (F09 → F08 carries no content, 02.2): the composition root resolves the
subject, its plan hash and its bindings with F09's reader and hands them over. The approval binds the credential
version of every binding at decision time; a rotation needs a new approval (13.1). A status change is a new
revision of the same key; EXHAUSTED is derived on read from the call protocol.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable

from ..contracts.common import FieldId
from ..contracts.execution import ExecutionLimits, RunApproval
from ..contracts.registry_s1 import schema_version_of
from ..contracts.s1_common import ContentRef
from ..core.errors import CiraError, ErrorCode
from ..store import ArtifactStore, FieldReader, FieldWriter
from .ai_config import AIConfigService
from .calls import CallProtocol, Usage


class ApprovalService:
    def __init__(self, store: ArtifactStore, ai: AIConfigService, calls: CallProtocol, now: Callable[[], str]) -> None:
        self.store = store
        self.ai = ai
        self.calls = calls
        self.now = now
        self._r = FieldReader(store, FieldId.F08)
        self._w = FieldWriter(store, FieldId.F08, None, "cira.execution.approval", "1.0.0")

    def decide(self, subject: ContentRef, plan_hash: str, bindings: tuple[str, ...], limits: ExecutionLimits,
               customer_data: bool, decision: str, rationale: str) -> RunApproval:
        creds: list[tuple[str, int]] = []
        for bh in sorted(set(bindings)):
            b = self.ai.binding(bh)
            if b.credential is not None:
                act = self.ai.active_version(b.credential)
                if act is None or act.secret_version != b.credential_version:
                    raise CiraError(ErrorCode.CREDENTIAL_INVALID, f"binding {bh} is sealed with credential version "
                                                                  f"{b.credential_version}, which is not active",
                                    field="F08")
                creds.append((b.credential, b.credential_version))
        aid = "runappr:" + uuid.uuid4().hex[:16]
        appr = RunApproval(id=aid, subject=subject, plan_hash=plan_hash, bindings=tuple(sorted(set(bindings))),
                           credential_versions=tuple(sorted(set(creds))), limits=limits, customer_data=customer_data,
                           decision=decision, rationale=rationale, decided_at=self.now(),  # type: ignore[arg-type]
                           status="ACTIVE" if decision == "APPROVED" else "REVOKED")
        with self.store.transaction():
            self._w.put("run_approval", appr, aid, None)
        return appr

    def get(self, aid: str) -> RunApproval:
        e = self.store.config_latest("run_approval", aid)
        if e is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"approval {aid} not found", field="F08", subjects=(aid,))
        a = self._r.get(e["artifact_id"], "run_approval")
        assert isinstance(a, RunApproval)
        return a

    def ref(self, aid: str) -> ContentRef:
        e = self.store.config_latest("run_approval", aid)
        if e is None:
            raise CiraError(ErrorCode.NOT_FOUND, f"approval {aid} not found", field="F08", subjects=(aid,))
        return ContentRef(artifact_type="run_approval", schema_version=schema_version_of("run_approval"),
                          content_hash=e["content_hash"], locator=aid)

    def revoke(self, aid: str) -> RunApproval:
        a = self.get(aid)
        if a.status == "REVOKED":
            return a
        r = a.model_copy(update={"status": "REVOKED"})
        with self.store.transaction():
            self._w.put("run_approval", r, aid, None)
        return r

    def experiments(self, aid: str) -> list[str]:
        return [exp for exp in self.store.experiments()
                if any(m.get("approval") == aid for m in self.store.metas(exp))]

    def usage(self, aid: str) -> Usage:
        return self.calls.usage(aid, self.experiments(aid))

    def effective_status(self, a: RunApproval, u: Usage | None = None) -> str:
        if a.status == "REVOKED" or a.decision != "APPROVED":
            return "REVOKED"
        u = u or self.usage(a.id)
        lim = a.limits
        if u.calls_used + u.calls_reserved >= lim.max_calls or u.out_used + u.out_reserved >= lim.max_output_tokens_total:
            return "EXHAUSTED"
        return "ACTIVE"

    def view(self, aid: str) -> dict[str, object]:
        a = self.get(aid)
        u = self.usage(aid)
        return {"approval": a.model_dump(mode="json"), "effective_status": self.effective_status(a, u),
                "usage": u.as_dict(), "experiments": self.experiments(aid)}

    def listing(self) -> list[dict[str, object]]:
        ids = sorted({e["logical_key"] for e in self.store.config_entries("run_approval")})
        return [self.view(i) for i in ids]
