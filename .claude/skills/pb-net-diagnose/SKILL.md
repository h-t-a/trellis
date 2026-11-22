---
name: pb-net-diagnose
description: Use when troubleshooting DNS, TCP handshake, TLS negotiation, or HTTP timeout failures with read-only probes. Not for firewall audits or subnet design.
metadata: {pack: network, tier: 1, quota_class: S, standards: [network-standard, rca-playbook]}
---

# Skill: `/pb-net-diagnose` — Layered Network Triage Ladder

**Canonical Standards:**
- [docs/standards/network-standard.md](../../../docs/standards/network-standard.md)
- [docs/standards/rca-playbook.md](../../../docs/standards/rca-playbook.md)

## Gate
- Tier 1 read-only diagnostics on authorized targets only. Never run port sweeps, stress floods, or probes against unauthorized hosts.

## Fast Path
1. **DNS:** Check resolution & TTL (`dig`/`Resolve-DnsName`); distinguish NXDOMAIN, SERVFAIL, and stale cache.
2. **Routing & Firewall:** Verify route path and local firewall drops (`ip route`, `traceroute`).
3. **TCP:** Test 3-way handshake (`nc -zv`/`Test-NetConnection`); separate `ECONNREFUSED` from `ETIMEDOUT`.
4. **TLS:** Inspect protocol version, SAN/SNI match, and cert chain (`openssl s_client -servername`).
5. **HTTP & App:** Capture `curl -w` timing breakdown (`namelookup`, `connect`, `appconnect`, `starttransfer`) and status (`502`/`503`/`504`).

## Deep Path
- For intermittent packet loss, MTU blackholes, or keep-alive idle races, consult [docs/references/tcp-triage-ladder/README.md](../../../docs/references/tcp-triage-ladder/README.md).

## Output Contract
- **Answer:** Failing layer on the DNS -> TCP -> TLS -> HTTP ladder and root-cause hypothesis.
- **Evidence:** Cite exact read-only command outputs, status codes, cert dates, and timing metrics (PII/token redacted).
- **Limits:** Client-side visibility only; upstream WAF, ISP, or private peer firewall logs require operator access.
- **Next Step:** Hand off verified code/config fixes to `/pb-rca` or firewall review to `/pb-net-review`.

## Budget & Stop
- Max files read: 3. Max tool calls: 6. Stop after isolating the first failing layer; do not modify production network rules.

## Verification
- Confirm the failing probe reproduces the error cleanly and passes after remediation without altering unrelated routes.
