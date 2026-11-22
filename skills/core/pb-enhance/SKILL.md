---
name: pb-enhance
description: Use when profiling workloads, I/O round-trips, and Big-O complexity. Not for basic bug fixing or documentation changes.
metadata: {pack: core, tier: 2, quota_class: M, standards: [complexity-and-performance, performance-sla, testing-standard]}
---

# Skill: `/pb-enhance` — Complexity-Aware Enhancement & Analysis

**Canonical Standards:** [complexity-and-performance.md](../../../docs/standards/complexity-and-performance.md) | [performance-sla.md](../../../docs/standards/performance-sla.md) | [testing-standard.md](../../../docs/standards/testing-standard.md)

## Gate
- Tier 2 human approval required before implementing optimizations (`implement` mode); `analyze` mode is read-only. Inspect only named hot files—never scan the whole repo.

## Fast Path
1. Select mode (`analyze` | `implement`) and invoke `trellis_enhance` with workload size ($n$), 12-month growth, TPS/QPS, `p95`/`p99` SLA, and Little's Law concurrency ($\text{VUs} = \text{TPS} \times (R + Z)$).
2. Profile named hot functions for **I/O & lock complexity** ($O(\text{queries})$, $O(\text{RPCs})$, lock hold duration, `EXPLAIN`) and **algorithmic Big-O** (CPU time, heap space).
3. Compare 2–3 options across I/O round-trips, Big-O, code simplicity, and migration risk; recommend the direct approach meeting SLA with a revisit threshold.
4. In `analyze` mode, stop here; in `implement` mode, wait for approval, write failing functional + benchmark tests first, then apply minimal change.

## Deep Path
- For database contention or multi-service bottlenecks, pair with `/pb-db-review` (`EXPLAIN ANALYZE`, composite indexing) and `/pb-perf-test` (sustained soak validation).

## Output Contract
- **Answer:** Bottleneck root cause, Little's Law sizing, and recommended option with revisit threshold (<=5 lines).
- **Evidence:** Cite hot file:line symbols, query/RPC counts, Big-O derivation, and measured before/after benchmark numbers.
- **Limits:** Static complexity inspection cannot replace production-like load profiles or live query planner statistics.
- **Next Step:** Wait for human approval on the chosen option, or validate SLA under load via `/pb-perf-test`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop after analysis in `analyze` mode or before editing hot-path code without human approval.

## Verification
- Run functional regression tests plus before/after micro-benchmarks and record metrics in [templates/walkthrough.md](../../../templates/walkthrough.md).
