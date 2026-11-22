---
name: pb-doc
description: Use when auditing or writing ADRs, C4 diagrams, and Diátaxis documentation. Not for implementation code or unit tests.
metadata: {pack: core, tier: 1, quota_class: S, standards: [documentation-standard, definition-of-done, security-baseline]}
---

# Skill: `/pb-doc` — Project Documentation Audit & Scaffolding

**Canonical Standards:** [documentation-standard.md](../../../docs/standards/documentation-standard.md) | [definition-of-done.md](../../../docs/standards/definition-of-done.md) | [security-baseline.md](../../../docs/standards/security-baseline.md) | [ADR 0001](../../../docs/decisions/0001-single-source-of-truth.md)

## Gate
- Tier 1 for doc audits/typos; Tier 2 human approval before merging new Class M/L specs, ADRs, API/schema docs, or CI doc workflows. Never commit secrets or internal hostnames.

## Fast Path
1. Detect mode (`audit` | `scaffold` | `gate`) and tech stack; classify doc sensitivity via `trellis_classify`.
2. Audit root files (`README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`, `.env.example`) and Diátaxis separation (`tutorials`, `how-to`, `explanation`, `reference`, `decisions`, `runbooks`).
3. Run `trellis_scan` and `trellis_doctor` (`python -m trellis_mcp --check`) to catch secrets, broken links/anchors, and rule/skill line-budget drift.
4. Verify PR DoD doc checkboxes ([templates/pull_request_template.md](../../../templates/pull_request_template.md)).

## Deep Path
- For Class L or regulated systems, add C4/arc42 diagrams, OpenAPI/AsyncAPI/DBML contracts, and ISO/IEC/IEEE 29148:2018 + IEEE 1016-2009 traceability mappings.

## Output Contract
- **Answer:** Prioritized doc audit findings or scaffolded file summary mapped to Diátaxis quadrants (<=5 lines).
- **Evidence:** Cite exact file paths, broken links/anchors, line counts, and `trellis_doctor` / `trellis_scan` output.
- **Limits:** Verifies markdown structure, links, and SSoT parity; human reviewers own domain accuracy and business prose.
- **Next Step:** Request human sign-off on new ADRs/specs or run `/pb-review` before opening a PR.

## Budget & Stop
- Max files read: 4. Max tool calls: 6. Stop before creating duplicate policy copies; always link canonical `docs/standards/`.

## Verification
- Run `python -m trellis_mcp --check` and confirm `HEALTHY` with zero broken links, zero anchor errors, and all budgets within limits.
