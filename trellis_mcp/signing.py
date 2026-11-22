"""Asymmetric Ed25519 signing and verification via native OpenSSH (`ssh-keygen -Y`) ([REQ-TRL-46]).

Zero third-party Python dependencies: delegates Ed25519 cryptographic signing and verification
to the host OS `ssh-keygen` binary (OpenSSH >= 8.0) using explicit namespaces (`trellis-re-auth`,
`trellis-bundle`, `trellis-deploy`) and an OpenSSH `allowed_signers` trust file.
Fails closed if `ssh-keygen` is unavailable or any signature/trust file is missing or invalid.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

DEFAULT_RE_AUTH_NAMESPACE = "trellis-re-auth"
DEFAULT_BUNDLE_NAMESPACE = "trellis-bundle"
DEFAULT_DEPLOY_NAMESPACE = "trellis-deploy"


def find_ssh_keygen() -> str | None:
    """Locate the host `ssh-keygen` executable or return None."""
    found = shutil.which("ssh-keygen")
    if found:
        return found
    if os.name == "nt":
        win_default = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "OpenSSH" / "ssh-keygen.exe"
        if win_default.is_file():
            return str(win_default)
    return None


def compute_file_sha256(path: Path) -> str:
    """Return lowercase hex SHA-256 digest of a file on disk."""
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def parse_allowed_signers(allowed_signers_path: Path) -> list[str]:
    """Extract ordered unique principals from an OpenSSH `allowed_signers` file."""
    if not allowed_signers_path.is_file():
        return []
    principals: list[str] = []
    seen: set[str] = set()
    try:
        lines = allowed_signers_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        raw_principals = parts[0].strip('"').strip("'")
        for item in raw_principals.split(","):
            principal = item.strip()
            if principal and principal not in seen:
                seen.add(principal)
                principals.append(principal)
    return principals


def sign_file_ed25519(
    file_path: Path,
    private_key_path: Path,
    *,
    namespace: str = DEFAULT_RE_AUTH_NAMESPACE,
) -> Path:
    """Create a detached OpenSSH Ed25519 signature `<file>.sig` via `ssh-keygen -Y sign`."""
    ssh_keygen = find_ssh_keygen()
    if not ssh_keygen:
        raise RuntimeError("`ssh-keygen` executable not found on PATH; cannot sign with Ed25519.")
    target = Path(file_path).resolve()
    key = Path(private_key_path).resolve()
    if not target.is_file():
        raise FileNotFoundError(f"File to sign does not exist: {target}")
    if not key.is_file():
        raise FileNotFoundError(f"Signing private key does not exist: {key}")

    sig_path = target.with_name(target.name + ".sig")
    if sig_path.exists():
        sig_path.unlink()

    proc = subprocess.run(
        [ssh_keygen, "-Y", "sign", "-n", namespace, "-f", str(key), str(target)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0 or not sig_path.is_file():
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"Ed25519 signing failed via ssh-keygen (exit {proc.returncode}): {detail}")
    return sig_path


def verify_file_ed25519(
    file_path: Path,
    sig_path: Path,
    allowed_signers_path: Path,
    *,
    namespace: str = DEFAULT_RE_AUTH_NAMESPACE,
    principal: str | None = None,
) -> tuple[bool, str]:
    """Verify a detached OpenSSH Ed25519 signature against `allowed_signers` (fail-closed)."""
    ssh_keygen = find_ssh_keygen()
    if not ssh_keygen:
        return False, "`ssh-keygen` is not available on this host (fail-closed)"
    target = Path(file_path)
    sig = Path(sig_path)
    signers = Path(allowed_signers_path)
    if not target.is_file():
        return False, f"Signed file missing: {target.name}"
    if not sig.is_file():
        return False, f"Detached Ed25519 signature missing: {sig.name}"
    if not signers.is_file():
        return False, f"Allowed signers trust file missing: {signers.name}"

    principals = [principal.strip()] if principal and principal.strip() else parse_allowed_signers(signers)
    if not principals:
        return False, "No valid signer principals found in allowed_signers"

    try:
        payload = target.read_bytes()
    except OSError as exc:
        return False, f"Unable to read signed file: {exc}"

    last_err = "Ed25519 signature did not match any trusted principal"
    for cand in principals:
        proc = subprocess.run(
            [
                ssh_keygen,
                "-Y",
                "verify",
                "-f",
                str(signers),
                "-I",
                cand,
                "-n",
                namespace,
                "-s",
                str(sig),
            ],
            input=payload,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            return True, cand
        err_text = (proc.stderr or proc.stdout or b"").decode("utf-8", errors="replace").strip()
        if err_text:
            last_err = err_text
    return False, last_err


def sign_bytes_ed25519(
    payload: bytes,
    private_key_path: Path,
    *,
    namespace: str = DEFAULT_BUNDLE_NAMESPACE,
) -> str:
    """Sign raw bytes with an Ed25519 key and return the ASCII-armored SSHSIG text."""
    with tempfile.TemporaryDirectory() as tmp:
        payload_file = Path(tmp) / "payload.bin"
        payload_file.write_bytes(payload)
        sig_path = sign_file_ed25519(payload_file, private_key_path, namespace=namespace)
        return sig_path.read_text(encoding="utf-8")


def verify_bytes_ed25519(
    payload: bytes,
    signature_text: str,
    allowed_signers_path: Path,
    *,
    namespace: str = DEFAULT_BUNDLE_NAMESPACE,
    principal: str | None = None,
) -> tuple[bool, str]:
    """Verify raw bytes against an ASCII-armored SSHSIG string and `allowed_signers`."""
    if not signature_text or not signature_text.strip():
        return False, "Empty Ed25519 signature"
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        payload_file = tmp_dir / "payload.bin"
        sig_file = tmp_dir / "payload.bin.sig"
        payload_file.write_bytes(payload)
        sig_file.write_bytes(signature_text.replace("\r\n", "\n").encode("utf-8"))
        return verify_file_ed25519(
            payload_file,
            sig_file,
            allowed_signers_path,
            namespace=namespace,
            principal=principal,
        )


def sign_re_authorization_file(record_path: Path, private_key_path: Path) -> Path:
    """Sign a Tier 3 RE authorization markdown file with the `trellis-re-auth` namespace."""
    return sign_file_ed25519(record_path, private_key_path, namespace=DEFAULT_RE_AUTH_NAMESPACE)
