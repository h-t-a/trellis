# Specification: `SPEC-004` — `v1.0.0` Trust-Boundary Hardening, Standards Finalization, Honest Retrieval & Clean OSS Release

- **Spec ID:** `SPEC-004`
- **Title:** `v1.0.0` Trust-Boundary Hardening, Standards Finalization, Honest Retrieval, AI-BOM Refresh & Clean OSS Release
- **Author:** `Htay Than Aung`
- **Date:** `2026-11-22`
- **Task Cost Class:** `Class L: Full Spec`
- **AI Boundary Tier:** `Tier 2: Human Approval Required` (with `Tier 3` human-only signing & visibility/release gates)
- **Status:** `IMPLEMENTED (v1.0.0)`
- **Related Specs:** [SPEC-001](./001-secure-multi-ai-trellis.md), [SPEC-002](./002-security-hardening.md), [SPEC-003](./003-modular-skill-packs.md)

---

## 1. Problem, Goal & Non-Goals

- **Problem Statement:** Independent review (`Review 2`, findings `N1`–`N8`) plus empirical verification identified: (1) a self-openable Tier 3 RE gate (`N1`); (2) 5 P1 runtime/security bugs (`.pyz` asset loading, `prompts/get` path traversal, remote `trellis_search_knowledge` clearance escalation, HTTP `/admin/session` & `Host`/`X-Forwarded-Proto`/key-rotation gaps, and Windows `setup-vm-once.ps1` `LocalService` ACL); (3) unfinished draft standards (`N6`) and threat-model naming ambiguity (`N5`); (4) symmetric-only bundle signing without client pinning/diff (`N2`), tag-pinned CI actions & narrow linting (`N3`), overclaimed vMF retrieval (`N4`), stale AI-BOM entries (`N7`), un-upgraded core skill cards (`N8`), and pre-scrub commits in public git history (`N1b`).
- **Goals:** Close every Review 2 finding and P1 bug across 6 sequential, test-first PRs and deliver a verified `v1.0.0` Clean Snapshot Public OSS release pipeline.
- **Non-Goals (Deferred to `v1.1`):** Adding `pb-sec-awareness`, `pb-sec-incident-triage`, and `pb-net-capture-analyze` until A/B trials inform next priorities; adding mandatory third-party Python runtime dependencies; rewriting git history on the existing private development repository.

---

## 2. Numbered Requirements & Traceability Matrix

| Requirement ID | PR Wave | Acceptance Summary | Verified By |
| :--- | :--- | :--- | :--- |
| `[REQ-TRL-46]` | PR 1 | Native Ed25519 (`ssh-keygen -Y`) human-only `--re-approve` gate, live target SHA-256, UTC expiry `<=30d`, non-placeholder checks, RE audit logs, and gating of both `pb-re-understand` and `pb-re-document` | `tests/test_v1_hardening_spec_004.py :: test_req_trl_46_*` |
| `[REQ-TRL-47]` | PR 1 | `prompts/get` skill-name validation and `_is_within_root` containment in `read_bundled_text` | `tests/test_v1_hardening_spec_004.py :: test_req_trl_47_*` |
| `[REQ-TRL-48]` | PR 1 | Remote `member` clearance cap (`Internal` max) in `trellis_search_knowledge` and active untrusted chunk wrapping (`_detect_doc_trust`) | `tests/test_v1_hardening_spec_004.py :: test_req_trl_48_*` |
| `[REQ-TRL-49]` | PR 1 | Lockout/Host/Origin/CSRF/audit on `/admin/session`, fail-closed `0.0.0.0` Host check, trusted-proxy-only `X-Forwarded-Proto`, scope preservation on `--rotate-key`, admin scope clear, UI Reset Filters separation | `tests/test_v1_hardening_spec_004.py :: test_req_trl_49_*` |
| `[REQ-TRL-50]` | PR 1 | Accurate `trellis_doctor(auto_fix=True)` status accounting, `skills/**/*.md` link scan, sequential `trellis_pipeline` order enforcement, and safe unstarted `shutdown()` | `tests/test_v1_hardening_spec_004.py :: test_req_trl_50_*` |
| `[REQ-TRL-51]` | PR 2 | Standalone `.pyz` zip asset loading for `skills.index.json`, `ai-bom.json`, and corpus chunks; `/admin/deploy` live `workspace_root` reload | `tests/test_v1_hardening_spec_004.py :: test_req_trl_51_*` |
| `[REQ-TRL-52]` | PR 2 | `scripts/setup-vm-once.ps1` `LocalService` ACL, system Python check, idempotent keys/firewall, TLS health probe, and `POST /admin/keys` signing hint | `tests/test_v1_hardening_spec_004.py :: test_req_trl_52_*` |
| `[REQ-TRL-53]` | PR 2 | Asymmetric Ed25519 + backward-compatible HMAC bundle/deploy verification, `--pin-manifest`, pre-write unified diff confirmation, remote `?packs=`, global pack pruning, safe JSON merge/backup, portable `/install.sh` | `tests/test_v1_hardening_spec_004.py :: test_req_trl_53_*` |
| `[REQ-TRL-54..55]` | PR 3 | All 15+ canonical standards finalized to `v1.0` (0 draft/placeholder markers), IBAN/JWT/40-line alignment, and rename `trellis-threat-model.md` / `threat-modeling-guide.md` | `tests/test_v1_hardening_spec_004.py :: test_req_trl_54_55_*` |
| `[REQ-TRL-56..57]` | PR 4 | 40-char SHA-pinned Actions, Dependabot with CodeQL grouping, CodeQL workflow with visibility-aware upload, widened Ruff (`E9, F, B, S`), and isolated-tempdir `.pyz` CI smoke test | `tests/test_v1_hardening_spec_004.py :: test_req_trl_56_57_*` |
| `[REQ-TRL-58..59]` | PR 5 | Pure-stdlib BM25 + sparse TF-IDF hybrid search, dead `numpy` removal, per-cluster `kappas[assignments[idx]]` fix, 55-query strict source-match benchmark, late-2026 verified AI-BOM (`source_url`/`verified_by`), data-driven router, and `vllm-on-prem` -> `openai/` mapping | `tests/test_vmf_bm25_benchmark.py`, `tests/test_v1_hardening_spec_004.py :: test_req_trl_58_59_*` |
| `[REQ-TRL-60..62]` | PR 6 | All 18 `core` skills upgraded to 6-section Skill Card schema enforced across 32/32 skills by doctor, `docs/references/` guides, A/B agent evaluation harness, `v1.0.0` version bump, doc drift cleanup, Clean Snapshot export script, and SHA-pinned GitHub Release workflow | `tests/skill_evals/test_core_pack_evals.py`, `tests/test_v1_hardening_spec_004.py :: test_req_trl_60_62_*` |

---

## 3. Security, Performance & Sign-Off

- **Zero Tier 3 Violations:** AI never holds real private signing keys, signs real RE approvals, changes repository visibility, or pushes directly to a public release repository.
- **Human Approval:** Approved by `Htay Than Aung` on `2026-11-22`.
