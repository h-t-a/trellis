---
name: pb-data-classification
description: Use when classifying data into Public/Internal/Restricted tiers and scanning PII. Not for threat modeling or network audits.
metadata: {pack: core, tier: 1, quota_class: S, standards: [data-classification, security-baseline, ai-boundary]}
---

# Skill: `/pb-data-classification` — Data Tier & Secret/PII Guard

**Canonical Standards:** [data-classification.md](../../../docs/standards/data-classification.md) | [security-baseline.md](../../../docs/standards/security-baseline.md) | [ai-boundary.md](../../../docs/standards/ai-boundary.md)

## Gate
- Tier 1 read-only scan; Tier 3 hard block on sending unredacted `Confidential`/`Restricted` data, secrets, or real customer PII/PANs to external LLMs or logs.

## Fast Path
1. Call `trellis_classify` on a safe summary or snippet to assign `Public`, `Internal`, `Confidential`, or `Restricted`.
2. Run `trellis_scan` to detect Luhn-valid PANs, JWTs, API keys/secrets, Myanmar NRCs, regional phones, and IBANs without echoing raw values.
3. For `Confidential` or `Restricted` payloads, block external cloud APIs and invoke `/pb-route` for on-prem inference or redact with `<PAN_REDACTED>` / `<USER_1>`.

## Deep Path
- For multi-service data flows or regulatory scope reviews, combine with `/pb-sec-standards-map` and document residency boundaries in an ADR.

## Output Contract
- **Answer:** Assigned data tier, prompt/log allow verdict, and required redaction or on-prem routing action (<=5 lines).
- **Evidence:** Cite `trellis_classify` / `trellis_scan` pattern categories and file paths (never raw secret or PII strings).
- **Limits:** Regex/Luhn detectors are deterministic guardrails and do not replace human review of domain-specific proprietary context.
- **Next Step:** Invoke `/pb-route` if on-prem inference is required, or `/pb-review` before committing sanitized changes.

## Budget & Stop
- Max files read: 2. Max tool calls: 4. Stop immediately if live production credentials or unredacted PANs appear; ask user to sanitize.

## Verification
- Re-run `trellis_classify` and `trellis_scan` after redaction and confirm verdict is `PASS` with zero `Restricted` findings.
