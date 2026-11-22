# Performance Testing & SLA Standard

**Status:** Canonical Trellis Standard v1.0  
**Approved By:** Htay Than Aung (`2026-11-22`)  
**Source:** Canonical Trellis engineering standard (`docs/standards/performance-sla.md`)

---

## 1. Clarifying Throughput Units Before Sizing

> [!WARNING]
> **Mandatory Pre-Sizing Verification — Never Treat Ambiguous Stakeholder Numbers as Finalized SLA**  
> When stakeholders provide raw load numbers (for example, `10,000` for a high-volume API or `1,000+` for a web portal), never assume the unit without written confirmation.
>
> **Required Action Before Finalizing Architecture or Test Design:**  
> Confirm explicitly with stakeholders whether target numbers mean:
> 1. **TPS** (completed business transactions per second),
> 2. **Concurrent users** (simultaneous active sessions / VUs), or
> 3. **Daily transaction volume** (total transactions per day, with peak-hour burst multiplier).
>
> Each interpretation changes system architecture, infrastructure sizing, and load-test design completely.

---

## 2. Core Performance Terminology

| Term | Definition | Notes |
| :--- | :--- | :--- |
| **TPS** (Transactions Per Second) | Completed end-to-end business transactions per second. | Example: a complete `Login -> Balance -> Transfer -> Confirm` flow counts as 1 business transaction. |
| **QPS** (Queries Per Second) | Queries per second hitting the database or search layer. | One business transaction (1 TPS) typically generates multiple database queries (several QPS). |
| **RPS / HPS** (Requests or Hits Per Second) | Raw HTTP requests or hits per second reaching the web/API tier. | One user action or transaction often triggers multiple HTTP requests. |
| **VUs** (Virtual Users) | Concurrent simulated users executed by the load-testing tool. | Connected to throughput via Little's Law (see Section 3). |
| **Response Time Percentiles (`p50`, `p95`, `p99`)** | The latency below which 50%, 95%, or 99% of requests complete. | **Always report percentiles, not only averages.** Averages hide slow tail requests that hurt real users. |
| **Error Rate** | Percentage of failed or timed-out requests/transactions during the test window. | Must be explicitly defined as part of the pass/fail SLA, never treated as an afterthought. |
| **SLA / SLO** | Service Level Agreement / Objective: the formal pass/fail threshold for a performance test. | Combines throughput, sustained duration, response-time percentiles, and maximum error rate. |

---

## 3. Sizing Relationship: Little's Law

Use **Little's Law** to relate concurrent Virtual Users (VUs), throughput (TPS), response time, and user think time:

$$\text{Concurrent VUs} \approx \text{TPS} \times (\text{Response Time} + \text{Think Time})$$

- **$\text{TPS}$**: Target completed transactions per second.
- **$\text{Response Time}$**: Average end-to-end transaction duration (in seconds).
- **$\text{Think Time}$**: Average pause between user actions (in seconds) in realistic user journeys.

---

## 4. SLA Specification Template & Default Enterprise Baselines

> [!NOTE]
> The rows below provide **configurable enterprise reference defaults** for services adopting Trellis. Override each project's concrete targets in [test-plan.md](../../templates/test-plan.md) with written sign-off from the service owner before running release load tests.

**Reference SLA Format:**
> *"Target TPS sustained for 30 minutes, with `p95` response time `< 500 ms` (API) / `< 2.0 s` (multi-step portal flow), `p99` `< 2.0 s` / `< 5.0 s`, and error rate `< 0.1%`."*

### Configurable Project SLA Baseline Table

| Service Archetype | Target Throughput Unit (Confirm Before Sizing) | Sustained Hold Duration | Latency `p50` | Latency `p95` | Latency `p99` | Max Error Rate | Sign-Off Owner |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Transactional Core API** | Confirmed Peak TPS (e.g., 500–10,000 TPS) | `>= 30 min` | `< 150 ms` | `< 500 ms` | `< 1,500 ms` | `< 0.1%` | Service Tech Lead |
| **Web Portal / BFF Journey** | Confirmed Concurrent VUs / TPS | `>= 30 min` | `< 500 ms` | `< 2.0 s` | `< 5.0 s` | `< 0.5%` | Product & QA Lead |
| **Local / Control-Plane Tooling (`trellis-mcp`)** | Single-node tool RPCs & HTTP admin endpoints | Continuous CI | `< 50 ms` | `< 150 ms` | `< 500 ms` | `< 0.1%` | Maintainer |

---

## 5. Acceptance Methodology, Test Types & Load Tooling

### 5.1 Ramp-Up vs. Sustained Acceptance Hold
- Merely *"ramping VUs up until the target is reached"* validates only the **ramp-up phase**, not an acceptance test.
- **Mandatory Acceptance Criteria:**
  1. Ramp up smoothly to target load without artificial thundering-herd artifacts.
  2. **Hold the target load steady for a defined duration** (`30–60 minutes`) and verify that all SLA metrics (`p50`/`p95`/`p99`, TPS, error rate, resource saturation) remain within bounds across the full hold window.
  3. In a separate **stress phase**, push beyond target load to locate the breaking point and verify graceful degradation and post-spike recovery.

### 5.2 Standard Performance Test Types
- **Load Test:** Verify system behavior under expected peak target load held for a sustained duration (`30–60 min`).
- **Stress Test:** Push load beyond target capacity (`1.5x–3x`) to identify breaking points, queue backpressure, and recovery behavior.
- **Endurance / Soak Test:** Run sustained baseline load (`4–24 hours`) to detect memory leaks, connection pool exhaustion, file descriptor leaks, or unbounded cache growth.
- **Spike Test:** Subject the system to sudden extreme bursts (`5x–10x` for `1–5 min`) to validate autoscaling, circuit breakers, and rate limiters.
- **Volume Test:** Execute target queries and batch jobs against production-scale table sizes and historical row counts to catch index degradation and plan regressions.
- **Scalability Test:** Measure horizontal/vertical throughput linearity as replica count or CPU/RAM increases (`1x -> 2x -> 4x`) to detect shared-lock or single-writer bottlenecks.
- **Capacity-Planning Test:** Project headroom against 12-month traffic growth and define concrete infrastructure scaling triggers before saturation.

### 5.3 Load Testing Tooling Comparison

| Tool | Best Fit | Scripting & Git Diffability | CI / Automation Fit | Protocol Coverage |
| :--- | :--- | :--- | :--- | :--- |
| **Grafana k6** *(Recommended Default for CI/APIs)* | Developer-owned API, HTTP/2, gRPC, WebSocket, and CI threshold gates | JavaScript/TypeScript modules (clean Git diffs, modular scenarios) | Native exit-code SLA thresholds, lightweight single Go binary | HTTP/1.1/2/3, WebSockets, gRPC, browser module |
| **Apache JMeter** | Enterprise banking protocols, legacy SOAP/JMS/JDBC/ISO-8583 gateways | XML `.jmx` plans (heavier diffs; parameterize via CSV/properties) | Headless CLI (`-n -t -l`) + HTML dashboard report generation | HTTP, JDBC, JMS, LDAP, TCP, SOAP, rich plugin ecosystem |
| **Locust** | Python-centric teams modeling complex stateful user journeys | Pure Python user classes (easy custom auth/signing logic) | Headless CLI (`--headless --csv`) + distributed master/worker | HTTP/HTTPS + arbitrary Python client libraries |

---

## 6. Mandatory Execution Checklist & Cadence

Every performance test plan and execution must satisfy these seven controls:

1. **Baseline Measurement Before Changes:** Record baseline throughput, latency percentiles, and resource usage before introducing major code or architectural changes.
2. **Production-Like Test Environment and Data Volume:** Execute performance tests against an environment whose topology, sizing ratio, and database row counts reflect production—never an empty database.
3. **Realistic Test Data and Transaction Scripts:** Model multi-step user journeys (e.g., `Login -> Balance Inquiry -> Transfer -> Confirm`) with realistic think times and varied synthetic accounts rather than hitting a single cached endpoint repeatedly.
4. **System Monitoring During Tests:** Actively capture CPU, memory, disk/DB IOPS, database connection pools, thread pools, and garbage collection (GC) metrics alongside load-generator metrics.
5. **Bottleneck Analysis and Re-Test Loop:** Document identified bottlenecks, apply targeted fixes ([complexity-and-performance.md](./complexity-and-performance.md)), and re-run the test against the baseline to verify improvement.
6. **Explicit Pass/Fail Criteria and Sign-Off Owner:** Define numeric SLA thresholds prior to test execution and assign a named sign-off owner.
7. **Execution Cadence:**
   - **Per-PR (CI):** Lightweight micro-benchmarks and latency/memory regression checks on critical hot paths (`< 60 s`).
   - **Per-Release Candidate:** Full sustained Load Test (`>= 30 min` hold) + Volume check against agreed SLA thresholds (blocking Release DoD).
   - **Nightly / Pre-Major Architecture Change:** Endurance/Soak (`>= 4 h`), Spike, and Stress tests whenever database schemas, connection pooling, caching, or core runtimes change.
