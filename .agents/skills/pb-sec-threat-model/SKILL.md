---
name: pb-sec-threat-model
description: Use when performing STRIDE threat modeling, trust boundary mapping, and abuse-case design for features. Not for line-by-line code audits.
metadata: {pack: security, tier: 2, quota_class: M, standards: [threat-modeling-guide, security-baseline, data-classification]}
---

# Skill: `/pb-sec-threat-model` — STRIDE Threat Modeling & Abuse Cases

**Canonical Standards:**
- [docs/standards/threat-modeling-guide.md](../../../docs/standards/threat-modeling-guide.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)
- [docs/standards/data-classification.md](../../../docs/standards/data-classification.md)

## Gate
- Tier 2 human review required. Classify handled assets via `trellis_classify`; never embed real secrets or PII.

## Fast Path
1. Diagram actors, services, data stores, and trust boundaries in Mermaid `flowchart`.
2. Enumerate every external and cross-boundary entry point (APIs, webhooks, queues, parsers).
3. Run STRIDE-per-element analysis (Spoofing, Tampering, Repudiation, Info Disclosure, DoS, EoP).
4. Map top threats to concrete abuse cases and code-level preventative/detective controls.
5. Assign `[REQ-SEC-XX]` verification tests for every high-severity threat.

## Deep Path
- For Class L or regulated systems, include supply-chain/MCP attack surfaces and residual-risk sign-off per [docs/references/stride-mitigations/README.md](../../../docs/references/stride-mitigations/README.md).

## Output Contract
- **Answer:** Mermaid trust-boundary diagram and prioritized STRIDE threat & control table.
- **Evidence:** Cite specific endpoints, files, data classification tiers, and boundary crossings.
- **Limits:** State assumed upstream controls (WAF, IdP, TLS termination) and out-of-scope components.
- **Next Step:** Author benign control tests via `/pb-sec-defense-tests` or review code via `/pb-sec-review`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Pause for human sign-off on accepted residual risks.

## Verification
- Confirm every boundary crossing has at least one control and linked `[REQ-SEC-XX]` negative test requirement.
