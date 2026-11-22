# Definition of Done (DoD)

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/definition-of-done.md`)

> [!NOTE]
> These checklists establish Trellis's canonical OSS enterprise/banking baseline. Adopting teams may add stricter organizational gates via repository ADRs without weakening any mandatory control below.

---

## 1. Story / Change Level Checklist

Every feature story, bug fix, or pull request must satisfy all of the following before merge:

- [ ] **Implementation Plan Reviewed Before Code:** An Implementation Plan (Antigravity artifact or [implementation-plan.md](../../templates/implementation-plan.md)) was reviewed and approved by a human before writing any **Class M / Class L** or **Tier 2** code (see Section 3).
- [ ] **Human Code Review:** All code changes have been critically reviewed by a human developer (with cross-model or independent review for Class L / security-sensitive PRs).
- [ ] **Tests Written and Passing in CI:** Requirement-linked tests (`[REQ-NNN-XX]`) at the appropriate levels (see [testing-standard.md](./testing-standard.md)) verify meaningful assertions, followed Red -> Green order, and pass cleanly in CI with zero skipped or weakened assertions.
- [ ] **Lint, Format, and Static Analysis Clean:** All linters (`ruff`), code formatters, workspace doctor checks (`trellis-mcp --check`), and static security analyzers pass with zero unapproved warnings or errors.
- [ ] **Secret Scan and Dependency Scan Clean:** Pre-commit/CI secret detection (`trellis_scan`) and dependency vulnerability scans (`pip-audit` / SCA) pass cleanly (see [security-baseline.md](./security-baseline.md)).
- [ ] **Documentation or ADR Updated:** Project documentation or an Architecture Decision Record (`docs/decisions/`) is updated whenever system behavior, public APIs, schemas, or architecture changed.
- [ ] **Walkthrough / PR Disclosure of AI Usage:** The Walkthrough artifact ([walkthrough.md](../../templates/walkthrough.md)) or Pull Request description ([pull_request_template.md](../../templates/pull_request_template.md)) clearly states what changed and where AI assistance was used.

---

## 2. Release Level Checklist

Every production release candidate must satisfy all of the following before deployment sign-off:

- [ ] **Regression Suite Green:** The full automated regression, security, and standalone artifact smoke test suite passes cleanly across all supported runtimes.
- [ ] **Performance SLA Verified with Report Attached:** Performance testing has been executed against the agreed SLA (see [performance-sla.md](./performance-sla.md)), and the full report (percentiles, error rate, resource monitoring) is attached to the release record.
- [ ] **Migrations and Schema Changes Reviewed by a Human:** All database schema changes, Expand/Contract migration scripts, and data backfills have been explicitly reviewed and approved by a human (Tier 2 in [ai-boundary.md](./ai-boundary.md), [database-standard.md](./database-standard.md)).
- [ ] **Rollback Plan Documented:** A tested or verified step-by-step rollback procedure (including artifact backup and database/state compatibility) is documented.
- [ ] **Monitoring and Alerts in Place:** Application metrics, redacted audit logs, dashboards, and operational alerts for new or modified flows are active.
- [ ] **Sign-Off by Named Owner:** Explicit release approval is recorded by the designated release owner (Section 3.2).

---

## 3. Plan Thresholds & Role-Based Sign-Off Matrix

### 3.1 Significant Code vs. Autonomous Small Fix Threshold
- **No Formal Plan Artifact Required (`Class S` + `Tier 1` ONLY):** Single-file, `< 30` changed lines, deterministic root cause or editorial/docs/lint fix with zero touch to auth, authorization, input validation, DB schema/migrations, API contracts, CI/CD, security config, or financial/ledger logic (see [quota-efficiency.md](./quota-efficiency.md)).
- **Mandatory Implementation Plan Before Code (`Class M` / `Class L` or ANY `Tier 2` Touch):** Multi-file changes (`>= 2` files), `>= 30` lines of logic change, new public APIs/CLI flags, or **any single-line touch** to a Tier 2 domain.

### 3.2 Configurable Role-Based Sign-Off Owners

| Change / Release Scope | Required Sign-Off Role(s) (OSS Default / Regulated Enterprise) | Minimum Evidence Artifact |
| :--- | :--- | :--- |
| **Story PR (Tier 1 / Class S)** | 1 Peer Engineer / Maintainer | Passing CI + PR summary |
| **Story PR (Tier 2 / Class M–L)** | Tech Lead / Code Owner (+ Security Reviewer for auth/crypto/API) | Approved Plan + Walkthrough + Red->Green CI |
| **Tier 3 Exception / RE Approval** | Security Lead / Named Human Approver (out-of-band Ed25519 key) | Signed `docs/re/<target>-authorization.md.sig` + Audit Log |
| **Production Release (`vX.Y.Z`)** | Release Owner + Tech Lead (+ QA Lead & Security Lead in regulated banking) | Release DoD Checklist + SLA Report + Signed Artifacts |
