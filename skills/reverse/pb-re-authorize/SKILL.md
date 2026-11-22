---
name: pb-re-authorize
description: Use when verifying legal ownership, scope, lab isolation, and human sign-off before reverse engineering. Not for binary disassembly or code docs.
metadata: {pack: reverse, tier: 3, quota_class: S, standards: [re-policy, ai-boundary, security-baseline]}
---

# Skill: `/pb-re-authorize` — Tier 3 Reverse Engineering Authorization Gate

**Canonical Standards:**
- [docs/standards/re-policy.md](../../../docs/standards/re-policy.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)

## Gate
- Mandatory **Tier 3** gate. Hard stop: refuse DRM bypass, license cracking, or unauthorized third-party targets.

## Fast Path
1. Confirm lawful **Ownership Basis** (own software, authorized legacy recovery, lawful interoperability, or authorized lab/CTF).
2. Define exact **Authorized Scope**: target slug, target artifact path (hashed via SHA-256), allowed methods, and non-goals.
3. Verify **Lab Isolation**: confirm offline, snapshot-enabled VM/container with zero credential or internal network access.
4. STOP and ask the named **Human Approver** to sign out-of-band via `trellis-mcp --re-approve` using a key outside the workspace.
5. Never author or self-sign `docs/re/<target>-authorization.md` as an AI agent; verify `.sig` against `docs/re/allowed_signers`.

## Deep Path
- Enforce expiry <= 30 days and attach compliance ticket IDs for regulated or third-party interoperability scopes.

## Output Contract
- **Answer:** Signed authorization record (`docs/re/<target>-authorization.md` + `.sig`) and gate verdict (`AUTHORIZED` / `BLOCKED`).
- **Evidence:** Cite Ed25519 signer principal, live SHA-256 artifact digest, isolation environment, and UTC expiry.
- **Limits:** Scoped strictly to verified SHA-256 hash and <= 30-day expiry window; never authorizes external network testing.
- **Next Step:** Once `check_re_authorization` returns `AUTHORIZED`, begin static inspection via `/pb-re-understand`.

## Budget & Stop
- Max files read: 2. Max tool calls: 4. Stop immediately if `docs/re/allowed_signers` or human Ed25519 signature is absent.

## Verification
- Confirm `check_re_authorization("<target>", artifact_path=...)` returns `AUTHORIZED` and logs to the audit trail.
