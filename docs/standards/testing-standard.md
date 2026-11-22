# Testing Standard

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/testing-standard.md`)  
**Domain Context:** Enterprise banking, regulated financial, and high-reliability systems where testing discipline and auditability are first-class concerns.

---

## 1. Test Levels & Merge-Blocking Matrix

Every engineering project adopting Trellis enforces the following seven test levels:

| Test Level | What It Verifies | Who Writes It | Where It Runs | Merge-Blocking Gate |
| :--- | :--- | :--- | :--- | :--- |
| **Unit** | Pure business logic, edge cases, boundary validation, parsers, deterministic rules in isolation | Feature developer (or AI-drafted with human assertion review) | Local dev + every PR in CI (`< 2 min`) | **Mandatory PR block** (100% pass, 0 skipped/weakened) |
| **Integration** | Module boundaries, DB queries/transactions, HTTP auth/middleware, file/subprocess I/O, standalone `.pyz` execution | Feature developer / backend engineer | Local dev + every PR in CI (`< 5 min`) | **Mandatory PR block** |
| **Contract (API)** | OpenAPI/JSON-RPC/MCP schemas, backward compatibility, error payload formats, status codes | API owner + consumer engineer | PR in CI on contract/schema changes | **Mandatory PR block** on API/MCP changes |
| **End-to-End (E2E)** | Critical multi-step user journeys across UI, API, and backing services | QA engineer + feature developer | Pre-merge staging or nightly/release CI | **Mandatory Release block** (smoke subset on PR for critical flows) |
| **Performance** | Throughput (TPS), latency percentiles (`p50`/`p95`/`p99`), error rate, and saturation against SLA ([performance-sla.md](./performance-sla.md)) | Performance / backend engineer | Production-like staging environment with realistic data volume | **Mandatory Release block** (plus per-PR hot-path benchmark on perf changes) |
| **Security (SAST, SCA, Negative Defense)** | Static vulnerabilities (`ruff`/`CodeQL`), secret/PAN leaks (`trellis_scan`), vulnerable dependencies (`pip-audit`), and benign negative security controls | Security engineer + feature developer | Pre-commit hook + every PR in CI (DAST on staging pre-release) | **Mandatory PR block** (secrets, SAST high/critical, negative defense tests) |
| **Regression / Smoke** | Full requirement-linked regression suite and deployment smoke verification | Engineering team (cumulative) | Every PR + pre-release staging + post-deploy smoke | **Mandatory PR & Release block** |

---

## 2. Testing Policy

1. **Test Data Management:**
   - Generate deterministic synthetic or anonymized fixtures inside isolated temporary directories or ephemeral test databases.
   - Never copy production snapshots containing customer PII, Luhn-valid real PANs, real tokens, or real private keys into test suites (`Tier 3` prohibition in [ai-boundary.md](./ai-boundary.md) and [data-classification.md](./data-classification.md)).
   - Cryptographic tests must generate throwaway ephemeral keypairs inside `tempfile.TemporaryDirectory()` and discard them after execution.
2. **Environment Strategy:**
   - **Local:** Fast unit/integration suite running offline with zero external network dependencies.
   - **CI (PR):** Clean ephemeral runners across all supported OS/runtime versions (e.g., Python 3.9–3.13 on Linux + Windows) with workspace sync, doctor, lint, secret scan, and packaged artifact smoke checks.
   - **Staging / Pre-Release:** Production-like topology and seeded data volume for E2E, DAST, and sustained Load/Soak tests.
3. **Risk-Based Coverage Policy:**
   - Prioritize behavioral and negative-path assertions over vanity line-coverage numbers:
     - **Tier 2 / Critical Domains (authN/authZ, crypto, validation, ledger/money movement, parsers, migrations):** Require >= 90% branch/statement coverage plus explicit benign negative tests for every trust boundary.
     - **Core Business Logic & Services:** Require >= 80% meaningful coverage covering happy path, boundary values, and failure/retry paths.
     - **Low-Risk Glue / UI Boilerplate:** Focus on contract/integration assertions rather than brittle mock-heavy unit tests.
4. **Flaky-Test Policy:**
   - Any test failing non-deterministically without a code change is classified as a **P1 reliability defect**.
   - Quarantine only via a tracked issue with a named owner and **5-business-day fix SLA**—never silently ignore, delete, or permanently skip flaky tests.
   - Eliminate root causes of flakiness (wall-clock sleeps, fixed ports, shared mutable state, unsorted dict/filesystem assumptions, external network calls).

---

## 3. Rules for AI-Written Tests

When AI coding assistants (Claude Code, Antigravity IDE, or subagents) author or modify tests, the following five rules are mandatory:

1. **Human Review for Meaningful Assertions:** A human engineer must verify that every AI-written test asserts observable behavior, error paths, and invariants—never tautological assertions or mock-only tests that pass when production code is broken.
2. **Never Delete, Skip, or Weaken Tests (`Tier 3` Prohibition):** AI agents must **never** delete, skip (`.skip`, `@Disabled`, `@Ignore`, `@unittest.skip`, `@pytest.mark.skip`), loosen assertions, or narrow test scope to make a failing build turn green ([ai-boundary.md](./ai-boundary.md)).
3. **Failing Test First (`Red -> Green`):** Every new requirement and bug fix must start with an automated test that fails strictly because the capability is absent or the bug reproduces, and passes only after applying the minimal implementation diff.
4. **Requirement Traceability (`[REQ-NNN-XX]`):** Every test must state the requirement ID, acceptance criterion, or defect ID it verifies in its name, docstring, or comment so automated reviewers can trace spec-to-test coverage.
5. **Mutation Testing:** For high-criticality modules (auth, crypto, access control, financial calculations), periodically run mutation testing (e.g., `mutmut` for Python, `PIT` for Java, `Stryker` for TS/JS) during release hardening to confirm that injected faults actually fail assertions (target mutation score >= 80% on critical logic).

---

## 4. CI & Local Hook Gates

Aligned with [definition-of-done.md](./definition-of-done.md):

- **Story / PR CI Gate (Required Status Checks on `master`):**
  - Full unit, integration, contract, and security regression suite passes across the runtime matrix (stage timeout `<= 10 min`).
  - Workspace doctor (`trellis-mcp --check`), skill mirror parity (`--sync-workspace` + `git diff --exit-code`), and standalone `.pyz` functional smoke test pass cleanly.
  - Static lint (`ruff`), secret/PAN scanner (`trellis_scan`), dependency audit (`pip-audit`), and CodeQL pass with zero high/critical findings.
- **Release Gate:**
  - Full regression suite green across all platforms.
  - Performance SLA load-test report attached ([performance-sla.md](./performance-sla.md)).
  - Release artifacts built, hashed (`SHA256SUMS`), and cryptographically signed.
- **Local Developer Enforcement:**
  - Configure automated local hooks (`.claude/hooks/run-tests.sh`, `.claude/hooks/secret-scan.sh`, `.claude/hooks/validate-bash.sh`) to catch failures before commits leave the workstation.
