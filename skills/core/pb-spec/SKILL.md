---
name: pb-spec
description: Use when authoring Micro-Specs or traceable functional specifications. Not for bug fixing or task planning.
metadata: {pack: core, tier: 2, quota_class: M, standards: [definition-of-done, documentation-standard, quota-efficiency, ai-boundary]}
---

# Skill: `/pb-spec` — Spec-Driven Development Workflow

**Canonical Standards:** [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [documentation-standard.md](../../../docs/standards/documentation-standard.md) | [quota-efficiency.md](../../../docs/standards/quota-efficiency.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [templates/spec-template.md](../../../templates/spec-template.md)

## Gate
- Mandatory Tier 2 human approval before writing production code. Run `trellis_classify` and `trellis_scan` so zero Confidential/Restricted data enters specs.

## Fast Path
1. Call `trellis_budget` and `trellis_search_knowledge` to size the task (`Class M`: Part A 4-section Micro-Spec inline; `Class L`: Part A + Part B 10-section Full Spec in `docs/specs/NNN-<name>.md`).
2. Call `trellis_spec` to assign sequential `[REQ-NNN-XX]` IDs with testable `Given / When / Then` acceptance criteria and target test files/levels.
3. Ask at most 3 blocking clarifying questions; present the completed spec and STOP for explicit human sign-off.

## Deep Path
- For high-risk Class L specs touching auth, schemas, or SLAs, run `/pb-sec-threat-model` and cross-check multi-model feedback via `/pb-synthesize`.

## Output Contract
- **Answer:** Spec ID, cost class (`M`/`L`), `[REQ-NNN-XX]` requirement count, and approval gate status (<=5 lines summary if saved).
- **Evidence:** Cite spec file path, `trellis_budget` classification, and `Given / When / Then` traceability table.
- **Limits:** Specifications freeze requirements at approval time; scope changes require spec revision and re-approval.
- **Next Step:** After human approval, run `/pb-plan` (if needed) and `/pb-test-writer` to write failing `[REQ-NNN-XX]` tests first.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop after authoring the spec; do not begin implementation without human sign-off.

## Verification
- Confirm every requirement has a unique `[REQ-NNN-XX]` ID, testable acceptance criteria, mapped test file, and zero `[DRAFT]`/`TODO` placeholders before approval.
