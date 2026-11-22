---
name: pb-db-sqli-defense
description: Use when detecting SQL concatenation sinks, applying parameterized queries, and authoring benign tests. Not for ERD generation or migration plans.
metadata: {pack: data, tier: 2, quota_class: M, standards: [database-standard, security-baseline, testing-standard]}
---

# Skill: `/pb-db-sqli-defense` — SQL Injection Defense & Parameterization

**Canonical Standards:**
- [docs/standards/database-standard.md](../../../docs/standards/database-standard.md)
- [docs/standards/security-baseline.md](../../../docs/standards/security-baseline.md)
- [docs/standards/testing-standard.md](../../../docs/standards/testing-standard.md)

## Gate
- Mandatory Tier 2 gate. Prohibit writing weaponized exploit payloads; author only benign verification tests.

## Fast Path
1. Identify raw SQL sinks: f-strings, `%`, `.format()`, string concatenation, or `raw()` ORM queries.
2. Refactor value expressions to driver parameterized statements (`?`, `$1`, `:param`).
3. For dynamic identifiers (`ORDER BY`, table names), enforce a strict compile-time allowlist dictionary.
4. Author a benign negative unit test demonstrating that meta-characters (`'`, `"`, `;`, `--`) are safely escaped.
5. Verify zero test regressions across the database test suite.

## Deep Path
- For dynamic filtering, `ORDER BY` allowlists, or `IN`/`LIKE` patterns, consult [docs/references/db-sqli-patterns/README.md](../../../docs/references/db-sqli-patterns/README.md).

## Output Contract
- **Answer:** Secure parameterized replacement code and identifier allowlist.
- **Evidence:** Cite exact file path, vulnerable line number, and AST concatenation sink.
- **Limits:** Note ORM limitations, batch query constraints, or dialect-specific placeholder syntaxes.
- **Next Step:** Run `/pb-review` to confirm DoD and test integrity before merge.

## Budget & Stop
- Max files read: 4. Max tool calls: 6. Stop and request human approval before modifying data layer code.

## Verification
- Run parameterized query with benign payload `"test' OR '1'='1"`; assert value matches literal string, not boolean true.
