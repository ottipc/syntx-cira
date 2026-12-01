"""Credential vault (S₁.1 v1.1 06.4, 04.4). AES-256-GCM, one file per credential version, key from a secret mount.

States per version: PENDING (written before the store transaction) → COMMITTED (after it) → REVOKED (ciphertext
wiped). PENDING versions left by a crash are removed on start. Secrets never leave this module except through
`get()` for the moment of a send or probe.
"""

from __future__ import annotations

import base64
import json
import os
import threading
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class VaultUnavailable(RuntimeError):
    """No key: credentials can be neither stored nor read (R2 = UNKNOWN)."""


class Vault:
    def __init__(self, directory: Path, key_file: Path) -> None:
        self.dir = Path(directory)
        self.key_file = Path(key_file)
        self._lock = threading.Lock()

    # ---- key ----------------------------------------------------------------------------------------
    def _key(self) -> bytes:
        try:
            raw = self.key_file.read_bytes().strip()
        except OSError as e:
            raise VaultUnavailable("vault key not available") from e
        key = raw if len(raw) == 32 else base64.b64decode(raw, validate=True) if raw else b""
        if len(key) != 32:
            raise VaultUnavailable("vault key must be 32 bytes (raw or base64)")
        return key

    def available(self) -> bool:
        try:
            self._key()
            return True
        except (VaultUnavailable, ValueError):
            return False

    @staticmethod
    def new_key_b64() -> str:
        return base64.b64encode(AESGCM.generate_key(bit_length=256)).decode("ascii")

    # ---- files --------------------------------------------------------------------------------------
    def _path(self, credential_id: str, version: int) -> Path:
        d = self.dir / "credentials" / credential_id.replace(":", "_").replace("/", "_")
        return d / f"v{version}.json"

    def _write(self, p: Path, data: dict[str, object]) -> None:
        p.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(p.parent, 0o700)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data), encoding="utf-8")
        os.chmod(tmp, 0o600)
        tmp.replace(p)

    def versions(self, credential_id: str) -> list[int]:
        d = self._path(credential_id, 1).parent
        return sorted(int(p.stem[1:]) for p in d.glob("v*.json")) if d.exists() else []

    def state(self, credential_id: str, version: int) -> str | None:
        p = self._path(credential_id, version)
        return str(json.loads(p.read_text(encoding="utf-8"))["state"]) if p.exists() else None

    # ---- lifecycle ----------------------------------------------------------------------------------
    def put_pending(self, credential_id: str, secret: str) -> int:
        if not secret:
            raise ValueError("empty secret")
        key = self._key()
        with self._lock:
            version = (max(self.versions(credential_id)) + 1) if self.versions(credential_id) else 1
            nonce = os.urandom(12)
            aad = f"{credential_id}|v{version}".encode("utf-8")
            ct = AESGCM(key).encrypt(nonce, secret.encode("utf-8"), aad)
            self._write(self._path(credential_id, version), {
                "state": "PENDING", "nonce": base64.b64encode(nonce).decode(), "ct": base64.b64encode(ct).decode()})
            return version

    def commit(self, credential_id: str, version: int) -> None:
        p = self._path(credential_id, version)
        data = json.loads(p.read_text(encoding="utf-8"))
        if data["state"] != "PENDING":
            raise ValueError(f"{credential_id} v{version} is {data['state']}, not PENDING")
        data["state"] = "COMMITTED"
        self._write(p, data)

    def discard_pending(self, credential_id: str, version: int) -> None:
        p = self._path(credential_id, version)
        if p.exists() and json.loads(p.read_text(encoding="utf-8"))["state"] == "PENDING":
            p.unlink()

    def get(self, credential_id: str, version: int) -> str:
        p = self._path(credential_id, version)
        if not p.exists():
            raise KeyError(f"{credential_id} v{version} not in vault")
        data = json.loads(p.read_text(encoding="utf-8"))
        if data["state"] != "COMMITTED":
            raise KeyError(f"{credential_id} v{version} is {data['state']}")
        aad = f"{credential_id}|v{version}".encode("utf-8")
        return AESGCM(self._key()).decrypt(base64.b64decode(data["nonce"]), base64.b64decode(data["ct"]), aad) \
            .decode("utf-8")

    def revoke(self, credential_id: str, version: int | None = None) -> None:
        """Wipe the ciphertext of one or all versions; the state file stays as evidence."""
        for v in ([version] if version is not None else self.versions(credential_id)):
            p = self._path(credential_id, v)
            if p.exists():
                self._write(p, {"state": "REVOKED"})

    def cleanup_pending(self) -> list[str]:
        """Remove PENDING versions left by a crash between vault write and store commit."""
        out = []
        root = self.dir / "credentials"
        for p in sorted(root.glob("*/v*.json")) if root.exists() else []:
            if json.loads(p.read_text(encoding="utf-8")).get("state") == "PENDING":
                p.unlink()
                out.append(str(p.relative_to(self.dir)))
        return out

    # ---- encrypted append-only records (pseudonym tables, v1.1 04.4) --------------------------------------
    def append_record(self, name: str, text: str) -> None:
        key = self._key()
        p = self.dir / "records" / f"{name}.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(p.parent, 0o700)
        nonce = os.urandom(12)
        ct = AESGCM(key).encrypt(nonce, text.encode("utf-8"), name.encode("utf-8"))
        with self._lock, p.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"nonce": base64.b64encode(nonce).decode(), "ct": base64.b64encode(ct).decode()}) + "\n")
        os.chmod(p, 0o600)

    def records(self, name: str) -> list[str]:
        p = self.dir / "records" / f"{name}.jsonl"
        if not p.exists():
            return []
        key = self._key()
        out = []
        for line in p.read_text(encoding="utf-8").splitlines():
            if line:
                d = json.loads(line)
                out.append(AESGCM(key).decrypt(base64.b64decode(d["nonce"]), base64.b64decode(d["ct"]),
                                               name.encode("utf-8")).decode("utf-8"))
        return out
