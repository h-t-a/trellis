# Reference Guide: SQL Injection Defense & Safe Dynamic Query Patterns

**Parent Standard:** [docs/standards/database-standard.md](../../standards/database-standard.md)  
**Primary Skill:** `/pb-db-sqli-defense` (`skills/data/pb-db-sqli-defense/SKILL.md`)  
**Scope:** On-demand Class L reference for safe query parameterization, dynamic identifier allowlisting, ORM escape hatches, and benign negative test verification.

---

## 1. Dangerous Sinks to Eliminate

| Language / Driver | Vulnerable Sink Pattern | Safe Parameterized Replacement |
| :--- | :--- | :--- |
| **Python (`sqlite3` / `psycopg`)** | `cur.execute(f"SELECT * FROM users WHERE email = '{email}'")` | `cur.execute("SELECT * FROM users WHERE email = %s", (email,))` (or `?` in `sqlite3`) |
| **Python (SQLAlchemy)** | `text(f"SELECT * FROM orders ORDER BY {col}")` | `select(Order).order_by(ALLOWED_SORT_COLS[col])` |
| **TypeScript (`pg` / Knex)** | ``pool.query(`SELECT * FROM accounts WHERE id = '${id}'`)`` | `pool.query("SELECT * FROM accounts WHERE id = $1", [id])` |
| **Java (JDBC / JPA)** | `"SELECT u FROM User u WHERE u.name = '" + name + "'"` | `PreparedStatement` `?` or JPA `:name` named parameters |
| **C# (ADO.NET / EF Core)** | `FromSqlRaw("SELECT * FROM Ledger WHERE Ref = '" + r + "'")` | `FromSqlInterpolated($"SELECT * FROM Ledger WHERE Ref = {r}")` |

## 2. Dynamic Identifiers (`ORDER BY`, Column & Table Names)

Drivers cannot bind SQL keywords or column identifiers as parameters. Enforce a compile-time allowlist map rather than regex blacklists:

```python
ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "amount": "amount",
    "status": "status",
}
ALLOWED_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}

col = ALLOWED_SORT_COLUMNS.get(user_sort)
direction = ALLOWED_DIRECTIONS.get(user_dir.lower())
if not col or not direction:
    raise ValueError("Unsupported sort parameter")
sql = f"SELECT id, amount, status FROM ledger_entries WHERE account_id = %s ORDER BY {col} {direction}"
```

## 3. Dynamic `IN (...)` Lists & `LIKE` Wildcards

- **`IN` clauses:** Use Postgres `= ANY(%s)` with an array parameter, or generate exact placeholder counts `",".join(["?"] * len(ids))` after validating `ids` is non-empty and passing `tuple(ids)` as bind arguments.
- **`LIKE` patterns:** Escape `%`, `_`, and `\` in user input and pass the wrapped pattern as a bound parameter (`WHERE name LIKE ? ESCAPE '\'`).

## 4. Benign Negative Test Pattern (Zero-Weaponization)

- Pass a benign meta-character string such as `"test' OR '1'='1"` into the query function backed by an isolated in-memory or test-container database.
- Assert the query treats the input strictly as a literal value (returning `0` rows unless a literal record with that exact name exists) and does not raise a syntax error or return unrelated rows.
