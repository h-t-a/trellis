---
name: pb-net-design
description: Use when designing network zones, CIDR subnets, keep-alive pools, retry jitter, and circuit breakers. Not for incident triage or firewall audits.
metadata: {pack: network, tier: 2, quota_class: M, standards: [network-standard, performance-sla, documentation-standard]}
---

# Skill: `/pb-net-design` — Network Architecture & Resilience Design

**Canonical Standards:**
- [docs/standards/network-standard.md](../../../docs/standards/network-standard.md)
- [docs/standards/performance-sla.md](../../../docs/standards/performance-sla.md)
- [docs/standards/documentation-standard.md](../../../docs/standards/documentation-standard.md)

## Gate
- Tier 2 architecture approval required. Use RFC 1918 / RFC 5737 example ranges in shared docs; never commit real internal IPs.

## Fast Path
1. Define network zones (Public Edge/DMZ, Private App Subnets, Isolated Data Subnets) in a Mermaid topology diagram.
2. Allocate non-overlapping CIDR blocks with multi-AZ redundancy and horizontal scaling headroom.
3. Specify HTTP keep-alive and bounded connection pool limits (client idle timeout < upstream LB idle timeout).
4. Define retry policy for idempotent calls: capped exponential backoff with full jitter and explicit retry budgets.
5. Set circuit-breaker thresholds (error-rate trigger, open duration, half-open probe count) aligned to SLA budgets.

## Deep Path
- For multi-region or banking workloads, specify mTLS service mesh boundaries, egress gateways, and failover DNS TTLs.

## Output Contract
- **Answer:** Mermaid network topology diagram, CIDR allocation table, and resilience parameter table.
- **Evidence:** Cite target TPS/SLA requirements, downstream timeout budgets, and `network-standard.md` clauses.
- **Limits:** Logical architecture spec only; physical switch/BGP routing and cloud quotas require infra validation.
- **Next Step:** Audit resulting IaC/proxy configs with `/pb-net-review` and stress-test via `/pb-perf-test`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Pause for human architect sign-off before provisioning infrastructure.

## Verification
- Confirm zero overlapping CIDRs, explicit timeout cascade (`client > upstream > DB`), and documented fallback behavior.
