# Security Baseline

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/security-baseline.md`)  
**Related:** [Trellis Threat Model](./trellis-threat-model.md), [Threat Modeling Guide](./threat-modeling-guide.md), [AI Boundary](./ai-boundary.md), [RE Policy](./re-policy.md)

---

## 1. Mandatory Security Controls

Every repository and developer workstation adopting this playbook must enforce the following seven baseline controls:

1. **Zero Secrets in AI Context or Config Files:**
   - Never place secrets, API keys, tokens, or credentials in `CLAUDE.md`, `GEMINI.md`, `.claude/rules/`, `.agents/rules/`, skills, commands, or `.mcp.json`.
   - Commit `.env.example` with safe placeholder values only; keep real `.env` files strictly gitignored.
2. **Gitignore Local AI Overrides:**
   - Always gitignore `CLAUDE.local.md`, `settings.local.json`, and `.claude/settings.local.json` so machine-local experiments or personal notes are never committed.
3. **Pre-Commit Secret Detection Hook:**
   - Run automated secret scanning (`.claude/hooks/secret-scan.sh` or pre-commit equivalent) to block accidental commits of tokens, private keys, or credentials.
4. **Minimum-Permission MCP Scope:**
   - Configure MCP servers (`.mcp.json`) with least privilege.
   - Use **read-only database access** (`DB_READONLY=true` / read-only DB role) wherever possible.
   - Never connect MCP servers to production databases or real customer data (Tier 3 in [ai-boundary.md](./ai-boundary.md)).
5. **Pre-Configure Tool Permissions and Browser Allowlist/Denylist:**
   - Before first use on a real project, explicitly configure tool permissions (`/permissions` in Antigravity IDE, `.claude/settings.json` in Claude Code) and browser allowlist/denylist rules (using a separate Chrome profile in Antigravity).
6. **Block Unsafe Shell Operations via Hooks:**
   - Remember the core principle: **a rule is a request; a hook is a guarantee.**
   - Use pre-execution command validation hooks (`.claude/hooks/validate-bash.sh`) to block destructive or unsafe shell commands (e.g., recursive deletions, force pushes, or outbound data exfiltration).
7. **Dedicated Security Review & Auditor Subagent:**
   - Maintain a read-only `security-auditor` subagent (`.claude/agents/security-auditor.md`) and `/pb-sec-review` (`/pb-security-audit`) skill to review authentication, authorization, input validation, dependency changes, and AI boundary compliance prior to merge.

---

## 2. Runtime Hardening, Signing, Scanning & Browser Controls (`[REQ-TRL-01]..[REQ-TRL-53]`)

1. **HTTP / MCP Transport, Host & Auth Hardening:** Default local server bind is `127.0.0.1` (non-loopback requires TLS unless `--insecure-http` is explicitly passed), `Host` and `Origin` allowlists fail closed across `/mcp`, `/admin/*`, `/bundle.json`, `/metrics`, and `/install.sh`, `X-Forwarded-For`/`X-Forwarded-Proto` honor only `trusted_proxies`, and repeated authentication failures (including `/admin/session`) trigger temporary `429` lockout.
2. **Supply-Chain Signing & Tier 3 Gates:** Bundles and hot-deploys support asymmetric Ed25519 verification (`ssh-keygen -Y verify` with `allowed_signers`) alongside backward-compatible HMAC-SHA256, client-side pinned SHA-256 manifests, and pre-write unified diff confirmation. Tier 3 reverse engineering requires out-of-band human Ed25519 sign-off via `trellis-mcp --re-approve` ([re-policy.md](./re-policy.md)).
3. **SAST, Secret & Redaction Scanning Baseline:** `.claude/hooks/secret-scan.sh`, `.claude/hooks/validate-bash.sh`, and `.claude/settings.json` enforce local secret/exfiltration denials (`[REQ-TRL-07]`). `trellis_scan` / `trellis_rca` / `trellis_classify` run Luhn PAN, JWT, Myanmar NRC, regional phone, and IBAN checks (`[REQ-TRL-05]`).
4. **Banking Archetype Permission Baseline & Browser Controls:** Standard deny rules forbid reading `.env*`, `.trellis_keys.json`, `~/.ssh/*`, `~/.aws/*` and outbound exfiltration (`scp`, `nc`, `curl -d`, `wget --post`). Browser automation must use an isolated profile restricted to approved localhost and corporate documentation/issue-tracker domains; raw banking/core-ledger origins are denied (`Tier 3`).
