---
name: pb-net-review
description: Use when auditing open ports, firewall rules, TLS ciphers, and reverse proxy timeouts for default-deny hygiene. Not for live connection triage.
metadata: {pack: network, tier: 2, quota_class: M, standards: [network-standard, security-baseline]}
---

# Skill: `/pb-net-review` — Port, Firewall & Reverse Proxy Audit

**Canonical Standards:**
- [docs/standards/network-standard.md](../../../docs/standards/network-standard.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)

## Gate
- Mandatory Tier 2 human approval before changing firewall rules, TLS configs, or bind addresses (`Tier 3` for live prod cutovers).

## Fast Path
1. Inspect listening sockets and bind addresses (`127.0.0.1` loopback vs. `0.0.0.0` wildcard exposure).
2. Audit firewall/security-group rules against default-deny; flag open management ports (`WinRM`, `SSH`, `RDP`, DBs).
3. Verify TLS 1.2+ (prefer TLS 1.3), AEAD cipher suites, valid SAN certs, and disabled legacy SSL/TLS versions.
4. Check reverse proxy timeouts (`connect`, `read`, `send`, `keepalive`) and trusted proxy `X-Forwarded-For` allowlists.
5. Verify Host/Origin header allowlisting to prevent DNS rebinding and request smuggling.

## Deep Path
- For IaC (Terraform/Bicep/K8s NetworkPolicy), audit egress rules, NAT gateways, and cross-VPC peering exposure.

## Output Contract
- **Answer:** Prioritized exposure table (`Listener/Rule | Risk | Policy Violated | Hardened Config`).
- **Evidence:** Cite exact config file lines, IaC resources, proxy directives, or socket inspection outputs.
- **Limits:** Static config/host audit only; cloud edge WAF and external perimeter scans require separate verification.
- **Next Step:** Apply hardened rules via human-approved `/pb-plan` or validate architecture with `/pb-net-design`.

## Budget & Stop
- Max files read: 5. Max tool calls: 8. Never disable active firewalls or commit private keys/internal IPs.

## Verification
- Validate config syntax (`nginx -t`, `terraform validate`) and confirm restricted ports are unreachable from untrusted interfaces.
