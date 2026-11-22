---
name: pb-db-migration
description: Use when planning zero-downtime expand/contract schema migrations with rollback DDL and data masking. Not for raw query tuning or ERD design.
metadata: {pack: data, tier: 2, quota_class: M, standards: [database-standard, definition-of-done, ai-boundary]}
---

# Skill: `/pb-db-migration` — Zero-Downtime Database Migration Planner

**Canonical Standards:**
- [docs/standards/database-standard.md](../../../docs/standards/database-standard.md)
- [docs/standards/definition-of-done.md](../../../docs/standards/definition-of-done.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Mandatory Tier 2 human sign-off. AI is excluded from production schema execution (`Tier 3`).

## Fast Path
1. Classify migration type: column addition, rename, type alteration, or constraint enforcement.
2. Structure into 3-phase Expand/Contract rollout:
   - **Phase 1 (Expand):** Add nullable column, defaults, or concurrent indexes (`CREATE INDEX CONCURRENTLY`).
   - **Phase 2 (Dual-Write):** Dual-write in application layer; run batched background backfill for historical rows.
   - **Phase 3 (Contract):** Switch reads to new column; remove deprecated columns and old write paths.
3. Author matched rollback DDL for every forward migration step.
4. Verify non-production synthetic data masking before staging testing.

## Deep Path
- For high-volume tables (>10M rows), specify lock timeouts (`lock_timeout = '2s'`) and chunked backfill scripts.

## Output Contract
- **Answer:** 3-phase rollout plan, forward migration DDL, rollback DDL, and backfill script.
- **Evidence:** Cite table name, affected column, row volume estimate, and expected lock duration.
- **Limits:** List lock severity (e.g. `ACCESS EXCLUSIVE` vs `SHARE UPDATE EXCLUSIVE`) and replication lag risks.
- **Next Step:** Submit migration plan for human sign-off via `/pb-plan`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Hard stop: require human approval on migration DDL before running.

## Verification
- Test forward migration + rollback migration in dry-run mode on local/staging schema; assert schema parity.
