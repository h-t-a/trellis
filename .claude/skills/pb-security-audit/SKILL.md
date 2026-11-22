---
name: pb-security-audit
description: Use when auditing code, hooks, and AI configs against Security Baseline (alias of pb-sec-review). Not for functional or performance testing.
metadata: {pack: core, tier: 2, quota_class: M, standards: [security-baseline, ai-boundary], alias_of: pb-sec-review}
---

# Skill: `/pb-security-audit` — Security & AI Boundary Audit (Alias of `/pb-sec-review`)

> **Canonical Alias Notice:** `/pb-security-audit` is maintained for backward compatibility and delegates directly to [/pb-sec-review](../../../skills/security/pb-sec-review/SKILL.md).

**Canonical Standards:**
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Execution Steps

1. **Delegate to `/pb-sec-review`:**
   - Follow all steps, zero-weaponization guardrails, and output contracts in [pb-sec-review](../../../skills/security/pb-sec-review/SKILL.md).
2. **Baseline Quick-Checks (`trellis_scan`, `trellis_mcp_registry`):**
   - Verify zero secrets/tokens/Luhn PANs in code or AI context files, verify `.gitignore` hygiene, confirm `DB_READONLY=true` and intact `.claude/settings.json` hooks, and flag any Tier 2/3 AI boundary risks.
3. **Report Findings:**
   - Summarize results in [templates/walkthrough.md](../../../templates/walkthrough.md) grouped by **Critical (Tier 3 / Secret Leak)**, **Human Approval Required (Tier 2)**, and **Passed Baseline Controls**.
