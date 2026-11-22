---
name: pb-perf-test
description: Use when designing load tests and verifying Little's Law throughput and latency SLAs. Not for functional unit test authoring.
metadata: {pack: core, tier: 2, quota_class: M, standards: [performance-sla, complexity-and-performance]}
---

# Skill: `/pb-perf-test` — Performance Test & SLA Design

**Canonical Standards:** [performance-sla.md](../../../docs/standards/performance-sla.md) | [complexity-and-performance.md](../../../docs/standards/complexity-and-performance.md) | [templates/test-plan.md](../../../templates/test-plan.md)

## Gate
- Tier 2 human approval required before running load generators; Tier 3 prohibition against running unapproved stress traffic against production or assuming unconfirmed SLA targets.

## Fast Path
1. Confirm exact workload definitions (TPS vs QPS vs RPS/HPS) and never treat placeholder volume figures as approved SLAs without owner confirmation.
2. Call `trellis_enhance` to size Virtual Users via Little's Law ($\text{VUs} \approx \text{TPS} \times (\text{Response Time} + \text{Think Time})$).
3. Design a sustained acceptance hold test (steady load for defined duration, not ramp-up only) plus stress step to identify the breaking point.
4. Require `p50`/`p95`/`p99` latency percentiles, error rate, and infrastructure telemetry (CPU, memory, DB IOPS, connection pools, GC) in [templates/test-plan.md](../../../templates/test-plan.md).

## Deep Path
- For long-horizon soak tests or financial peak traffic, include production-like data volume, realistic multi-step user journeys, bottleneck re-test loops, and named owner sign-off.

## Output Contract
- **Answer:** Little's Law VU sizing, sustained load profile, and concrete SLA pass/fail thresholds (<=5 lines).
- **Evidence:** Cite workload parameters, formula calculations, target percentiles (`p50`/`p95`/`p99`), and telemetry metrics.
- **Limits:** Staging results diverge from production unless hardware parity, dataset cardinality, and downstream latency are matched.
- **Next Step:** Obtain human approval on the test plan, execute in staging, or optimize bottlenecks via `/pb-enhance`.

## Budget & Stop
- Max files read: 4. Max tool calls: 8. Stop if target TPS/concurrency figures are ambiguous or environment isolation is unverified.

## Verification
- Confirm all 7 mandatory checklist items in [templates/test-plan.md](../../../templates/test-plan.md) are populated and sustained hold meets SLA.
