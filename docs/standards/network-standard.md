# Network Engineering & Triage Standard

**Status:** Canonical Trellis Standard v1.0  
**Source:** Canonical Trellis engineering standard (`docs/standards/network-standard.md`)

---

## 1. Layered Network Diagnostic Ladder

Troubleshoot connectivity, timeout, and latency incidents systematically from the bottom layer upward using **read-only** diagnostic probes against authorized targets only:

1. **Layer 1 — DNS Resolution:** Verify A/AAAA/CNAME records, resolver latency, TTL staleness, and split-horizon DNS (`dig`, `nslookup`, `Resolve-DnsName`).
2. **Layer 2 — Routing & Firewall Path:** Confirm local routing table, gateway reachability, security group / firewall rules, and MTU path limits (`ip route`, `tracert`/`traceroute`).
3. **Layer 3 — TCP Handshake:** Verify port reachability, SYN/SYN-ACK RTT, `ECONNREFUSED` vs. `ETIMEDOUT` (drop), and ephemeral port exhaustion (`nc -zv`, `Test-NetConnection`, `ss -tulpn`).
4. **Layer 4 — TLS Negotiation:** Inspect negotiated TLS version (1.3 / 1.2), certificate chain validity, SAN/SNI hostname match, and expiry (`openssl s_client -connect host:443 -servername host`).
5. **Layer 5 — HTTP & Reverse Proxy Layer:** Inspect status codes (`502`/`503`/`504`), proxy upstream timeouts, redirect loops, CORS/Origin checks, and `curl -w` timing breakdown (`time_namelookup`, `time_connect`, `time_appconnect`, `time_starttransfer`).
6. **Layer 6 — Application Latency:** Once transport layers are proven clean, isolate application processing, thread-pool queueing, or database lock contention.

---

## 2. Default-Deny Port Exposure & Firewall Hygiene

1. **Loopback-First Binding:**
   - Local services, admin interfaces, and MCP servers must bind to `127.0.0.1` / `::1` by default. Non-loopback bindings (`0.0.0.0`) require explicit TLS termination and host-header allowlisting.
2. **Default-Deny Ingress & Least-Open Rules:**
   - Firewalls and security groups must drop all inbound traffic by default and permit only explicit `(source CIDR, protocol, destination port)` tuples.
   - Never expose management or data-plane ports (`WinRM 5985/5986`, `SSH 22`, `RDP 3389`, `PostgreSQL 5432`, `Redis 6379`) to `0.0.0.0/0` or `Any`.
3. **Reverse Proxy & TLS Hardening:**
   - Enforce TLS 1.2+ (prefer TLS 1.3) with modern AEAD cipher suites (ECDHE + AES-GCM / ChaCha20-Poly1305); disable SSLv3, TLS 1.0/1.1, and weak CBC/RC4 ciphers.
   - Configure explicit reverse proxy timeouts (`proxy_connect_timeout`, `proxy_read_timeout`, `proxy_send_timeout`, `keepalive_timeout`) and trust `X-Forwarded-For` exclusively from explicitly listed proxy IPs.

---

## 3. Resilient Network Architecture & Zone Design

1. **Zone Segmentation & CIDR Planning:**
   - Separate workloads into distinct network tiers: Public Edge/DMZ (load balancers/WAF), Private Application Subnets, and Isolated Data Subnets (no direct internet egress).
   - Plan non-overlapping RFC 1918 CIDR blocks (e.g., `10.0.0.0/16` split by environment and availability zone) with headroom for horizontal autoscaling.
2. **Connection Pooling & HTTP Keep-Alive:**
   - Reuse persistent TCP/TLS connections via bounded HTTP keep-alive pools; ensure client idle timeout is strictly shorter than upstream load-balancer/server idle timeout to avoid stale-socket `502` races.
3. **Retries with Exponential Backoff, Jitter & Circuit Breakers:**
   - Retry only idempotent operations (or requests carrying explicit idempotency keys) on transient errors (`429`, `502`, `503`, `504`, connect timeout).
   - Apply capped exponential backoff with full **Jitter** (`sleep = random(0, min(cap, base * 2^attempt))`) to prevent thundering herds.
   - Protect downstream dependencies with a **Circuit Breaker** (failure-rate / consecutive-error open threshold, half-open probe window, and bounded fallback) aligned with [performance-sla.md](./performance-sla.md).
