---
name: pb-re-understand
description: Use when analyzing authorized legacy binaries or protocols via static-first evidence and hypothesis logs. Not for unauthorized targets or exploits.
metadata: {pack: reverse, tier: 3, quota_class: L, standards: [re-policy, ai-boundary, rca-playbook]}
---

# Skill: `/pb-re-understand` — Evidence-First Legacy & Binary Analysis

**Canonical Standards:**
- [docs/standards/re-policy.md](../../../docs/standards/re-policy.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)
- [docs/standards/rca-playbook.md](../../../docs/standards/rca-playbook.md)

## Gate
- **Hard Stop (Tier 3):** Refuse immediately if `docs/re/<target>-authorization.md` is missing or incomplete; require `/pb-re-authorize` first. Zero weaponization.

## Fast Path
1. Verify `docs/re/<target>-authorization.md` exists and target SHA-256 matches the authorized scope.
2. Perform **static analysis first**: headers/magic bytes, imports/exports, symbol tables, strings, AST/bytecode, and disassembly.
3. Maintain a running **hypothesis log** (`Verified | Disproved | Open`) citing exact byte offsets, symbols, or decompiled blocks.
4. Escalate to isolated dynamic tracing (`strace`, debugger breakpoints, offline capture) only to resolve open hypotheses.
5. Separate verified observations from inferred intent and list opaque/obfuscated regions.

## Deep Path
- For complex state machines or binary protocols, map cross-references (xrefs), struct offsets, and control-flow graphs incrementally.

## Output Contract
- **Answer:** Concise behavioral summary of the analyzed component (<= 5 lines) and hypothesis log table.
- **Evidence:** Cite exact byte offsets, function/symbol names, file lines, decompiled block IDs, or isolated trace excerpts.
- **Limits:** List unexecuted branches, packed/obfuscated regions, and environmental assumptions.
- **Next Step:** Produce clean-room architecture specs via `/pb-re-document` (or security fixes via `/pb-sec-review`).

## Budget & Stop
- Max files read: 6. Max tool calls: 10. Halt after 3 disproved hypotheses and request human domain guidance.

## Verification
- Confirm every `Verified` claim links to a reproducible static offset or isolated trace artifact without guessing.
