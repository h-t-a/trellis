---
name: pb-git-convention
description: Use when crafting Conventional Commits, branch names, and verifying pre-push gates. Not for resolving code review comments.
metadata: {pack: core, tier: 1, quota_class: S, standards: [git-convention, security-baseline]}
---

# Skill: `/pb-git-convention` — Conventional Commits & Branch Hygiene

**Canonical Standards:** [git-convention.md](../../../docs/standards/git-convention.md) | [security-baseline.md](../../../docs/standards/security-baseline.md)

## Gate
- Tier 1 for commit/branch formatting; Tier 3 hard prohibition against force-pushing `master`, committing `.env`/`.trellis_keys.json`/secrets/PANs, or bypassing failing tests.

## Fast Path
1. Validate semantic branch name: `<type>/<short-kebab>` (e.g., `feat/model-router`, `fix/lockout-window`, `sec/origin-allowlist`, `docs/git-skill`).
2. Format Conventional Commit header: `<type>(<scope>): <lowercase imperative summary>` (`<=72` chars, no trailing `.`); allowed types: `feat`, `fix`, `sec`, `audit`, `refactor`, `perf`, `build`, `ci`, `test`, `docs`, `style`, `chore`.
3. Wrap optional body lines at 72 chars explaining **why**, citing `[REQ-NNN-XX]` IDs, and omitting unauthorized AI co-author trailers.
4. Run `trellis_scan` (or `.claude/hooks/secret-scan.sh`) and confirm targeted tests pass before pushing.

## Deep Path
- For multi-PR releases or clean-snapshot OSS exports, verify author email hygiene (`@users.noreply.github.com`) and sign tags per release policy.

## Output Contract
- **Answer:** Validated branch name, formatted Conventional Commit message, and pre-push gate status (<=5 lines).
- **Evidence:** Cite `git status --short`, staged file list, `trellis_scan` verdict, and test exit code.
- **Limits:** Validates local branch/commit hygiene; server-side branch protection and required PR reviews remain enforced on the Git host.
- **Next Step:** Run `/pb-review` for full Story DoD verification before opening or merging the Pull Request.

## Budget & Stop
- Max files read: 2. Max tool calls: 4. Stop immediately if `trellis_scan` flags any secret, token, or PAN in staged files.

## Verification
- Confirm header length `<=72` chars, zero staged secret findings, and passing test suite via `trellis_review` or local CLI.
