---
name: pb-synthesize
description: Use when comparing multi-model outputs to detect consensus and divergence. Not for single-model code generation or review.
metadata: {pack: core, tier: 1, quota_class: S, standards: [ai-boundary, definition-of-done]}
---

# Skill: `/pb-synthesize` — Multi-AI Consensus & Divergence Matrix

**Canonical Standards:** [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [definition-of-done.md](../../../docs/standards/definition-of-done.md)

## Gate
- Tier 1 read-only synthesis. Never collapse conflicting model recommendations by silent majority vote; escalate security, financial, or architecture divergences to a human reviewer.

## Fast Path
1. Collect independent structured answers (`model`, `answer`, optional `confidence` and `citations`) from distinct providers selected via `/pb-route`.
2. Call `trellis_synthesize` with `prompt` and `responses` to produce explicit **Agreements**, **Divergences**, confidence spread, and cited evidence.
3. Highlight every unresolved conflict for the named human decision-maker (resolved via `git config user.name` or active user).

## Deep Path
- For Class L architecture trade-offs or Tier 2 security reviews, pair each divergent claim with an empirical verification probe or ADR record in `docs/decisions/`.

## Output Contract
- **Answer:** Consensus summary and explicit list of unresolved model divergences requiring human judgment (<=5 lines).
- **Evidence:** Cite contributing model IDs, confidence scores, agreement/divergence matrix, and supporting citations.
- **Limits:** Synthesis quality depends on independence of input model responses; unanimous models can still share blind spots without empirical checks.
- **Next Step:** Present high-divergence trade-offs to the human reviewer or document the chosen decision in `/pb-doc` (ADR).

## Budget & Stop
- Max files read: 3. Max tool calls: 5. Stop and escalate to the human reviewer whenever models disagree on security or ledger logic.

## Verification
- Confirm all participating models are listed explicitly, zero disagreements were hidden, and cited evidence is verified.
