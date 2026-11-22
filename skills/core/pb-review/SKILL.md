---
name: pb-review
description: Use when verifying DoD compliance before opening or approving a Pull Request. Not for initial feature design or drafting plans.
metadata: {pack: core, tier: 2, quota_class: M, standards: [definition-of-done, testing-standard, security-baseline, ai-boundary, git-convention]}
---

# Skill: `/pb-review` — Unified Pre-PR & Code Review Gate

**Canonical Standards:** [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [testing-standard.md](../../../docs/standards/testing-standard.md) | [security-baseline.md](../../../docs/standards/security-baseline.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [git-convention.md](../../../docs/standards/git-convention.md)

## Gate
- Tier 2 review gate; Tier 3 hard block on deleted/skipped/weakened tests (`@Disabled`, `.skip`, `unittest.skip`), leaked secrets/PANs, or self-certified Tier 2/3 reviews (`reviewer_model != writer_model`).

## Fast Path
1. Read `git diff HEAD` (`git status --short`) only—never scan the whole repo—and call `trellis_review` with diff, commit message, and `[REQ-NNN-XX]` IDs.
2. Confirm approved [templates/implementation-plan.md](../../../templates/implementation-plan.md) for Tier 2 changes and verify every new test cites `[REQ-NNN-XX]` with meaningful assertions.
3. Run `trellis_scan` for secrets/PANs and check Conventional Commit formatting (`<=72` chars, lowercase imperative, no trailing `.`).
4. Verify docs, ADRs, and [templates/walkthrough.md](../../../templates/walkthrough.md) disclose changes and AI usage; promote repeated review comments (>2x) into standards per [onboarding.md](../../../docs/onboarding.md).

## Deep Path
- For auth, SQL, crypto, or CI workflow diffs, pair with `/pb-sec-review` and `/pb-db-review` before approving the PR.

## Output Contract
- **Answer:** PR review verdict (`APPROVE` / `CHANGES_REQUESTED`) and prioritized blockers (<=5 lines).
- **Evidence:** Cite exact diff file:line hunks, `trellis_review`/`trellis_scan` verdicts, test results, and `[REQ-NNN-XX]` coverage.
- **Limits:** Reviews staged/branch diffs and automated test signals; human reviewer owns final merge approval and business semantics.
- **Next Step:** Fix any blockers and re-run `/pb-review`, or proceed to PR merge and `/pb-release-check`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Stop and block merge immediately on any Tier 3 test-weakening or secret finding.

## Verification
- Confirm `trellis_review` and `trellis_scan` pass, full test suite is green, and PR checklist ([templates/pull_request_template.md](../../../templates/pull_request_template.md)) is complete.
