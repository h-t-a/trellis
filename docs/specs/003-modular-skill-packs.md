# Specification: `SPEC-003` — Modular Skill Packs, Index Router, Linter & Golden Evals

- **Spec ID:** `SPEC-003`
- **Title:** Modular Skill Pack Architecture (`core`, `data`, `security`, `network`, `reverse`), Deterministic Skill Router & Pack Evals
- **Author:** `Htay Than Aung`
- **Date:** `2026-11-21`
- **Task Cost Class:** `Class L: Full Spec`
- **AI Boundary Tier:** `Tier 2: Human Approval Required` (with `Tier 3` reverse-engineering authorization gate)
- **Status:** `IMPLEMENTED & ARCHIVED (v1.0.0)`
- **Related Specs:** [SPEC-001](./001-secure-multi-ai-trellis.md), [SPEC-002](./002-security-hardening.md), [SPEC-004](./004-v1-hardening-and-release.md)

---

## 1. Problem, Goal & Non-Goals

- **Problem:** Prior to `SPEC-003`, skills were stored under `.agents/skills/` without modular pack boundaries, deterministic trigger routing, a compact card schema, or domain-specific standards for database security/migrations, threat modeling, networking, and authorized reverse engineering.
- **Goals:**
  1. Establish `skills/<pack>/pb-*/SKILL.md` as the single canonical source of truth across 5 domain packs (`core`, `data`, `security`, `network`, `reverse`), synced automatically to `.agents/skills/`, `.claude/skills/`, and `.claude/commands/`.
  2. Introduce `skills/skills.index.json`, the deterministic `trellis_skill_route` MCP tool, pack-selective installation (`--packs`), and a `<=40`-line Skill Card linter in `trellis_doctor`.
  3. Author 4 canonical domain standards (`database-standard.md`, `threat-modeling-guide.md`, `network-standard.md`, `re-policy.md`) and 14 specialized skills with golden routing and guardrail evals.
- **Non-Goals (Deferred to `v1.1`):** `pb-sec-awareness`, `pb-sec-incident-triage`, and `pb-net-capture-analyze` deferred pending A/B agent trial evidence.

---

## 2. Numbered Requirements & Implementation Status

| Requirement ID | Domain | Deliverable | Status | Verified By |
| :--- | :--- | :--- | :---: | :--- |
| `[REQ-TRL-31]` | Architecture | Canonical `skills/<pack>/` tree, `skills/skills.index.json`, and `--packs` sync/install filter | Implemented | `tests/test_skill_architecture.py` |
| `[REQ-TRL-32]` | Governance | `trellis_doctor` enforces `<=40` lines, frontmatter metadata, `Use when` / `Not for` phrases, standards existence, and trigger uniqueness | Implemented | `tests/test_skill_architecture.py` |
| `[REQ-TRL-33]` | Routing | `trellis_skill_route` MCP tool with deterministic trigger scoring, `not_for` penalty, and Tier/gate reporting | Implemented | `tests/test_skill_architecture.py` |
| `[REQ-TRL-34..36]` | Data Pack | `database-standard.md` + 4 data skills (`pb-db-erd`, `pb-db-sqli-defense`, `pb-db-review`, `pb-db-migration`) + golden evals | Implemented | `tests/skill_evals/test_data_pack_evals.py` |
| `[REQ-TRL-37..39]` | Security Pack | `threat-modeling-guide.md` + 4 security skills (`pb-sec-threat-model`, `pb-sec-review`, `pb-sec-standards-map`, `pb-sec-defense-tests`) + alias `pb-security-audit` | Implemented | `tests/skill_evals/test_security_pack_evals.py` |
| `[REQ-TRL-40..42]` | Network Pack | `network-standard.md` + 3 network skills (`pb-net-diagnose`, `pb-net-review`, `pb-net-design`) + golden evals | Implemented | `tests/skill_evals/test_network_pack_evals.py` |
| `[REQ-TRL-43..45]` | Reverse Pack | `re-policy.md` + 3 Tier 3 gated RE skills (`pb-re-authorize`, `pb-re-understand`, `pb-re-document`) + `check_re_authorization` gate (cryptographically hardened in `SPEC-004` `[REQ-TRL-46]`) | Implemented | `tests/skill_evals/test_re_pack_evals.py` |

---

## 3. Sign-Off & Archive Record

- **Delivered Across:** PRs `#17`–`#21` (merged into `master`).
- **Human Sign-Off:** Approved and archived by `Htay Than Aung` on `2026-11-22`.
