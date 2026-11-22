---
name: pb-db-erd
description: Use when generating Mermaid erDiagram from SQL DDL, ORM entities, or schema exports. Not for query optimization or data migrations.
metadata: {pack: data, tier: 1, quota_class: S, standards: [database-standard, documentation-standard]}
---

# Skill: `/pb-db-erd` — Entity-Relationship Diagram Generator

**Canonical Standards:**
- [docs/standards/database-standard.md](../../../docs/standards/database-standard.md)
- [docs/standards/documentation-standard.md](../../../docs/standards/documentation-standard.md)

## Gate
- Autonomous Tier 1 Class S. Stop and request human guidance if schema contains unredacted customer PII.

## Fast Path
1. Parse DDL (`CREATE TABLE`), ORM entities (SQLAlchemy, Prisma, JPA), or JSON schema.
2. Extract entities, attributes, primary keys (`PK`), and foreign keys (`FK`).
3. Determine relationship cardinalities: `||--o{` (1-to-many), `||--||` (1-to-1), `}o--o{` (many-to-many).
4. Render syntactically valid Mermaid `erDiagram`.
5. Annotate assumptions and composite indexes.

## Deep Path
- For legacy multi-schema or Class L architectures, group entities by domain boundary (C4 container/component).

## Output Contract
- **Answer:** Syntactically valid fenced `mermaid` code block with `erDiagram`.
- **Evidence:** Cite source DDL lines, ORM class definitions, or schema migration files.
- **Limits:** Explicitly list inferred vs. declared constraints, nullable FKs, and cascade behaviors.
- **Next Step:** Suggest composite indexes or migration review via `/pb-db-review`.

## Budget & Stop
- Max files read: 3. Max tool calls: 4. Stop if entity count > 30 and recommend domain modularization.

## Verification
- Validate Mermaid diagram syntax against Mermaid CLI or renderer; verify all FK references resolve to valid PKs.
