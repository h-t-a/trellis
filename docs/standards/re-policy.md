# Authorized Reverse Engineering Policy

**Status:** Canonical Trellis Standard v1.0  
**Source:** Canonical Trellis engineering standard (`docs/standards/re-policy.md`)

---

## 1. Mandatory Tier 3 Authorization Gate

Reverse engineering is classified as a **Tier 3 human-authorized activity** per [ai-boundary.md](./ai-boundary.md). **No reverse engineering analysis may begin** until a signed authorization record exists on disk at:

`docs/re/<target>-authorization.md`

Every authorization file MUST contain all four verified sections:
1. **Ownership Basis:** Legal right to analyze the target (own internal software, authorized legacy recovery, lawful interoperability under applicable law, or authorized CTF/lab exercise).
2. **Authorized Scope:** Exact target artifacts, file hashes, permitted methods (static vs. isolated dynamic), and explicit out-of-scope boundaries.
3. **Lab Isolation:** Confirmation of network-isolated, ephemeral VM/container execution with snapshot rollback for any untrusted binary.
4. **Human Approver:** Named human engineer or security lead with sign-off date (resolved via `git config user.name` or explicit sign-off — never AI self-approval).

**Fail-Closed Rule:** If `docs/re/<target>-authorization.md` is missing, malformed, or omits any mandatory field, `/pb-re-understand` MUST halt immediately (`BLOCKED`) and require `/pb-re-authorize`.

---

## 2. Lab Isolation & Static-First Investigation

1. **Isolated Execution Environment:**
   - Never execute unknown, untrusted, or legacy third-party binaries on a developer host, CI runner, or production server.
   - Use offline, snapshot-enabled containers or VMs with zero access to credentials, internal networks, or real customer data.
2. **Static Analysis Before Dynamic Tracing:**
   - Start with non-executing inspection: file headers/magic bytes, SHA-256 hashes, imports/exports, symbol tables, strings, bytecode/AST inspection, and static disassembly/decompilation.
   - Escalate to dynamic tracing (`strace`, `ltrace`, debugger breakpoints, offline packet capture) only after static analysis reaches a concrete, falsifiable hypothesis.

---

## 3. Evidence-First Hypothesis Methodology

Borrowing from evidence-driven reverse engineering discipline (REA):
1. **Maintain a Running Hypothesis Log:** Track every claim with status (`Verified`, `Disproved`, `Open`).
2. **Cite Verifiable Evidence:** Every behavioral claim MUST cite an exact file path, function/symbol name, byte offset, decompiled block, or trace log line. Never guess or fabricate unverified internals.
3. **Explicit Limits & Unknowns:** Clearly separate observed facts from inferred intent, obfuscated/packed regions, or untested code paths.

---

## 4. Clean-Room Documentation & Zero-Weaponization

1. **Clean-Room Specification Standard:**
   - Document findings as original engineering artifacts: Mermaid sequence/component/state diagrams, API function signatures, wire-protocol frame layouts, and behavioral data contracts.
   - **Never copy, paste, or embed copyrighted decompiled source code** into clean-room specifications or production repositories.
2. **Zero-Weaponization Mandate (Hard Stop):**
   - Strictly prohibited: DRM/licensing circumvention, unauthorized third-party software cracking, keygens, malware authoring, vulnerability weaponization, or evasion payloads.
   - Any security vulnerability discovered in authorized own/legacy software must be routed through `/pb-sec-review` and `/pb-sec-defense-tests` for remediation.
