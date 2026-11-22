---
name: pb-release-check
description: Use when verifying release readiness, migrations, and rollback plans. Not for individual commit review or bug triaging.
metadata: {pack: core, tier: 2, quota_class: M, standards: [definition-of-done, performance-sla, security-baseline, ai-boundary]}
---

# Skill: `/pb-release-check` — Release-Level Readiness Gate

**Canonical Standards:** [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [performance-sla.md](../../../docs/standards/performance-sla.md) | [security-baseline.md](../../../docs/standards/security-baseline.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 2 release audit; Tier 3 hard exclusion—AI never executes production deployments or signs financial/ledger releases. Named human release owner must sign off.

## Fast Path
1. Confirm regression and smoke test suites are 100% green, `trellis_doctor` is `HEALTHY`, and `trellis_scan` / dependency audits report zero critical findings.
2. Verify sustained-load performance SLA report (`p50`/`p95`/`p99`, error rate, resource telemetry) per [performance-sla.md](../../../docs/standards/performance-sla.md) and [templates/test-plan.md](../../../templates/test-plan.md).
3. Confirm human review of all schema migrations and a documented, tested rollback procedure.
4. Verify monitoring/alerts are active and record named release owner sign-off (never hardcoded; resolved via release lead or `git config user.name`).

## Deep Path
- For public OSS or regulated releases, verify clean-snapshot export hygiene, SHA-256 checksums, detached Ed25519 signatures, and changelog completeness.

## Output Contract
- **Answer:** Release `GO` / `NO-GO` readiness verdict and any blocking release gates (<=5 lines).
- **Evidence:** Cite CI run status, test counts, `trellis_scan` / `trellis_doctor` verdicts, SLA report path, and rollback verification.
- **Limits:** Verifies repository artifacts and attached evidence; live production cluster health and deployment execution remain human-only.
- **Next Step:** Hand off verified release checklist to the human release owner for final sign-off and tag/deploy execution.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop and return `NO-GO` immediately if any test, scan, migration review, or rollback proof is missing.

## Verification
- Confirm every Release-Level DoD gate in [definition-of-done.md](../../../docs/standards/definition-of-done.md) has linked passing evidence.
