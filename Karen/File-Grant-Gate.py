from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TrustShellFileGrant:
    grant_id: str
    client_id: str
    allowed_roots: tuple[str, ...]
    permissions: tuple[str, ...]   # e.g. ("read", "list", "write_receipt")
    issued_at: int
    expires_at: int
    signature_hex: str

    def is_valid(self, signing_key: bytes, now_ts: int | None = None) -> tuple[bool, str]:
        now = int(time.time()) if now_ts is None else now_ts
        if now >= self.expires_at:
            return False, "grant_expired"

        unsigned = {
            "grant_id": self.grant_id,
            "client_id": self.client_id,
            "allowed_roots": list(self.allowed_roots),
            "permissions": list(self.permissions),
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }
        canonical = json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8")
        expected = hmac.new(signing_key, canonical, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, self.signature_hex):
            return False, "invalid_signature"
        return True, "valid"


class ClientWorkspaceAccessor:
    """Enforces Trust-Shell directory grants before Karen touches local client files."""

    def __init__(self, grant: TrustShellFileGrant, signing_key: bytes) -> None:
        ok, reason = grant.is_valid(signing_key)
        if not ok:
            raise PermissionError(f"Trust-Shell file grant rejected: {reason}")
        self.grant = grant
        self.signing_key = signing_key
        self._roots = tuple(Path(p).resolve() for p in grant.allowed_roots)

    def _check_access(self, target: Path, action: str) -> Path:
        ok, reason = self.grant.is_valid(self.signing_key)
        if not ok:
            raise PermissionError(f"Trust-Shell grant revoked/expired: {reason}")
        if action not in self.grant.permissions:
            raise PermissionError(f"Action '{action}' not granted by Trust-Shell")

        resolved = target.resolve()
        if not any(resolved == root or root in resolved.parents for root in self._roots):
            raise PermissionError(f"Path outside Trust-Shell grant boundary: {resolved}")
        return resolved

    def list_files(self, folder: Path) -> list[Path]:
        root = self._check_access(folder, "list")
        return sorted(p for p in root.rglob("*") if p.is_file() and not p.is_symlink())

    def read_text(self, file_path: Path) -> str:
        safe_path = self._check_access(file_path, "read")
        return safe_path.read_text(encoding="utf-8", errors="replace")

    def write_receipt(self, file_path: Path, payload: dict) -> Path:
        safe_path = self._check_access(file_path, "write_receipt")
        safe_path.parent.mkdir(parents=True, exist_ok=True)
        safe_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return safe_path
