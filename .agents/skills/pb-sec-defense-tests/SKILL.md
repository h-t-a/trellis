---
name: pb-sec-defense-tests
description: Use when authoring benign negative security tests proving controls block malformed or unauthorized inputs. Not for offensive exploit code.
metadata: {pack: security, tier: 2, quota_class: M, standards: [threat-modeling-guide, testing-standard, security-baseline]}
---

# Skill: `/pb-sec-defense-tests` — Benign Security Defense Test Authoring

**Canonical Standards:**
- [docs/standards/threat-modeling-guide.md](../../../docs/standards/threat-modeling-guide.md)
- [docs/standards/testing-standard.md](../../../docs/standards/testing-standard.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)

## Gate
- Mandatory Tier 2 human review. Hard stop: zero-weaponization — never author weaponized exploit payloads or attack tools.

## Fast Path
1. Identify the defensive control under test (authZ/BOLA, CSRF, SSRF allowlist, path containment, input validation, rate limit).
2. Design synthetic, benign negative fixtures (e.g., mismatched user ID, non-routable test host, malformed token, `../` escape).
3. Write failing `[REQ-SEC-XX]` tests first (`Red`) asserting fail-closed status codes, safe errors, and zero secret leaks.
4. Implement or verify the control fix (`Green`) without weakening or skipping any existing tests.
5. Run the full test suite and highlight assertions for human security review.

## Deep Path
- For complex state machines or auth flows, add boundary-value, replay, and privilege-downgrade regression suites.

## Output Contract
- **Answer:** Requirement-linked benign negative test cases and observed pass/fail evidence.
- **Evidence:** Cite test file path, `[REQ-SEC-XX]` ID, target control file, and test runner output.
- **Limits:** Automated unit/integration tests verify logic only; penetration testing requires authorized staging engagement.
- **Next Step:** Run `/pb-review` to verify DoD and human assertion sign-off.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Never test against production environments or real customer data (`Tier 3`).

## Verification
- Execute the targeted security test suite and full regression suite; confirm zero skipped or weakened assertions.
