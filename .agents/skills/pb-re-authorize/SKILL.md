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
2. Define exact **Authorized Scope**: target slug, SHA-256 artifact hashes, allowed static/dynamic methods, and non-goals.
3. Verify **Lab Isolation**: confirm offline, snapshot-enabled VM/container with zero credential or internal network access.
4. Resolve named **Human Approver** (`git config user.name` or security lead) and record explicit sign-off date.
5. Write `docs/re/<target>-authorization.md` with all four sections before permitting `/pb-re-understand`.

## Deep Path
- For regulated or third-party interoperability scopes, attach legal/compliance ticket IDs and retention expiry dates.

## Output Contract
- **Answer:** Signed authorization record path (`docs/re/<target>-authorization.md`) and gate verdict (`AUTHORIZED` / `BLOCKED`).
- **Evidence:** Cite SHA-256 artifact digest, isolation environment ID, and named human approver.
- **Limits:** Scoped strictly to listed target hashes and expiry window; does not authorize external network testing.
- **Next Step:** Once signed off by human approver, begin static inspection via `/pb-re-understand`.

## Budget & Stop
- Max files read: 2. Max tool calls: 4. Stop immediately if ownership basis or lab isolation cannot be verified.

## Verification
- Confirm `check_re_authorization("<target>")` returns `AUTHORIZED` and `trellis_scan` confirms zero secrets in the record.
