---
name: pb-rca
description: Use when diagnosing exceptions, failing tests, or latency regressions. Not for new feature specifications or architecture design.
metadata: {pack: core, tier: 2, quota_class: M, standards: [rca-playbook, testing-standard, ai-boundary]}
---

# Skill: `/pb-rca` — Fast Root-Cause Analysis & Minimal Fix

**Canonical Standards:** [rca-playbook.md](../../../docs/standards/rca-playbook.md) | [testing-standard.md](../../../docs/standards/testing-standard.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 3 redaction gate (`[REQ-RCA-01]`): run `trellis_rca` or verify logs contain zero unredacted customer PII, PANs, or credentials before analysis. Never guess a fix before proving root cause.

## Fast Path
1. Restate the symptom in one line (expected vs actual, where, since when, frequency) and reproduce cleanly.
2. Collect cheap evidence first: stack trace, failing test, sanitized logs, and `git diff` / `git log -n 5` on at most 3 suspect files (no repo-wide scan).
3. Form at most 3 ranked hypotheses (checking concurrency, lock ordering, idempotency, and SQL `EXPLAIN`) with the single cheapest falsification probe each; run the cheapest probe first.
4. Pause for human confirmation once root cause is proven; then write a failing `[REQ-NNN-XX]` regression test (`Red`), apply minimal fix (`Green`), and run the test suite.

## Deep Path
- For multi-service outages, network timeouts, or database deadlocks, pair with `/pb-net-diagnose` or `/pb-db-review`; re-plan via `/grill-me` after 3 failed attempts.

## Output Contract
- **Answer:** Proven root cause (file:line) and minimal remediation diff summary (<=5 lines).
- **Evidence:** Cite reproduction command, falsification probe output, failing-then-passing regression test, and sanitized log excerpts.
- **Limits:** Scope capped to the 3-hop call chain and reproduced environment; unobserved prod states require operator telemetry.
- **Next Step:** Record fix and AI disclosure in [templates/walkthrough.md](../../../templates/walkthrough.md) and run `/pb-review`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop after proving root cause to confirm fix scope, or halt and escalate after 3 failed hypotheses.

## Verification
- Confirm the new regression test fails before the fix (`Red`) and passes alongside the full suite after (`Green`) with zero weakened assertions.
