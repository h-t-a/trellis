---
name: pb-plan
description: Use when scoping tasks, estimating cost, and requesting Tier 2 human approval. Not for bug diagnosis or writing production code.
metadata: {pack: core, tier: 2, quota_class: M, standards: [definition-of-done, ai-boundary, quota-efficiency, testing-standard]}
---

# Skill: `/pb-plan` — Implementation Plan & Tier 2 Approval Gate

**Canonical Standards:** [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [quota-efficiency.md](../../../docs/standards/quota-efficiency.md) | [testing-standard.md](../../../docs/standards/testing-standard.md) | [templates/implementation-plan.md](../../../templates/implementation-plan.md)

## Gate
- Mandatory Tier 2 human approval before modifying production code (`PAUSED_FOR_APPROVAL`). Refuse Tier 3 delegation (prod secrets, real PII/PAN, prod deploys, test weakening).

## Fast Path
1. Call `trellis_budget`, `trellis_classify`, and `trellis_route_model` to set AI Boundary Tier (`1`/`2`/`3`), Cost Class (`S`/`M`/`L`), data tier, and compliant model.
2. Query `trellis_search_knowledge` for matching standards or prior RCAs, then read only directly affected `@file`s (read-only; zero edits).
3. Draft [templates/implementation-plan.md](../../../templates/implementation-plan.md) with branch name (`<type>/<slug>`), exact touched files, cross-model reviewer, and failing `[REQ-NNN-XX]` tests first.
4. Resolve human approver via `trellis_pipeline` / `git config user.name` and STOP for approval.

## Deep Path
- For Class L cross-module, schema, security, or SLA changes, author a full 10-section spec via `/pb-spec` and resolve open trade-offs via `/grill-me` before coding.

## Output Contract
- **Answer:** Task tier, cost class, affected file plan, and explicit human approval request (<=5 lines summary if saved as artifact).
- **Evidence:** Cite `trellis_budget`/`trellis_classify` outputs, inspected file paths, and linked `[REQ-NNN-XX]` criteria.
- **Limits:** Plan reflects pre-edit static inspection; unexpected runtime couplings discovered during coding trigger re-planning.
- **Next Step:** Wait for human sign-off, then invoke `/pb-test-writer` to author failing `[REQ-NNN-XX]` tests first.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop immediately after presenting the Implementation Plan; write zero production code before approval.

## Verification
- Confirm plan covers exact files, rollback/risk notes, `[REQ-NNN-XX]` tests, and recorded human approval before any edit.
