# AI Boundary Standard: What AI Should and Should Not Do

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/ai-boundary.md`)  
**Domain Context:** Enterprise banking, regulated financial, and high-reliability systems.

> [!IMPORTANT]
> **Enforcement Principle:** *A rule is a request; a hook is a guarantee.*  
> Any restriction in Tier 3 that must never happen must be enforced via cryptographic gates (`ssh-keygen -Y`), tool permissions (`.claude/settings.json`, `/permissions`), `.gitignore` rules, and lifecycle hooks—not only stated in prose.

---

## 1. Three-Tier Autonomy Model

### Tier 1: AI May Act Autonomously
Tasks with low blast radius where existing tests or human review at PR time provide sufficient control:
- Boilerplate code generation
- Code explanation and architecture walkthroughs
- Documentation drafts and README/comment updates
- Lint and formatting fixes
- Unit-test drafts (subject to human review of assertions per [testing-standard.md](./testing-standard.md))
- Refactors that are fully covered by existing passing tests

### Tier 2: AI Drafts, Human Must Approve
Tasks that change system behavior, contracts, security posture, or infrastructure. AI may propose an Implementation Plan and draft changes, but **explicit human review and approval are mandatory**:
- Feature code and business logic
- API contract changes
- Database schema definitions and migration scripts ([database-standard.md](./database-standard.md))
- Dependency upgrades
- CI/CD pipeline configuration changes
- Authentication, authorization, and input-validation code ([threat-modeling-guide.md](./threat-modeling-guide.md))
- Test strategy changes and defensive security tests

### Tier 3: Human-Only (AI Excluded or Strictly Human-Authorized)
High-risk actions where AI agents must **never** act autonomously, self-authorize, or ingest sensitive data:
- **Production credentials and secrets** (never read, generate, or store real secrets in prompts, rules, or configs)
- **Real customer or production data** in prompts, context files, or MCP connections
- **Production deployments** and direct production data modifications
- **Sign-off on financial or ledger correctness** (e.g., balance updates, settlement logic, fee calculations)
- **Security exceptions, compliance attestations, and public repository visibility changes**
- **Authorized Reverse Engineering & Unauthorized Security Testing:** Reverse engineering requires an out-of-band human-signed Ed25519 authorization record (`trellis-mcp --re-approve`, verified against `docs/re/allowed_signers` per [re-policy.md](./re-policy.md)); AI agents must never self-author RE approvals, crack DRM/licenses, generate weaponized exploits, or test unauthorized systems ([threat-modeling-guide.md](./threat-modeling-guide.md)).
- **Removing, skipping, or weakening tests** to make a failing build turn green

---

## 2. Supporting Governance Controls & Evidence (`[REQ-TRL-07]`, `[REQ-TRL-11]`, `[REQ-TRL-46]`)

1. **Data Classification Levels:** Governed by [data-classification.md](./data-classification.md) (`Public`, `Internal`, `Confidential`, `Restricted`) and enforced by `trellis_classify` (`[REQ-P2-03]`) and `trellis_route_model` (`[REQ-TRL-11]`, forcing on-prem execution on `Confidential` / `Restricted` data).
2. **Approved MCP Servers & AI-BOM:** Registry defined in [approved-mcp-servers.json](./approved-mcp-servers.json) and [ai-bom.json](./ai-bom.json); enforced by `trellis_mcp_registry` (`[REQ-P2-04]`) and per-key `scopes` (`[REQ-TRL-03]`).
3. **Approval Authority for Exceptions:** Tier 2 exceptions require explicit named human approval recorded in the pipeline state (`trellis_pipeline`, `[REQ-TRL-12]`) and PR walkthrough. Tier 3 reverse engineering requires an asymmetric Ed25519 signature via `trellis-mcp --re-approve` (`[REQ-TRL-46]`).
4. **Audit Trail of AI Usage:** All `/mcp` tool calls, Tier 3 RE gate verdicts, and HTTP admin events are recorded in `.trellis-audit.jsonl` via `TrellisAuditLogger` (`[REQ-TRL-02]`) with raw tokens/PANs redacted and payload hashes retained for compliance audit.
