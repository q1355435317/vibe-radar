"""
Agent 1: Entity Extractor
Parses user natural language input into structured game entities,
mechanics, emotions, and keywords.
"""

from __future__ import annotations

import json
import logging

from app.config import get_config, get_agent_config
from app.services import llm_client

logger = logging.getLogger(__name__)


async def run(user_input: str) -> dict:
    """
    Extract structured entities from user input.
    Returns parsed JSON dict with entities, mechanics, emotions, keywords.
    """
    config = get_config()
    agent_cfg = get_agent_config("extractor")

    # Render prompt templates with dynamic variables
    system_prompt = agent_cfg.system_prompt.format(
        domain_name=config.domain.name,
        entity_types=", ".join(config.domain.entity_types),
    )
    user_prompt = agent_cfg.user_prompt.format(
        user_input=user_input,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    logger.info("[Extractor] Calling LLM...")
    raw_response = await llm_client.chat(messages, agent_name="extractor")

    # Parse JSON from response (handle markdown code blocks)
    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1])

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error(f"[Extractor] Failed to parse JSON: {cleaned[:200]}")
        result = {
            "entities": [],
            "mechanics": [],
            "emotions": [],
            "keywords": [],
            "_raw": raw_response,
        }

    logger.info(f"[Extractor] Extracted {len(result.get('entities', []))} entities")
    return result
