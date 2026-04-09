"""
Agent 2: Aesthetic Profiler
Generates MBTI-style radar chart data and psychological profile report
based on extracted entities.
"""

from __future__ import annotations

import json
import logging

from app.config import get_agent_config
from app.services import llm_client

logger = logging.getLogger(__name__)


async def run(extraction_result: dict) -> dict:
    """
    Generate aesthetic profile from extraction data.
    Returns dict with radar, archetype, profile text, aesthetic_dna.
    """
    agent_cfg = get_agent_config("profiler")

    # Only send essential data to avoid large request body
    essential_data = {
        "entities": [e.get("name", "") for e in extraction_result.get("entities", [])],
        "keywords": extraction_result.get("keywords", []),
    }
    system_prompt = agent_cfg.system_prompt
    user_prompt = agent_cfg.user_prompt.format(
        extraction_result=json.dumps(essential_data, ensure_ascii=False),
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    logger.info("[Profiler] Calling LLM...")
    raw_response = await llm_client.chat(messages, agent_name="profiler")

    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1])

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error(f"[Profiler] Failed to parse JSON: {cleaned[:200]}")
        result = {
            "radar": {},
            "archetype": "未知",
            "profile": raw_response,
            "aesthetic_dna": [],
        }

    logger.info(f"[Profiler] Archetype: {result.get('archetype', 'N/A')}")
    return result
