---
name: pb-pipeline
description: Use when orchestrating multi-stage development workflows with approval gates. Not for single-file Class S edits.
metadata: {pack: core, tier: 2, quota_class: M, standards: [ai-boundary, definition-of-done, security-baseline]}
---

# Skill: `/pb-pipeline` — Multi-Stage Governance Pipeline

**Canonical Standards:** [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [security-baseline.md](../../../docs/standards/security-baseline.md)

## Gate
- Mandatory Tier 2 human approval before entering `implement`; Tier 3 hard block on skipping stages, self-certifying reviews, or overriding loop halts.

## Fast Path
1. Call `trellis_pipeline` with `current_stage`, `target_stage`, `tier` (`1`–`3`), `human_approved`, `writer_model`, `reviewer_model`, `cross_model_review`, and recent `history`.
2. Enforce sequential transitions (`discover -> plan -> spec -> implement -> review -> done`)—never skip forward stages.
3. Halt immediately on `PAUSED_FOR_APPROVAL` (Tier 2+ without human approval) or `LOOP_DETECTED` (3 consecutive repeated failure signatures).
4. Require `reviewer_model != writer_model` on Tier 2/3 `review` transitions so the author model never self-approves.

## Deep Path
- For Class L epics spanning multiple PRs, combine with `/pb-spec`, `/pb-handoff`, and `/pb-release-check` to maintain stage traceability across sessions.

## Output Contract
- **Answer:** Permitted next stage or active governance halt (`PAUSED_FOR_APPROVAL` / `LOOP_DETECTED` / `BLOCKED`) (<=5 lines).
- **Evidence:** Cite `trellis_pipeline` verdict, resolved approver identity, stage history, and writer/reviewer model IDs.
- **Limits:** Enforces workflow stage transitions and policy checks; human reviewers remain accountable for architectural quality.
- **Next Step:** Obtain human approval if paused, escalate to `/pb-rca` if looped, or run `/pb-review` before transitioning to `done`.

## Budget & Stop
- Max files read: 5. Max tool calls: 10. Stop immediately on any `PAUSED_FOR_APPROVAL`, `LOOP_DETECTED`, or cross-model violation.

## Verification
- Confirm `trellis_pipeline` returns `ALLOWED`, tests are green, and `trellis_review` passes before marking `done`.
