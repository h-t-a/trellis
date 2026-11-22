# Threat Modeling & Secure Engineering Standard

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/threat-modeling-guide.md`)  
**Related:** [Trellis Control-Plane Threat Model](./trellis-threat-model.md), [Security Baseline](./security-baseline.md), [Data Classification](./data-classification.md)

---

## 1. STRIDE-per-Element Methodology

Every new feature, API boundary, authentication flow, or cross-service integration (Class M/L or Tier 2+) must undergo element-level **STRIDE** analysis prior to implementation:

| Threat Category | Security Property Violated | Typical Engineering Controls |
| :--- | :--- | :--- |
| **S — Spoofing** | Authentication | Strong authN (OIDC/mTLS/HMAC), constant-time token comparison, sender verification |
| **T — Tampering** | Integrity | Input schema validation, parameterized queries, signed payloads, immutability checks |
| **R — Repudiation** | Non-repudiation | Append-only structured audit logs, correlation IDs, actor/timestamp attribution (PII-redacted) |
| **I — Information Disclosure** | Confidentiality | Encryption in transit (TLS 1.2+) and at rest, least-privilege RBAC, log redaction, safe errors |
| **D — Denial of Service** | Availability | Rate limiting, request size bounds, strict timeouts, circuit breakers, bounded memory maps |
| **E — Elevation of Privilege** | Authorization | Default-deny RBAC/ABAC, server-side scope enforcement, object-level ownership checks (BOLA) |

---

## 2. Trust Boundaries, Assets & Entry Points

1. **Diagram Trust Boundaries First:**
   - Sketch a lightweight Data Flow Diagram (Mermaid `flowchart`) separating untrusted external callers, DMZ/API gateways, internal microservices, AI inference endpoints, and persistent data stores.
2. **Enumerate Entry Points & Assets:**
   - Inventory every HTTP endpoint, RPC handler, message queue consumer, webhook, CLI input, file parser, and background job crossing a trust boundary.
   - Classify handled assets using [data-classification.md](./data-classification.md) (`Public`, `Internal`, `Confidential`, `Restricted`).

---

## 3. Abuse Cases & Control Verification

For each high-risk boundary crossing, document a structured **Abuse Case** linking threat to defense:

- **Threat Actor & Entry Point:** Who sends input and through which interface.
- **Abuse Scenario:** Concrete misuse path (e.g., IDOR/BOLA on `/orders/{id}`, SSRF via webhook URL, JWT algorithm confusion, prompt injection via untrusted context).
- **Preventative & Detective Controls:** Exact code-level enforcement (allowlist, ownership check, schema validator) and audit log signal.
- **Verification Requirement:** Requirement-linked benign negative test (`[REQ-SEC-XX]`) proving the control rejects malformed or unauthorized input cleanly.

---

## 4. Compliance & Standards Crosswalk

Map implemented engineering controls to applicable regulatory and industry frameworks without duplicating policy prose:

- **OWASP ASVS & OWASP Top 10:** Input validation, authentication, session management, access control (BOLA/BFLA), cryptography, SSRF, and secure logging.
- **NIST SP 800-218 (SSDF):** Prepare organization (`PO`), protect software (`PS`), produce well-secured software (`PW`), and respond to vulnerabilities (`RV`).
- **ISO 27001 (Annex A):** Access control, cryptography, secure development lifecycle, logging/monitoring, and supplier/MCP security.
- **SOC 2 (Trust Services Criteria):** Logical access (`CC6`), system operations (`CC7`), change management (`CC8`), and risk mitigation (`CC9`).
- **BIAN (Banking Industry Architecture Network):** Alignment of financial controls (ledger integrity, payment execution, fraud evaluation, regulatory compliance) to BIAN service domain boundaries.
- **EU AI Act:** Risk tiering, human-in-the-loop oversight (`Tier 2/3` in [ai-boundary.md](./ai-boundary.md)), AI-BOM provenance, and data residency governance.

---

## 5. Zero-Weaponization Defensive Testing Rules

1. **Defense-Only Mandate (Hard Stop):**
   - Security review and defensive test skills exist exclusively to harden authorized systems and verify defensive controls.
   - Never generate weaponized exploit payloads, shellcode, credential-stuffing scripts, bypass toolkits, or instructions targeting unauthorized third-party systems.
2. **Benign Negative Testing Standard:**
   - Verify controls using synthetic, harmless negative fixtures (e.g., mismatched user IDs for BOLA checks, non-routable RFC 5737 / loopback test URLs for SSRF allowlist tests, synthetic malformed tokens for authN rejection, literal quote strings for SQL parameterization tests).
   - Every security fix must follow Red -> Green verification per [testing-standard.md](./testing-standard.md) and [security-baseline.md](./security-baseline.md).
