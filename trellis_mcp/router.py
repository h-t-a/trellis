"""Tier- and data-classification-driven multi-AI model router + LiteLLM config generator ([REQ-TRL-11, REQ-TRL-28, REQ-TRL-59])."""

from __future__ import annotations

import datetime
import json
import os
from pathlib import Path
from typing import Any

from trellis_mcp.tools import PACKAGE_ROOT, _err, _ok, read_bundled_text

ROUTING_TASKS: tuple[str, ...] = ("coding", "review", "research", "classify", "general")

_CATALOG_CACHE: dict[tuple[str, str, float], dict[str, Any]] = {}


def _parse_iso_date(raw: Any) -> datetime.date | None:
    if not raw:
        return None
    try:
        return datetime.date.fromisoformat(str(raw).strip()[:10])
    except ValueError:
        return None


def _task_priority(model: dict[str, Any], task: str) -> int:
    task_priorities = model.get("task_priorities")
    if isinstance(task_priorities, dict) and task in task_priorities:
        try:
            return int(task_priorities[task])
        except (TypeError, ValueError):
            pass
    try:
        return int(model.get("priority", 50))
    except (TypeError, ValueError):
        return 50


def load_aibom_catalog(
    workspace_root: Path | None = None,
    *,
    today: datetime.date | None = None,
) -> dict[str, Any]:
    """Load model catalog dynamically from docs/standards/ai-bom.json on disk or inside a .pyz archive ([REQ-TRL-28, REQ-TRL-51, REQ-TRL-59])."""
    root = (workspace_root or PACKAGE_ROOT).resolve()
    today_date = today or datetime.date.today()

    aibom_disk = root / "docs" / "standards" / "ai-bom.json"
    mtime = aibom_disk.stat().st_mtime if aibom_disk.is_file() else -1.0
    cache_key = (str(root), today_date.isoformat(), mtime)
    if cache_key in _CATALOG_CACHE:
        return _CATALOG_CACHE[cache_key]

    raw_text = read_bundled_text("docs/standards/ai-bom.json", workspace_root=workspace_root)
    if raw_text is None:
        fallback_path = PACKAGE_ROOT.parent / "docs" / "standards" / "ai-bom.json"
        if fallback_path.is_file():
            try:
                raw_text = fallback_path.read_text(encoding="utf-8")
            except OSError:
                raw_text = None

    models: list[dict[str, Any]] = []
    if raw_text:
        try:
            raw = json.loads(raw_text)
            models = raw.get("models", [])
        except Exception:
            models = []

    on_prem_ranked: dict[str, list[tuple[int, str, dict[str, str]]]] = {t: [] for t in ROUTING_TASKS}
    cloud_ranked: dict[str, list[tuple[int, str, dict[str, str]]]] = {t: [] for t in ROUTING_TASKS}
    aliases: dict[str, str] = {}
    models_by_id: dict[str, dict[str, Any]] = {}
    excluded_models: list[dict[str, str]] = []

    for m in models:
        mid = str(m.get("id", "")).strip()
        if not mid:
            continue

        if m.get("commercial_use") is not True:
            excluded_models.append({"id": mid, "reason": "commercial_use_disabled"})
            continue

        dep_date = _parse_iso_date(m.get("deprecation"))
        if dep_date is not None and dep_date <= today_date:
            excluded_models.append({"id": mid, "reason": f"deprecated:{dep_date.isoformat()}"})
            continue

        models_by_id[mid] = m
        provider = str(m.get("provider", "unknown"))
        deployment = str(m.get("deployment", ""))
        max_tier = str(m.get("max_data_tier", "internal")).strip().title()
        tasks = [str(t).lower() for t in m.get("recommended_tasks", [])]

        # Register alias lookups for active eligible models
        aliases[mid.lower()] = mid
        if "/" in mid:
            aliases[mid.split("/", 1)[1].lower()] = mid
        for al in m.get("aliases", []):
            aliases[str(al).lower()] = mid

        if deployment == "on-prem":
            for task in ROUTING_TASKS:
                if task in tasks:
                    prio = _task_priority(m, task)
                    on_prem_ranked[task].append((prio, mid, {"model": mid, "provider": provider}))
        else:
            for task in ROUTING_TASKS:
                if task in tasks:
                    prio = _task_priority(m, task)
                    cloud_ranked[task].append(
                        (prio, mid, {"model": mid, "provider": provider, "max_tier": max_tier})
                    )

    # Built-in fallbacks only if a workspace's custom ai-bom.json omits on-prem entries
    fallback_on_prem: dict[str, dict[str, str]] = {
        "coding": {"model": "on_prem/qwen2.5-coder:32b", "provider": "ollama-on-prem"},
        "review": {"model": "on_prem/llama-3.3-70b-instruct", "provider": "vllm-on-prem"},
        "research": {"model": "on_prem/qwen2.5:32b", "provider": "ollama-on-prem"},
        "classify": {"model": "on_prem/qwen2.5:7b", "provider": "ollama-on-prem"},
        "general": {"model": "on_prem/mistral-nemo:12b", "provider": "ollama-on-prem"},
    }

    on_prem_chains: dict[str, list[dict[str, str]]] = {}
    on_prem: dict[str, dict[str, str]] = {}
    cloud_chains: dict[str, list[dict[str, str]]] = {}

    for task in ROUTING_TASKS:
        on_prem_ranked[task].sort(key=lambda row: (row[0], row[1]))
        op_items = [row[2] for row in on_prem_ranked[task]]
        if not op_items:
            op_items = [fallback_on_prem[task]]
        on_prem_chains[task] = op_items
        on_prem[task] = op_items[0]

        cloud_ranked[task].sort(key=lambda row: (row[0], row[1]))
        chain = [row[2] for row in cloud_ranked[task]]
        # Append primary on-prem fallback at the tail of each cloud chain
        op_primary = on_prem[task]
        chain.append(
            {
                "model": op_primary["model"],
                "provider": op_primary["provider"],
                "max_tier": "Restricted",
            }
        )
        cloud_chains[task] = chain

    result = {
        "models": list(models_by_id.values()),
        "models_by_id": models_by_id,
        "excluded_models": excluded_models,
        "on_prem": on_prem,
        "on_prem_chains": on_prem_chains,
        "cloud_chains": cloud_chains,
        "aliases": aliases,
    }
    _CATALOG_CACHE[cache_key] = result
    return result


def resolve_model_alias(model_or_alias: str, workspace_root: Path | None = None) -> str:
    """Resolve a model alias (e.g. `claude-sonnet-latest`) to its canonical catalog ID ([REQ-TRL-28])."""
    catalog = load_aibom_catalog(workspace_root)
    clean = model_or_alias.strip().lower()
    return catalog.get("aliases", {}).get(clean, model_or_alias)


def select_route(
    *,
    task_type: str = "general",
    data_classification: str = "Internal",
    tier: int = 2,
    workspace_root: Path | None = None,
) -> dict[str, Any]:
    """Select primary model, fallback chain, and residency policy from Tier & Data Classification."""
    catalog = load_aibom_catalog(workspace_root)
    on_prem_catalog = catalog["on_prem"]
    on_prem_chains = catalog["on_prem_chains"]
    cloud_fallback_chains = catalog["cloud_chains"]

    norm_task = task_type.strip().lower() if task_type else "general"
    if norm_task not in on_prem_catalog:
        norm_task = "general"
    norm_class = data_classification.strip().title() if data_classification else "Internal"
    if norm_class not in ("Public", "Internal", "Confidential", "Restricted"):
        norm_class = "Confidential"
    norm_tier = int(tier)

    on_prem_only = norm_class in ("Restricted", "Confidential") or norm_tier >= 3
    if on_prem_only:
        candidates = list(on_prem_chains.get(norm_task, [])) + list(on_prem_chains.get("general", []))
        seen: set[str] = set()
        chain: list[dict[str, str]] = []
        for item in candidates:
            if item["model"] not in seen:
                seen.add(item["model"])
                chain.append(item)
        primary = chain[0] if chain else on_prem_catalog[norm_task]
        reason = (
            f"Data classification `{norm_class}` / Tier `{norm_tier}` requires strict on-prem residency; "
            "external cloud APIs are blocked."
        )
    else:
        raw_chain = list(cloud_fallback_chains.get(norm_task, []))
        if norm_class == "Internal":
            # Exclude live web-search models (max_tier == Public) for Internal proprietary prompts
            chain = [
                {"model": item["model"], "provider": item["provider"]}
                for item in raw_chain
                if item.get("max_tier") != "Public"
            ]
        else:
            chain = [{"model": item["model"], "provider": item["provider"]} for item in raw_chain]
        primary = chain[0] if chain else on_prem_catalog[norm_task]
        reason = (
            f"Data classification `{norm_class}` / Tier `{norm_tier}` permits vetted commercial "
            "multi-provider routing (excluding live web-search endpoints on Internal data) with "
            "permissive open-weight on-prem fallback."
        )

    return {
        "task_type": norm_task,
        "data_classification": norm_class,
        "tier": norm_tier,
        "cloud_allowed": not on_prem_only,
        "primary": primary,
        "fallback_chain": chain,
        "reason": reason,
    }


def build_litellm_config(route: dict[str, Any]) -> dict[str, Any]:
    """Build a LiteLLM-compatible router config dictionary for the selected route ([REQ-TRL-11, REQ-TRL-59])."""
    group_name = f"trellis-{route['task_type']}-{'onprem' if not route['cloud_allowed'] else 'resilient'}"
    vllm_base = os.environ.get("TRELLIS_VLLM_API_BASE", "http://127.0.0.1:8000/v1")
    ollama_base = os.environ.get("TRELLIS_OLLAMA_API_BASE", "http://127.0.0.1:11434")

    model_list = []
    for entry in route["fallback_chain"]:
        raw_model = str(entry["model"])
        provider = str(entry.get("provider", ""))
        if raw_model.startswith("on_prem/"):
            bare_model = raw_model.split("/", 1)[1]
            if provider == "vllm-on-prem":
                litellm_params: dict[str, Any] = {
                    "model": f"openai/{bare_model}",
                    "api_base": vllm_base,
                }
            else:
                litellm_params = {
                    "model": f"ollama/{bare_model}",
                    "api_base": ollama_base,
                }
        else:
            litellm_params = {"model": raw_model}
        model_list.append({"model_name": group_name, "litellm_params": litellm_params})
    return {
        "model_list": model_list,
        "router_settings": {
            "routing_strategy": "simple-shuffle",
            "num_retries": 2,
            "timeout": 30,
            "allowed_fails": 2,
        },
    }


def tool_trellis_route_model(
    args: dict[str, Any], workspace_root: Path | None = None
) -> dict[str, Any]:
    """MCP tool implementing Tier/Classification-based Multi-AI routing ([REQ-TRL-11, REQ-TRL-28, REQ-TRL-59])."""
    data_class = str(args.get("data_classification", "")).strip()
    if not data_class:
        return _err("`data_classification` is required for trellis_route_model.")
    task_type = str(args.get("task_type", "general")).strip() or "general"
    tier = int(args.get("tier", 2))
    emit_litellm = bool(args.get("emit_litellm_config", False))

    route = select_route(
        task_type=task_type,
        data_classification=data_class,
        tier=tier,
        workspace_root=workspace_root,
    )
    chain_lines = "\n".join(
        f"{idx}. `{item['model']}` ({item['provider']})"
        for idx, item in enumerate(route["fallback_chain"], start=1)
    )
    extra = ""
    if emit_litellm:
        cfg_json = json.dumps(build_litellm_config(route), indent=2)
        extra = f"\n## LiteLLM Router Config\n```json\n{cfg_json}\n```\n"

    return _ok(
        f"""# Trellis Policy-Driven Model Router (`[REQ-TRL-11]`)

- **Task Type:** `{route['task_type']}`
- **Data Classification:** **{route['data_classification']}**
- **AI Boundary Tier:** `Tier {route['tier']}`
- **Cloud API Allowed:** `{route['cloud_allowed']}`
- **Primary Model:** `{route['primary']['model']}` (`{route['primary']['provider']}`)
- **Rationale:** {route['reason']}

## Fallback Chain
{chain_lines}
{extra}"""
    )
