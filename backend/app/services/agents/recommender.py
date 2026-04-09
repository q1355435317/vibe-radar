"""
Agent 3: Cross-Media Recommender
Leverages user aesthetic DNA + graph history to produce
cross-media recommendations with synesthesia reasoning.
"""

from __future__ import annotations

import json
import logging

from app.config import get_config, get_agent_config
from app.services import llm_client
from app.db.memory_store import get_graph_store

logger = logging.getLogger(__name__)


async def run(extraction_result: dict, profile_result: dict) -> dict:
    """
    Generate cross-media recommendations.
    Returns dict with recommendations list and graph_edges.
    """
    config = get_config()
    agent_cfg = get_agent_config("recommender")

    # Get historical graph context for richer recommendations
    store = get_graph_store()
    graph_context = store.export_json()

    system_prompt = agent_cfg.system_prompt.format(
        media_categories=", ".join(config.domain.media_categories),
    )
    user_prompt = agent_cfg.user_prompt.format(
        profile_result=json.dumps(profile_result, ensure_ascii=False, indent=2),
        extraction_result=json.dumps(extraction_result, ensure_ascii=False, indent=2),
        graph_context=json.dumps(graph_context, ensure_ascii=False, indent=2) if graph_context.get("nodes") else "暂无历史数据",
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    logger.info("[Recommender] Calling LLM...")
    raw_response = await llm_client.chat(messages, agent_name="recommender")

    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1])

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error(f"[Recommender] Failed to parse JSON: {cleaned[:200]}")
        result = {
            "recommendations": [],
            "graph_edges": [],
            "_raw": raw_response,
        }

    logger.info(f"[Recommender] Generated {len(result.get('recommendations', []))} recommendations")
    return result
