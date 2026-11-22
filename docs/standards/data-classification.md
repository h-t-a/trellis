# Data Classification Standard

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Related:** [AI Boundary](./ai-boundary.md), [Security Baseline](./security-baseline.md), [Approved MCP Servers](./approved-mcp-servers.json)

> This canonical standard defines data classification levels and AI exposure rules. The `trellis_classify` tool enforces these rules deterministically; adopting organizations may tighten thresholds to meet local legal/regulatory mandates.

## 1. Classification Levels

| Level | Description | Examples | AI Prompt | Logs / Commits |
| --- | --- | --- | --- | --- |
| **Public** | Safe for public disclosure. | Marketing copy, open-source docs | Allowed | Allowed |
| **Internal** | Non-public but low sensitivity. | Architecture notes, internal standards | Allowed | Allowed |
| **Confidential** | Business-sensitive or personal data. | Customer names, emails, phone numbers, balances, IBANs | Redact first (Blocked raw) | Redact first |
| **Restricted** | Regulated secrets or high-blast-radius data. | Passwords, API keys, Luhn PANs, private keys, JWT tokens, national IDs | **Blocked** | **Blocked** |

## 2. Rules

1. **Default deny:** If content cannot be confidently classified, treat it as **Confidential**.
2. **Restricted is Tier 3:** Never send Restricted data to an AI prompt, external cloud model, log sink, or commit.
3. **Redaction before prompting:** Replace Confidential identifiers (emails, phone numbers, IBANs, balances) with stable synthetic placeholders (for example `<USER_1>`, `<EMAIL_REDACTED>`, `<IBAN_REDACTED>`) and keep any mapping outside the AI context.
4. **Synthetic data for tests:** Use generated or anonymized fixtures, never production customer data.
5. **Deterministic gate:** Run `trellis_classify` before pasting logs or records into a prompt whenever classification is uncertain.

## 3. Automated Checks

- `trellis_classify` — classifies content into `Public` / `Internal` / `Confidential` / `Restricted`, blocks raw `Confidential` and `Restricted` prompts, and aligns IBANs to `Confidential` and JWTs/PANs/secrets/national IDs to `Restricted`.
- `trellis_scan` — detects secret/PAN patterns across tracked workspace files.
- `trellis_review` — blocks secrets/PANs in diffs and commit messages.

## 4. Sign-Off Record

- [x] Classification level definitions, examples, and IBAN/JWT boundaries verified against `trellis_classify` (`v1.0`, Htay Than Aung, `2026-11-22`).
- [x] Redaction, audit logging, and on-prem model routing controls verified (`trellis_route_model`, `TrellisAuditLogger`).
