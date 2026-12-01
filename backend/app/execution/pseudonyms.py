"""Pseudonymizer for the mapping transform `pseudonymize` (S₁.1 v1.1 09.3, 04.4). Stable per namespace:
HMAC-SHA256 with a namespace key held in the vault; the reverse table is kept encrypted in the vault."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import threading

from .vault import Vault


class Pseudonymizer:
    def __init__(self, vault: Vault) -> None:
        self.vault = vault
        self._lock = threading.Lock()
        self._known: dict[str, set[str]] = {}

    def _key(self, namespace: str) -> bytes:
        cid = f"pseud:{namespace}"
        with self._lock:
            if not any(self.vault.state(cid, v) == "COMMITTED" for v in self.vault.versions(cid)):
                v = self.vault.put_pending(cid, base64.b64encode(os.urandom(32)).decode("ascii"))
                self.vault.commit(cid, v)
            v = max(v for v in self.vault.versions(cid) if self.vault.state(cid, v) == "COMMITTED")
            return base64.b64decode(self.vault.get(cid, v))

    def __call__(self, namespace: str, value: str) -> str:
        p = "p" + hmac.new(self._key(namespace), value.encode("utf-8"), hashlib.sha256).hexdigest()[:20]
        name = f"pseudonyms_{namespace}"
        with self._lock:
            known = self._known.setdefault(name, {json.loads(r)["p"] for r in self.vault.records(name)})
            if p not in known:
                self.vault.append_record(name, json.dumps({"p": p, "v": value}, ensure_ascii=False))
                known.add(p)
        return p

    def reverse(self, namespace: str) -> dict[str, str]:
        """Owner-only lookup (not exposed by the API in S₁.1)."""
        return {d["p"]: d["v"] for d in (json.loads(r) for r in self.vault.records(f"pseudonyms_{namespace}"))}
