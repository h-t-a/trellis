---
name: pb-sec-standards-map
description: Use when mapping controls to OWASP ASVS, NIST SSDF, ISO 27001, SOC 2, BIAN, and EU AI Act frameworks. Not for code vulnerability hunting.
metadata: {pack: security, tier: 1, quota_class: S, standards: [threat-modeling-guide, security-baseline, ai-boundary]}
---

# Skill: `/pb-sec-standards-map` — Compliance & Security Standards Crosswalk

**Canonical Standards:**
- [docs/standards/threat-modeling-guide.md](../../../docs/standards/threat-modeling-guide.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)
- [docs/standards/ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 1 advisory mapping; formal compliance attestation and legal sign-off remain strictly human (`Tier 3`).

## Fast Path
1. Identify the target feature controls (authN, RBAC, logging, encryption, AI routing, change gates).
2. Select requested frameworks: **OWASP ASVS**, **NIST SP 800-218 (SSDF)**, **ISO 27001**, **SOC 2**, **BIAN**, **EU AI Act**.
3. Build a traceability crosswalk linking each implemented control to specific framework clauses and evidence files.
4. Flag uncovered gaps with owner, priority, and target remediation skill.

## Deep Path
- For regulated banking/AI releases, attach AI-BOM provenance (`docs/standards/ai-bom.json`) and audit log evidence.

## Output Contract
- **Answer:** Traceability matrix (`Control | Framework Clause | Status | Evidence | Gap`).
- **Evidence:** Cite concrete repository files, CI workflows, standards docs, and passing test IDs.
- **Limits:** Engineering mapping only — does not constitute legal counsel or formal external audit certification.
- **Next Step:** Close identified control gaps via `/pb-sec-review` or `/pb-plan`.

## Budget & Stop
- Max files read: 4. Max tool calls: 6. Escalate regulatory interpretation questions to compliance owners.

## Verification
- Verify every `Implemented` row links to an existing file, configuration, or passing automated test in the repo.
