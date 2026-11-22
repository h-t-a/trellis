---
name: pb-sec-review
description: Use when auditing code, authN/authZ, OWASP Top 10 sinks, hooks, and MCP configs for security flaws. Not for compliance matrix mapping.
metadata: {pack: security, tier: 2, quota_class: M, standards: [security-baseline, threat-modeling-guide, ai-boundary]}
---

# Skill: `/pb-sec-review` — Unified Security & Vulnerability Review

**Canonical Standards:**
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)
- [docs/standards/threat-modeling-guide.md](../../../docs/standards/threat-modeling-guide.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Mandatory Tier 2 gate; zero-weaponization rule applies. Flag any Tier 3 violation or secret leak immediately.

## Fast Path
1. Run `trellis_scan` and `trellis_mcp_registry` to check for secrets, Luhn PANs, unsafe hooks, and MCP scope.
2. Audit `git diff` or target files against OWASP Top 10: injection sinks, broken access control (BOLA/BFLA), authN/session flaws, SSRF, insecure crypto, and sensitive data logging.
3. Verify fail-closed defaults, path containment, constant-time token checks, and least-privilege scopes.
4. Classify findings by severity (**Critical / Tier 3**, **High / Tier 2**, **Medium**, **Passed Controls**).
5. Propose minimal defensive fixes paired with benign negative regression tests.

## Deep Path
- For auth, crypto, or payment modules, cross-check against `pb-sec-threat-model` abuse cases and OWASP ASVS.

## Output Contract
- **Answer:** Severity-grouped findings table with concrete defensive remediation steps.
- **Evidence:** Cite exact file paths, line numbers, sink patterns, and violated standard clauses.
- **Limits:** Scope limited to inspected diff/files; dynamic runtime and infra controls require separate verification.
- **Next Step:** Add regression assertions via `/pb-sec-defense-tests` and run `/pb-review` before merge.

## Budget & Stop
- Max files read: 6. Max tool calls: 8. Stop immediately for human escalation on Critical/Tier 3 findings.

## Verification
- Confirm `trellis_scan` returns `PASS`, no raw secrets are echoed, and every High/Critical issue has a fix plan.
