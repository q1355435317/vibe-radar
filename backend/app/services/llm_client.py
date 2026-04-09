"""
Multi-Model LLM Client
Provides a unified async interface for OpenAI-compatible and Anthropic APIs.
Supports mock mode for development without API keys.
"""

import json
import logging
import os
from typing import Any

from app.config import get_llm_provider_config

logger = logging.getLogger(__name__)


# ── Mock responses for development without API keys ──────────────────────────

MOCK_RESPONSES = {
    "extractor": json.dumps({
        "entities": [
            {"name": "塞尔达传说：旷野之息", "type": "game", "tags": ["开放世界", "探索", "解谜"]},
            {"name": "空洞骑士", "type": "game", "tags": ["银河恶魔城", "高难度", "暗黑"]},
            {"name": "Journey", "type": "game", "tags": ["禅意", "合作", "视觉艺术"]}
        ],
        "mechanics": ["开放世界", "银河恶魔城", "环境叙事", "探索驱动"],
        "emotions": ["孤独的壮美", "未知的敬畏", "宁静中的张力"],
        "keywords": ["探索", "孤独美学", "环境叙事", "视觉诗意"]
    }, ensure_ascii=False),
    "profiler": json.dumps({
        "radar": {
            "探索欲": 92,
            "叙事沉浸": 78,
            "机制掌控": 65,
            "社交驱动": 30,
            "审美敏感": 88,
            "挑战渴望": 72
        },
        "archetype": "孤独诗意探索者",
        "profile": "你是一个在虚拟世界中追逐壮丽孤独的旅人。你享受的不是终点，而是旅途本身——那些雨后的山脊、洞穴深处的微光、以及从未被标记的地图角落。你对'美'有近乎偏执的直觉，能在像素和多边形中看到别人忽略的情绪层次。你不需要NPC来告诉你该去哪里，因为你的审美直觉就是最好的导航。",
        "aesthetic_dna": ["壮丽孤独", "探索诗意", "静谧张力"]
    }, ensure_ascii=False),
    "recommender": json.dumps({
        "recommendations": [
            {"title": "银翼杀手2049", "media_type": "电影", "reason": "与你追求的壮丽孤独感完美共鸣", "vibe_match": 95, "emotions": ["孤独的壮美", "视觉诗意"]},
            {"title": "星际拓荒", "media_type": "游戏", "reason": "纯粹的探索驱动，每个星球都是一首诗", "vibe_match": 93, "emotions": ["未知的敬畏", "探索"]},
            {"title": "攻壳机动队", "media_type": "动漫", "reason": "赛博朋克下的哲学孤独与视觉奇观", "vibe_match": 88, "emotions": ["孤独的壮美", "静谧张力"]},
            {"title": "Ambient 1: Music for Airports", "media_type": "音乐", "reason": "Brian Eno 的环境音乐，静谧中的无限空间", "vibe_match": 90, "emotions": ["宁静中的张力", "视觉诗意"]},
            {"title": "索拉里斯星", "media_type": "书籍", "reason": "莱姆的科幻经典，面对未知时的敬畏与孤独", "vibe_match": 87, "emotions": ["未知的敬畏", "孤独的壮美"]},
            {"title": "ICO", "media_type": "游戏", "reason": "上田文人的极简主义情感设计", "vibe_match": 91, "emotions": ["静谧张力", "视觉诗意"]},
            {"title": "降临", "media_type": "电影", "reason": "语言学视角的科幻，宁静中蕴含的宇宙感", "vibe_match": 86, "emotions": ["未知的敬畏", "宁静中的张力"]},
            {"title": "千与千寻", "media_type": "动漫", "reason": "宫崎骏的奇幻世界观与纯粹的探索乐趣", "vibe_match": 84, "emotions": ["探索", "视觉诗意"]}
        ],
        "graph_edges": [
            {"from": "塞尔达传说：旷野之息", "to": "星际拓荒", "relation": "审美共鸣", "weight": 0.95},
            {"from": "空洞骑士", "to": "ICO", "relation": "情绪映射", "weight": 0.88},
            {"from": "Journey", "to": "银翼杀手2049", "relation": "审美共鸣", "weight": 0.90},
            {"from": "孤独的壮美", "to": "银翼杀手2049", "relation": "情绪映射", "weight": 0.95},
            {"from": "探索", "to": "星际拓荒", "relation": "机制类比", "weight": 0.93},
            {"from": "视觉诗意", "to": "千与千寻", "relation": "审美共鸣", "weight": 0.85}
        ]
    }, ensure_ascii=False),
}


def _is_mock_mode() -> bool:
    return os.getenv("MOCK_LLM", "false").lower() == "true"


async def chat(
    messages: list[dict[str, str]],
    model_override: str | None = None,
    agent_name: str | None = None,
) -> str:
    """
    Unified LLM chat interface.
    Automatically routes to the correct provider based on config.
    """
    # Mock mode for development
    if _is_mock_mode():
        logger.info(f"[MOCK] LLM call for agent: {agent_name}")
        if agent_name and agent_name in MOCK_RESPONSES:
            return MOCK_RESPONSES[agent_name]
        return '{"message": "Mock response - set MOCK_LLM=false and provide API keys for real responses"}'

    provider, provider_config = get_llm_provider_config()
    model = model_override or provider_config.model

    if provider == "openai":
        return await _call_openai(messages, model, provider_config)
    elif provider == "anthropic":
        return await _call_anthropic(messages, model, provider_config)
    elif provider == "gemini":
        return await _call_gemini(messages, model, provider_config)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


async def _call_openai(
    messages: list[dict[str, str]],
    model: str,
    config: Any,
) -> str:
    """Call OpenAI-compatible API using httpx (more compatible with proxies)."""
    import httpx

    api_key = os.getenv("OPENAI_API_KEY", "")
    auth_token = os.getenv("ANTHROPIC_AUTH_TOKEN", "")
    base_url = config.base_url if config.base_url else None

    logger.info(f"[LLM] Calling {model} at {base_url or 'default'}")
    print(f"[LLM] Calling {model} at {base_url or 'default'}", flush=True)

    # Use auth_token as api_key if it's a Claude proxy endpoint
    effective_key = auth_token if auth_token and "claude" in (base_url or "") else api_key

    # Build URL - ensure /v1/chat/completions path
    if base_url:
        url = f"{base_url.rstrip('/')}/chat/completions"
    else:
        url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {effective_key}",
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
    }

    try:
        # Use HTTP/1.1 only (some proxies don't support HTTP/2)
        async with httpx.AsyncClient(timeout=300.0, http1=True, http2=False) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as e:
        print(f"[LLM] API call FAILED: HTTP {e.response.status_code}", flush=True)
        print(f"[LLM] Response: {e.response.text[:500]}", flush=True)
        logger.error(f"[LLM] API call failed: HTTP {e.response.status_code}, body: {e.response.text[:500]}")
        raise
    except Exception as e:
        print(f"[LLM] API call FAILED: {type(e).__name__}: {e}", flush=True)
        logger.error(f"[LLM] API call failed: {type(e).__name__}: {e}")
        raise

    content = data["choices"][0]["message"]["content"] or ""
    if not content:
        logger.warning(f"[LLM] Empty response from {model}. Full response: {data}")
    else:
        logger.info(f"[LLM] Got {len(content)} chars from {model}")
        print(f"[LLM] Got {len(content)} chars from {model}", flush=True)
    return content


async def _call_anthropic(
    messages: list[dict[str, str]],
    model: str,
    config: Any,
) -> str:
    """Call Anthropic Claude API (supports custom base_url for proxies)."""
    from anthropic import AsyncAnthropic

    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    base_url = config.base_url if config.base_url else None

    logger.info(f"[LLM] Calling Anthropic {model} at {base_url or 'default'}")
    print(f"[LLM] Calling Anthropic {model} at {base_url or 'default'}", flush=True)

    client = AsyncAnthropic(api_key=api_key, base_url=base_url)

    # Anthropic requires system message to be separate
    system_msg = ""
    chat_messages = []
    for msg in messages:
        if msg["role"] == "system":
            system_msg = msg["content"]
        else:
            chat_messages.append(msg)

    try:
        response = await client.messages.create(
            model=model,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            system=system_msg,
            messages=chat_messages,
        )
        result = response.content[0].text
        logger.info(f"[LLM] Got {len(result)} chars from Anthropic {model}")
        print(f"[LLM] Got {len(result)} chars from Anthropic {model}", flush=True)
        return result
    except Exception as e:
        print(f"[LLM] Anthropic API call FAILED: {type(e).__name__}: {e}", flush=True)
        logger.error(f"[LLM] Anthropic API call failed: {type(e).__name__}: {e}")
        raise


async def _call_gemini(
    messages: list[dict[str, str]],
    model: str,
    config: Any,
) -> str:
    """Call Gemini API via google-generativeai SDK with custom base_url."""
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY", "")
    base_url = config.base_url if config.base_url else None

    logger.info(f"[LLM] Calling Gemini {model} at {base_url or 'default'}")

    # Configure SDK with custom endpoint
    client_options = {}
    if base_url:
        client_options["api_endpoint"] = base_url

    genai.configure(api_key=api_key, client_options=client_options if client_options else None)

    # Convert OpenAI-style messages to Gemini format
    system_instruction = None
    contents = []
    for msg in messages:
        if msg["role"] == "system":
            system_instruction = msg["content"]
        elif msg["role"] == "user":
            contents.append({"role": "user", "parts": [msg["content"]]})
        elif msg["role"] == "assistant":
            contents.append({"role": "model", "parts": [msg["content"]]})

    try:
        generation_config = genai.types.GenerationConfig(
            temperature=config.temperature,
            max_output_tokens=config.max_tokens,
        )

        model_obj = genai.GenerativeModel(
            model_name=model,
            system_instruction=system_instruction,
            generation_config=generation_config,
        )

        chat = model_obj.start_chat(history=contents[:-1] if len(contents) > 1 else [])
        last_user_msg = contents[-1]["parts"][0] if contents else ""
        response = await chat.send_message_async(last_user_msg)

        result = response.text
        logger.info(f"[LLM] Got {len(result)} chars from Gemini {model}")
        return result

    except Exception as e:
        logger.error(f"[LLM] Gemini API call failed: {type(e).__name__}: {e}")
        raise
