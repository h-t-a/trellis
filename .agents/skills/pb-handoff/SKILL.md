---
name: pb-handoff
description: Use when saving a compact session state summary before context resets. Not for permanent project architecture documentation.
metadata: {pack: core, tier: 1, quota_class: S, standards: [quota-efficiency]}
---

# Skill: `/pb-handoff` — Compact Session State Handoff

**Canonical Standard:** [quota-efficiency.md](../../../docs/standards/quota-efficiency.md)

## Gate
- Tier 1 read/write to local scratch only. Never include `.env` contents, raw API tokens, PANs, or unredacted customer PII in handoff packets.

## Fast Path
1. Prefer IDE `/compact` when continuing the same Class M task in-session; use `/pb-handoff` (via `trellis_handoff`) when switching sessions or closing a Class L sub-task.
2. Generate a strictly `<=25`-line handoff packet with 5 sections: Objective & `SPEC`/`[REQ-NNN-XX]`, Completed & Verified, Key Decisions & Constraints, Next Immediate Steps (max 3), and Exact Relative Files to `@`-mention.
3. Save to `.agents/scratch/handoff-latest.md` (or output inline when requested) for minimal-token session resume.

## Deep Path
- For multi-day Class L epics across multiple contributors, link the approved Implementation Plan and open PR commits without copying full diffs.

## Output Contract
- **Answer:** Compact `<=25`-line handoff packet ready to attach in the next session (<=5 lines summary if saved to file).
- **Evidence:** Cite commit SHAs, verified test counts, and exact workspace-relative file paths.
- **Limits:** Captures ephemeral working state only; lasting architectural decisions must live in `docs/decisions/` or `CHANGELOG.md`.
- **Next Step:** Attach `@.agents/scratch/handoff-latest.md` at the start of the next session and resume Step 1.

## Budget & Stop
- Max files read: 2. Max tool calls: 3. Stop once the packet is `<=25` lines; do not re-read unchanged repository files.

## Verification
- Confirm handoff line count is compact, contains zero secrets/tokens, and lists concrete next commands/files.
