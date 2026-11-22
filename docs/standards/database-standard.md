# Database Engineering Standard

**Status:** Canonical Trellis Standard v1.0  
**Source:** Canonical Trellis engineering standard (`docs/standards/database-standard.md`)

---

## 1. SQL Injection Defense & Parameterized Queries

Every codebase in the repository must adhere strictly to these non-negotiable database security controls:

1. **Zero Raw Interpolation / Concatenation in SQL:**
   - Absolute prohibition on string concatenation, f-strings, `%` formatting, `.format()`, or string templating inside SQL query construction across all languages (Python, Java, TypeScript/Node, Go, C#).
   - Dynamic user-supplied values must never be directly placed in SQL text.
2. **Mandatory Parameterized Queries:**
   - Use driver/ORM parameterized placeholders (`?`, `$1`, `:param`) for all values in `WHERE`, `VALUES`, `SET`, and `HAVING` clauses.
   - Example (Python): `cursor.execute("SELECT id FROM users WHERE email = %s", (email,))` (using driver tuple parameters, not string `%`).
3. **Allowlists for Dynamic Identifiers and Clauses:**
   - Structural SQL tokens (table names, column names in `ORDER BY`, sort directions `ASC`/`DESC`) cannot be parameterized in SQL standard drivers.
   - You MUST enforce a strict compile-time allowlist or dictionary mapping for dynamic identifiers:
     ```python
     SORT_FIELDS = {"created": "created_at", "name": "user_name"}
     safe_sort = SORT_FIELDS.get(user_sort, "created_at")
     ```
   - Reject unlisted identifiers with a fail-closed exception; never fall back to raw input.
4. **Least-Privilege Database Accounts:**
   - Runtime application users must only hold `SELECT`, `INSERT`, `UPDATE`, `DELETE` grants.
   - DDL privileges (`CREATE`, `ALTER`, `DROP`) must be restricted to dedicated migration pipelines.

---

## 2. Indexing Guidelines & Query Plan Analysis

1. **Leftmost Prefix Rule for Composite Indexes:**
   - A multi-column index on `(a, b, c)` only accelerates filters that query `a`, `(a, b)`, or `(a, b, c)`. It does NOT accelerate queries filtering only on `b` or `c`.
   - Place high-cardinality equality columns first, followed by range or sort columns.
2. **Covering Indexes for High-Frequency Reads:**
   - Use covering index clauses (e.g., PostgreSQL `INCLUDE (col_x, col_y)`) to satisfy index-only scans and avoid table heap round-trips for high-throughput lookup queries.
3. **Execution Plan Inspection (`EXPLAIN (ANALYZE, BUFFERS)`):**
   - Profile slow queries using `EXPLAIN (ANALYZE, BUFFERS)` in non-production environments.
   - Flag and remediate full table scans (`Seq Scan`) on large tables, nested loop joins on unindexed foreign keys, and buffer read spikes.
4. **ORM N+1 Query Prevention:**
   - Enforce eager loading / fetch joins (`joinedload`, `select_related`, `prefetch_related`) on 1-to-many and many-to-many associations.

---

## 3. Connection Pooling & Resource Governance

1. **Pool Sizing Formula:**
   - Size application connection pools conservatively: $\text{Pool Size} \approx (\text{CPU Cores} \times 2) + \text{Disk Spindle/IO Factor}$.
   - Oversized pools cause connection churn, context-switching overhead, and database memory starvation.
2. **Mandatory Timeout Configuration:**
   - `connect_timeout`: $\le 3000\text{ms}$
   - `statement_timeout`: $\le 5000\text{ms}$ for web requests, $\le 30000\text{ms}$ for batch jobs.
   - `idle_in_transaction_session_timeout`: $\le 10000\text{ms}$ to prevent abandoned locks.
3. **Transaction Scope:**
   - Keep database transactions as short as possible. Never perform network I/O, external HTTP calls, or slow file operations while holding an open database transaction lock.

---

## 4. Expand/Contract Zero-Downtime Migration Patterns

All schema modifications on production databases must execute without downtime using the 3-phase Expand/Contract pattern:

1. **Phase 1 (Expand):**
   - Add new columns as `NULLABLE` or with safe default values.
   - Add new tables or non-blocking indexes (e.g. `CREATE INDEX CONCURRENTLY` in PostgreSQL).
   - Old and new versions of application code can both run safely against this schema.
2. **Phase 2 (Dual-Write & Backfill):**
   - Application writes to both old and new columns.
   - Run a batched, background backfill script to populate historical rows in chunks (avoiding table locks).
3. **Phase 3 (Contract):**
   - Application switches all reads and writes to the new column.
   - Drop the deprecated old column, obsolete triggers, or temporary backfill tables in a subsequent release.
   - Every migration script must provide an accompanying, tested rollback DDL script.
4. **Non-Production Data Masking:**
   - Real customer data, PII, PANs, or authentication secrets must never be copied to development or staging environments (`Tier 3` boundary in `ai-boundary.md`). Use synthetic or masked fixtures.
