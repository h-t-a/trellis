# Reference Guide: Layered Network Triage Ladder (DNS -> TCP -> TLS -> HTTP)

**Parent Standard:** [docs/standards/network-standard.md](../../standards/network-standard.md)  
**Primary Skill:** `/pb-net-diagnose` (`skills/network/pb-net-diagnose/SKILL.md`)  
**Scope:** Authorized read-only diagnostic commands, failure signatures, and deep-path packet/timeout checks.

---

## 1. Read-Only Triage Ladder (Isolate the First Failing Layer)

| Layer | Linux / macOS Command | Windows PowerShell Command | Key Failure Signals |
| :--- | :--- | :--- | :--- |
| **1. DNS** | `dig +trace example.com` / `getent hosts example.com` | `Resolve-DnsName example.com -Type A` | `NXDOMAIN` (wrong name/zone), `SERVFAIL` (upstream DNS error), stale TTL pointing to retired IP |
| **2. Route / FW** | `ip route get <ip>` / `traceroute -n <ip>` | `Find-NetRoute -RemoteIPAddress <ip>` / `Test-NetConnection <ip> -TraceRoute` | Missing VPN split-tunnel route, egress firewall drop, asymmetric NAT |
| **3. TCP** | `nc -zv -w 3 <host> <port>` | `Test-NetConnection <host> -Port <port>` | `ECONNREFUSED` (nothing listening / local reject) vs `ETIMEDOUT` (firewall drop / blackhole) |
| **4. TLS** | `openssl s_client -connect <host>:<port> -servername <host> </dev/null` | `[System.Net.Sockets.TcpClient]` + `SslStream` or `curl.exe -vI https://<host>` | Expired cert, missing SAN/SNI mismatch, untrusted internal CA, TLS `< 1.2` rejection |
| **5. HTTP** | `curl -sS -o /dev/null -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} code=%{http_code}\n" https://<host>/healthz` | `curl.exe -sS -o NUL -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} code=%{http_code}\n" https://<host>/healthz` | `502` (upstream crash/refused), `503` (overload/pool exhausted), `504` (proxy upstream timeout) |

## 2. Deep-Path Intermittent Reset & Timeout Patterns

1. **Keep-Alive Idle-Timeout Race:** Downstream server closes an idle TCP connection (`KeepAliveTimeout` = 5s) just as an upstream proxy/client reuses it (`pool_idle_timeout` = 60s), yielding sporadic `502 Bad Gateway` or `ECONNRESET`. **Fix:** Set client/proxy idle keep-alive strictly *lower* than upstream server idle timeout.
2. **MTU / PMTUD Blackhole:** Small requests succeed (`/healthz`), large TLS handshakes or POST bodies hang. **Check:** `ping -M do -s 1472 <host>` (Linux) or `ping -f -l 1472 <host>` (Windows) stepping down payload size to locate VPN/tunnel MTU ceiling.
3. **Conntrack / Ephemeral Port Exhaustion:** Burst traffic spikes cause `Cannot assign requested address` or dropped SYNs while CPU is low. **Check:** `ss -s` (Linux) or `Get-NetTCPConnection | Group-Object State` (Windows) and verify persistent HTTP keep-alive connection pooling.
