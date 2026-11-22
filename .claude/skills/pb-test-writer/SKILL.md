---
name: pb-test-writer
description: Use when writing failing REQ-linked tests first and executing test verification. Not for fixing bugs or writing production code.
metadata: {pack: core, tier: 1, quota_class: M, standards: [testing-standard, ai-boundary]}
---

# Skill: `/pb-test-writer` — Requirement-Linked Test Authoring & Verification

**Canonical Standards:** [testing-standard.md](../../../docs/standards/testing-standard.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 1 for authoring tests; Tier 3 hard prohibition against deleting, skipping (`@Disabled`, `.skip`, `unittest.skip`), or weakening existing tests, or using real customer/production data in fixtures.

## Fast Path
1. Identify target test level (`unit`, `integration`, `contract`) and exact `[REQ-NNN-XX]` requirement IDs from the approved spec/plan.
2. Scaffold or author failing `[REQ-NNN-XX]` tests first (optionally via `trellis_test` for Python, TypeScript, Java, or C#) using synthetic data only.
3. Run the targeted test suite to confirm `Red` before production edits, then re-run the full suite after implementation to verify `Green`.
4. Document every AI-authored test in [templates/walkthrough.md](../../../templates/walkthrough.md) for human assertion review.

## Deep Path
- For security controls or database SQLi/migration invariants, pair with `/pb-sec-defense-tests` or `/pb-db-sqli-defense` using benign negative test inputs.

## Output Contract
- **Answer:** New `[REQ-NNN-XX]` test files/cases added and `Red -> Green` verification summary (<=5 lines).
- **Evidence:** Cite test file paths, requirement IDs, exact CLI test runner output, and pass/fail counts.
- **Limits:** Automated assertions verify specified behaviors only; human reviewers must audit test assertions for completeness.
- **Next Step:** Hand off verified `Green` test suite and Walkthrough to `/pb-review` before opening a Pull Request.

## Budget & Stop
- Max files read: 4. Max tool calls: 6. Stop immediately if any existing test fails unexpectedly; diagnose root cause via `/pb-rca` instead of weakening assertions.

## Verification
- Confirm new tests fail before implementation (`Red`), full suite passes after (`Green`), and zero skipped/weakened tests exist in `git diff`.
