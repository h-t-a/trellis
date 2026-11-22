---
name: pb-security-audit
description: Use when auditing code, hooks, and AI configs against Security Baseline (alias of pb-sec-review). Not for functional or performance testing.
metadata: {pack: core, tier: 2, quota_class: M, standards: [security-baseline, ai-boundary], alias_of: pb-sec-review}
---

# Skill: `/pb-security-audit` — Security & AI Boundary Audit (Alias of `/pb-sec-review`)

**Canonical Alias & Standards:** Delegates to [/pb-sec-review](../../../skills/security/pb-sec-review/SKILL.md) | [security-baseline.md](../../../docs/standards/security-baseline.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 2 security review gate; enforces zero-weaponization guardrails and Tier 3 exclusions (never echo secrets/PANs or craft offensive exploits).

## Fast Path
1. Delegate primary vulnerability review workflow and OWASP Top 10 sink checks to [pb-sec-review](../../../skills/security/pb-sec-review/SKILL.md).
2. Run `trellis_scan` and `trellis_mcp_registry` to verify zero secrets/tokens/Luhn PANs, `.gitignore` hygiene, `DB_READONLY=true`, and intact `.claude/settings.json` hooks.
3. Classify findings into **Critical (Tier 3 / Secret Leak)**, **Human Approval Required (Tier 2)**, and **Passed Baseline Controls**.

## Deep Path
- For architecture-level trust boundary analysis or regulatory audits, follow up with `/pb-sec-threat-model` and `/pb-sec-standards-map`.

## Output Contract
- **Answer:** Audit pass/fail status and prioritized security/AI-boundary findings (<=5 lines).
- **Evidence:** Cite exact file:line locations, `trellis_scan` / `trellis_mcp_registry` outputs, and violated baseline controls.
- **Limits:** Static code/config audit only; dynamic infrastructure pentesting and production firewall checks are out of scope.
- **Next Step:** Record findings in [templates/walkthrough.md](../../../templates/walkthrough.md) and add benign regression tests via `/pb-sec-defense-tests`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop immediately if active production credentials or unredacted customer PANs are exposed.

## Verification
- Confirm `trellis_scan`, `trellis_mcp_registry`, and `/pb-sec-review` defensive checks pass with zero critical findings.
