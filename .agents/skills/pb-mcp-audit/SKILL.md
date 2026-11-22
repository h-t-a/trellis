---
name: pb-mcp-audit
description: Use when auditing .mcp.json configurations, server provenance, and tool telemetry. Not for reviewing general application code.
metadata: {pack: core, tier: 1, quota_class: S, standards: [security-baseline, quota-efficiency]}
---

# Skill: `/pb-mcp-audit` — MCP Allowlist, Provenance & Quota Audit

**Canonical Standards:** [security-baseline.md](../../../docs/standards/security-baseline.md) | [quota-efficiency.md](../../../docs/standards/quota-efficiency.md) | [approved-mcp-servers.json](../../../docs/standards/approved-mcp-servers.json) | [ai-bom.json](../../../docs/standards/ai-bom.json)

## Gate
- Tier 1 read-only audit; Tier 2 human approval before adding any new MCP server or modifying transport/scope policies. Never echo credentials from config files.

## Fast Path
1. Call `trellis_mcp_registry` to audit `.mcp.json` and `.agents/mcp_config.json` against `approved-mcp-servers.json`, least-privilege flags (`DB_READONLY=true`), and safe transports.
2. Run `trellis_verify` on critical standards to verify SHA-256 / HMAC provenance digests and `trellis_doctor` for rule/skill mirror parity.
3. Run `trellis_analytics` to inspect token usage, estimated cost, quota utilization (`OK`/`WARN`/`EXCEEDED`), and AI-BOM freshness.

## Deep Path
- For remote HTTP/TLS MCP deployments, cross-check `docs/standards/trellis-threat-model.md`, per-key `scopes`, Ed25519 bundle signing (`--allowed-signers`), and audit log redaction.

## Output Contract
- **Answer:** MCP registry pass/fail verdict, provenance integrity status, and quota utilization summary (<=5 lines).
- **Evidence:** Cite audited config paths, unapproved server IDs, SHA-256 verification status, and `.trellis_usage.json` metrics.
- **Limits:** Audits local workspace configs and local usage ledgers; remote server runtime flags require host-side inspection.
- **Next Step:** Remove unapproved servers, update `approved-mcp-servers.json` via Tier 2 approval, or run `/pb-sec-review`.

## Budget & Stop
- Max files read: 3. Max tool calls: 5. Stop immediately if an unapproved server or plaintext secret appears in `.mcp.json`.

## Verification
- Re-run `trellis_mcp_registry`, `trellis_verify`, and `trellis_doctor` and confirm zero unapproved servers and `HEALTHY` status.
