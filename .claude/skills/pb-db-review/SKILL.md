---
name: pb-db-review
description: Use when reviewing database execution plans, composite indexes, N+1 ORM queries, and transaction isolation. Not for initial schema modeling.
metadata: {pack: data, tier: 2, quota_class: M, standards: [database-standard, complexity-and-performance, performance-sla]}
---

# Skill: `/pb-db-review` — Query Plan & Index Performance Review

**Canonical Standards:**
- [docs/standards/database-standard.md](../../../docs/standards/database-standard.md)
- [docs/standards/complexity-and-performance.md](../../../docs/standards/complexity-and-performance.md)
- [docs/standards/performance-sla.md](../../../docs/standards/performance-sla.md)

## Gate
- Tier 2 gate. Never run profiling queries with real customer data on production instances.

## Fast Path
1. Inspect query text, ORM association loading (`joinedload` vs. lazy), and isolation levels (`READ COMMITTED`).
2. Analyze `EXPLAIN (ANALYZE, BUFFERS)` output: detect sequential scans, high buffer reads, and slow joins.
3. Apply leftmost prefix rule to design composite indexes; leverage covering indexes (`INCLUDE`).
4. Audit lock contention: check lock ordering across transactions to eliminate deadlock risks.
5. Benchmark execution time before and after index creation under simulated load.

## Deep Path
- For high-write or partitioning scenarios, evaluate BRIN indexes, partial indexes, and table partition pruning.

## Output Contract
- **Answer:** Recommended composite index DDL, ORM query eager-loading fix, and expected latency impact.
- **Evidence:** Cite query execution plan nodes, buffer hit ratios, and table row counts ($n$).
- **Limits:** State write amplification tradeoffs and storage overhead of new indexes.
- **Next Step:** Validate performance SLA with `/pb-perf-test`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Pause for human approval before applying index migrations.

## Verification
- Run `EXPLAIN` query; verify execution plan flips from `Seq Scan` to `Index Scan` or `Index Only Scan`.
