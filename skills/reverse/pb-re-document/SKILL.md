---
name: pb-re-document
description: Use when authoring clean-room Mermaid diagrams, API signatures, and data contracts from verified RE findings. Not for copying decompiled source.
metadata: {pack: reverse, tier: 2, quota_class: M, standards: [re-policy, documentation-standard, definition-of-done]}
---

# Skill: `/pb-re-document` — Clean-Room Specification & Diagram Authoring

**Canonical Standards:**
- [docs/standards/re-policy.md](../../../docs/standards/re-policy.md)
- [docs/standards/documentation-standard.md](../../../docs/standards/documentation-standard.md)
- [docs/standards/definition-of-done.md](../../../docs/standards/definition-of-done.md)

## Gate
- Tier 2 human review required. **Clean-Room Rule:** Never copy or embed copyrighted decompiled source code into output artifacts.

## Fast Path
1. Confirm source findings come from an authorized `/pb-re-understand` evidence log (`docs/re/<target>-authorization.md`).
2. Translate verified behavior into original Mermaid `sequenceDiagram` or `stateDiagram-v2` architecture flows.
3. Author clean-room API function signatures, wire-protocol frame layouts, error codes, and typed data contracts.
4. Tag every inferred or edge-case behavior explicitly as `[VERIFY]` for integration testing.
5. Run `trellis_scan` to verify zero credentials, internal hostnames, or raw decompiled source snippets leaked.

## Deep Path
- For full legacy replacement epics, draft a traceable `docs/specs/NNN-<name>.md` specification and OpenAPI/JSON Schema contract.

## Output Contract
- **Answer:** Clean-room Mermaid sequence/state diagram, API signature table, and behavioral data contract.
- **Evidence:** Reference verified hypothesis IDs from the investigation log (without pasting copyrighted decompiled code).
- **Limits:** Document unobserved error paths, version-specific quirks, and `[VERIFY]` behavioral assumptions.
- **Next Step:** Hand off clean-room spec to `/pb-spec` or write contract tests via `/pb-test-writer`.

## Budget & Stop
- Max files read: 5. Max tool calls: 6. Pause for human legal/architect review before publishing external interoperability docs.

## Verification
- Confirm diagrams render cleanly, every contract field has explicit types/constraints, and zero decompiled code is embedded.
