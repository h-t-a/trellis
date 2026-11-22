---
name: pb-route
description: Use when selecting licensed cloud vs on-prem AI models based on data tier. Not for choosing software runtime dependencies.
metadata: {pack: core, tier: 1, quota_class: S, standards: [ai-boundary, data-classification]}
---

# Skill: `/pb-route` — Policy-Driven Multi-AI Model Router

**Canonical Standards:** [ai-boundary.md](../../../docs/standards/ai-boundary.md) | [data-classification.md](../../../docs/standards/data-classification.md) | [ai-bom.json](../../../docs/standards/ai-bom.json)

## Gate
- Tier 1 read-only routing; Tier 3 hard block against routing `Confidential` or `Restricted` data (or `Tier >= 3`) to external cloud APIs or non-commercial models.

## Fast Path
1. Determine `task_type` (`coding`, `review`, `research`, `classify`, `general`), `data_classification` (`Public`, `Internal`, `Confidential`, `Restricted`), and `tier` (`1`–`3`).
2. Call `trellis_route_model` (pass `emit_litellm_config: true` when generating LiteLLM gateway config).
3. Verify residency enforcement: `Restricted`/`Confidential`/`Tier >= 3` -> strict on-prem (`ollama-on-prem` / `vllm-on-prem`); `Internal` -> non-search cloud (`anthropic/*`, `openai/*`, `gemini/*`, `xai/*`, `mistral/*`) excluding `perplexity/*`; `Public` -> full vetted commercial catalog including `perplexity/agent-api-*`.

## Deep Path
- When onboarding a new vendor model, verify `commercial_use: true`, `source_url`, `verified_by`, `last_verified`, and `deprecation` in `docs/standards/ai-bom.json` via `trellis_doctor`.

## Output Contract
- **Answer:** Selected primary model, fallback chain, and cloud-allowed boolean (<=5 lines).
- **Evidence:** Cite `trellis_route_model` output, data tier rule applied, and `ai-bom.json` license/provenance entry.
- **Limits:** Enforces policy routing from `ai-bom.json`; runtime API key availability and provider quotas depend on operator setup.
- **Next Step:** Execute the task on the routed model, or compare multiple routed providers via `/pb-synthesize`.

## Budget & Stop
- Max files read: 2. Max tool calls: 4. Stop immediately if `data_classification` is unclassified; run `/pb-data-classification` first.

## Verification
- Confirm selected model is active (`deprecation` not expired), `commercial_use: true`, and LiteLLM config maps `vllm-on-prem` to `openai/` and `ollama-on-prem` to `ollama/`.
