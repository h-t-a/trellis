# Reference Guide: STRIDE Threat Mitigations & Trust-Boundary Controls

**Parent Standard:** [docs/standards/threat-modeling-guide.md](../../standards/threat-modeling-guide.md)  
**Related:** [docs/standards/trellis-threat-model.md](../../standards/trellis-threat-model.md)  
**Primary Skill:** `/pb-sec-threat-model` (`skills/security/pb-sec-threat-model/SKILL.md`)

---

## 1. STRIDE-to-Control Reference Matrix

| Threat Category | Typical Failure Mode | Preventative Control | Detective Control & Verification Test |
| :--- | :--- | :--- | :--- |
| **Spoofing** | Forged identity, session fixation, spoofed `Host` / `X-Forwarded-For` | Constant-time token verification (`hmac.compare_digest`), Ed25519 signatures, strict `Host`/`Origin` allowlists, trusted-proxy IP check | Structured auth failure logs, lockout counter metrics (`429`), negative spoofed-header regression test |
| **Tampering** | Path traversal (`../`), unsigned config/bundle updates, unvalidated webhook payloads | Canonical path containment (`_is_within_root`), Ed25519/HMAC payload signing, pinned SHA-256 digests, parameterized queries | SHA-256 body hash in audit logs, tamper-rejection `403` test |
| **Repudiation** | Unattributed admin actions or privilege escalations | Append-only redacted JSONL audit trail with UTC timestamp, caller key ID/label, tool/path, status, and body SHA-256 | Audit completeness test asserting every mutation emits a log record |
| **Information Disclosure** | Secrets/PANs/PII in prompts, stack traces, or remote responses; clearance bypass | `trellis_classify`/`trellis_scan` redaction gates, server-side clearance caps, mode `0600` keystores, `<untrusted_context>` isolation | Negative test verifying `Restricted` docs never return to `member` callers |
| **Denial of Service** | Auth brute-force, unbounded rate-limit maps, giant payloads, N+1 DB queries | Per-IP lockout (`429`), rolling TTL map eviction (`max_tracked_ips`), explicit `max_body_bytes` caps, DB timeouts | Boundary test verifying oversized payloads return `413` and map size stays bounded |
| **Elevation of Privilege** | Read-only key invoking write tools; agent self-approving Tier 3 gates | Least-privilege tool `scopes` allowlist, remote write blocks (`save_to_file`/`auto_fix`), asymmetric out-of-band human signing | Negative authz tests proving `member` tokens receive `403` on admin/write calls |

## 2. Supply-Chain & AI/MCP Attack Surfaces (Class L)

1. **Tool & Prompt Poisoning:** Enforce `docs/standards/approved-mcp-servers.json`, pin CI Actions to 40-char commit SHAs, and wrap untrusted retrieved knowledge chunks in `<untrusted_context>` delimiters.
2. **Symmetric vs. Asymmetric Trust:** Prefer asymmetric Ed25519 verification (`ssh-keygen -Y verify`) where clients/servers hold only public `allowed_signers` keys and never store private signing keys.
3. **Residual Risk Sign-Off:** Record every accepted residual risk with owner name, rationale, compensating control, and review expiry date in the feature spec or ADR.
