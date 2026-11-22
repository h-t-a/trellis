# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-11-22

### Added

- **`SPEC-004` Trust-Boundary Hardening & Clean OSS Release (`[REQ-TRL-46..62]`):**
  - Added native zero-dependency Ed25519 signing/verification (`trellis_mcp/signing.py` wrapping `ssh-keygen -Y`) for human-only `--re-approve` Tier 3 reverse-engineering approvals (`docs/re/allowed_signers`, live SHA-256, UTC expiry `<=30d`, audit logs) and asymmetric bundle/deploy verification (`--allowed-signers`, `--deploy-allowed-signers`, `--bundle-ed25519-key`).
  - Added client-side pinned per-standard SHA-256 manifest verification (`--pin-manifest`), pre-write unified diff confirmation (`--yes`), remote `?packs=` filtering (default `core,data,security`), global pack pruning (preserving custom non-Trellis skills), and safe JSON merging/backup in `editors.py`.
  - Added SHA-pinned CI workflows (`.github/workflows/ci.yml`, `codeql.yml`, `release.yml`), grouped `.github/dependabot.yml`, widened Ruff (`E9, F, B, S`), and isolated-tempdir `.pyz` functional smoke testing.
  - Added pure-stdlib Okapi BM25 + sparse TF-IDF hybrid search (`mode`: `hybrid`/`bm25`/`tfidf`) with 55-query strict source-match retrieval benchmark covering all 16 canonical standards.
  - Refreshed `docs/standards/ai-bom.json` to verified late-2026 lineups with per-entry `source_url`, `verified_by`, `last_verified`, `deprecation`, and data-driven `task_priorities`; made `trellis_mcp/router.py` 100% data-driven and mapped `vllm-on-prem` to `openai/` (`http://127.0.0.1:8000/v1`).
  - Upgraded all 18 `core` skills to the 6-section Skill Card schema enforced across all 32/32 skills by `trellis_doctor`, added `docs/references/{db-sqli-patterns,stride-mitigations,tcp-triage-ladder}/README.md`, archived `SPEC-003`/`SPEC-004`, added the 8-task A/B evaluation harness (`scripts/run_skill_ab_trials.py` + `docs/knowledge/skill-ab-trial-protocol.md`), and added `scripts/export-clean-snapshot.ps1`.
- **`SPEC-003` Modular Skill Packs (`[REQ-TRL-31..45]`):**
  - Restructured 32 `/pb-*` skills into 5 canonical packs (`core`, `data`, `security`, `network`, `reverse`) under `skills/` with `skills/skills.index.json`, `trellis_skill_route`, pack-selective `--packs` installs, and 4 domain standards (`database-standard.md`, `threat-modeling-guide.md`, `network-standard.md`, `re-policy.md`).
- **`SPEC-002` Security Hardening & Supply-Chain Controls (`[REQ-TRL-17..30]`):**
  - Added remote write blocks (`save_to_file`, `auto_fix`), `_is_within_root()` path containment, read-only member default scopes, separate deploy signing key, non-loopback TLS guard, Host/proxy protections, rolling TTL lockout eviction, and `docs/standards/trellis-threat-model.md`.

### Changed

- Finalized all canonical standards and templates in `docs/standards/` to `v1.0` (`0` draft/placeholder markers in `trellis_doctor`), renamed threat-model files unambiguously to `trellis-threat-model.md` and `threat-modeling-guide.md` (with backward-compatible aliases), and aligned IBAN classification (`Confidential`) and `<=40` line skill budgets.
- Removed dead optional `numpy` extra from `pyproject.toml` and `trellis_mcp/knowledge.py`.

### Fixed

- Closed 5 P1 bugs: standalone `.pyz` zip asset loading (`skills.index.json`, `ai-bom.json`, knowledge corpus) + live `/admin/deploy` `workspace_root` reload; `prompts/get` path traversal containment; remote `trellis_search_knowledge` member clearance cap (`Internal` max) + active untrusted chunk wrapping; HTTP `/admin/session` lockout/Host/Origin/CSRF/audit + fail-closed `0.0.0.0` Host + trusted-proxy-only `X-Forwarded-Proto` + `--rotate-key` scope preservation + UI Reset Filters separation + safe unstarted `shutdown()`; `scripts/setup-vm-once.ps1` `LocalService` ACL & idempotency.
- Fixed `find_similar_rcas()` per-cluster `kappas[assignments[idx]]` bug, `make_ollama_embedder()` `file://` URL scheme validation, `trellis_doctor(auto_fix=True)` status accounting, and `trellis_pipeline` forward stage-skip enforcement.

### Earlier Pre-1.0 Additions (`0.1.0` -> `1.0.0`)

- **Documentation Standard, Thin Rules & `/pb-doc` Skill (`[REQ-DOC-01..06]`):**
  - Added canonical `docs/standards/documentation-standard.md` covering Diátaxis separation, Git Docs-as-Code & wiki boundaries, C4/arc42/ADRs, API/DB/IaC/UI/code/ML contracts, SRE runbooks vs. playbooks, CI quality gates, `AGENTS.md` / `/llms.txt` v2, and an ISO/IEC/IEEE 29148:2018 & IEEE 1016-2009 compliance appendix.
  - Added always-on workspace rule `.agents/rules/documentation.md`, modular rule `.claude/rules/documentation.md`, and the 18th unified skill `/pb-doc` (`.agents/skills/pb-doc/SKILL.md`, synced via `--sync-workspace` and exposed via MCP `prompts/*`).
  - Registered `documentation-standard` and `data-classification` in `docs/standards/standards.json` and `STANDARD_FILE_MAP`.
- **SPEC-001 Security, Audit & Protocol Hardening (`[REQ-TRL-01..07]`):**
  - Loopback bind default (`127.0.0.1`), `Origin` allowlist checks (`403`) on `/mcp` and `/admin/*`, and `--allowed-origin` CLI flag.
  - Redacted JSONL audit logging (`trellis_mcp/audit.py`, `--audit-log`) stripping Bearer tokens and Luhn PANs.
  - Repeated `401` per-IP lockout (`429`) and per-key tool `scopes` enforcement (`--scopes`, `POST /admin/keys`).
  - MCP `protocolVersion` negotiation (`2025-06-18`, `2025-03-26`, `2024-11-05`) and `MCP-Protocol-Version` header validation (`400`).
  - Luhn-validated PAN checks, JWT, Myanmar NRC, phone, and IBAN redaction detectors plus `wrap_untrusted_context` delimiter escaping.
  - `TrellisKeyStore` `(st_mtime_ns, st_size)` cache and `/readyz` bundle digest TTL cache.
  - Hardened `.claude/settings.json` deny list & wired `PreToolUse` / `Stop` hooks.
- **Multi-AI Orchestration, vMF Knowledge & Expanded Skills (`[REQ-TRL-08..15]`):**
  - `trellis_search_knowledge` (zero-dep TF-IDF + von Mises-Fisher clustering, `(cosine, kappa)` confidence, access filter, anomaly gate, behavioral drift, Canary sandbox, and RCA deduplication).
  - `trellis_route_model` + LiteLLM config generator + `docs/standards/ai-bom.json` covering legally licensed commercial APIs (`perplexity/sonar*`, `xai/grok-*`, `gemini/*`, `anthropic/claude-*`, `openai/gpt-5*`, `mistral/*`) and commercial open-weight on-prem models (`Apache-2.0`, `Llama 3.3 Community License`).
  - `trellis_pipeline`, `trellis_synthesize`, and unauthenticated A2A agent card (`GET /.well-known/agent.json`).
  - Unified all workflow skills cleanly under `/pb-*` (17 non-overlapping skills: `/pb-plan`, `/pb-spec`, `/pb-pipeline`, `/pb-rca`, `/pb-enhance`, `/pb-handoff`, `/pb-review` merging `code-review`, `/pb-release-check`, `/pb-route`, `/pb-synthesize`, `/pb-knowledge`, `/pb-git-convention`, `/pb-data-classification`, `/pb-mcp-audit`, `/pb-security-audit`, `/pb-test-writer`, `/pb-perf-test`), dynamically exposed via MCP `prompts/list` + `prompts/get`, with stale mirror pruning in `sync_workspace` and tests in `tests/test_spec_001_upgrades.py`.
- **Documentation Sync:** Updated `README.md`, `CONTRIBUTING.md`, `docs/how-to-use.md`, `docs/deployment-guide.md`, `docs/onboarding.md`, `scripts/sync-tool-configs.md`, and `.env.example` to match `ui.py`/`branding.py` Admin Dashboard UI, practical tool usage workflows, HTTP endpoints, env vars, `--rotate-key`/`--emit-config` CLI flags, and the full 42-test suite (`unittest discover -s tests`).
- `trellis_test` MCP tool for REQ-linked failing test skeletons (Python, TypeScript, Java, C#).
- `trellis_scan` MCP tool for secret/PAN scanning with optional `pip-audit` integration.
- `trellis_classify` MCP tool implementing the Public/Internal/Confidential/Restricted AI prompt gate.
- `trellis_mcp_registry` MCP tool enforcing the approved MCP server allowlist.
- `trellis_verify` MCP tool for SHA-256/HMAC provenance verification of retrieved standards.
- `trellis_analytics` MCP tool for token/cost/quota reporting from a local usage ledger.
- `--emit-config` bridge generating MCP config for VS Code, JetBrains, Cursor, Windsurf, and Claude.
- Versioned standards manifest (`docs/standards/standards.json`) with offline cache (`--sync-cache`).
- Admin key-management dashboard at `GET /admin/dashboard`.
- HttpOnly admin dashboard sessions: key exchange via `POST /admin/session`, 15-minute signed cookie, `SameSite=Strict`, CSRF header enforcement, server-side sign-out, and nonce-based CSP. The raw admin key is no longer stored in browser storage.
- `docs/standards/approved-mcp-servers.json` and `docs/standards/data-classification.md` (draft).
- Workspace doctor checks for JSON validity, skill mirror parity, broken relative links, and `--dry-run` previews.
- `/readyz` readiness endpoint and admin-only `/metrics` endpoint with per-key usage counters.
- `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, and an MIT `LICENSE`.

### Fixed

- Fixed silent `KeyError` in `tool_trellis_rca` (`similarity`/`summary` -> `cosine`/`excerpt`) so `## 5. Similar Prior RCAs` renders cleanly (`[REQ-TRL-10]`).
- Expanded `trellis_mcp/knowledge.py` corpus indexing to cover root docs (`README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`), `templates/*.md`, `docs/integrations/*.md`, and `docs/how-to-use.md` with `**Classification:**` metadata parsing.
- Aligned `tool_trellis_spec` Part A and Part B headings with `templates/spec-template.md`, extended `tool_trellis_doctor` to check `GEMINI.md` line budgets, root docs, and local `#heading` anchors, and fixed `README.md` section ordering (`3.2 -> 3.3 -> 3.4`).
- `.claude/commands/*.md` relative links now resolve after skill mirroring.
- `docs/deployment-guide.md` no longer links to an unbuilt `dist/` artifact.

## [0.1.0] - 2026-11-12

### Added

- Zero-dependency `trellis-mcp` MCP server, HTTP server, installer, and workspace doctor.
- Canonical standards in `docs/standards/` and shared skills in `.agents/skills/`.
- Bearer-token RBAC with hashed-at-rest keys, expiry, rotation, TLS, request limits, and signed deploys.
