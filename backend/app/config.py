"""
Dynamic Configuration Engine
Loads config.yaml and resolves environment variable placeholders.
"""

import os
import re
from pathlib import Path
from functools import lru_cache
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel

# Load .env from project root
_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_env_path)


def _resolve_env_vars(value: Any) -> Any:
    """Recursively resolve ${ENV_VAR} placeholders in config values."""
    if isinstance(value, str):
        pattern = re.compile(r"\$\{(\w+)\}")
        def _replacer(match):
            env_key = match.group(1)
            return os.getenv(env_key, match.group(0))
        return pattern.sub(_replacer, value)
    elif isinstance(value, dict):
        return {k: _resolve_env_vars(v) for k, v in value.items()}
    elif isinstance(value, list):
        return [_resolve_env_vars(item) for item in value]
    return value


class DomainConfig(BaseModel):
    name: str
    description: str
    input_placeholder: str
    entity_types: list[str]
    media_categories: list[str]


class LLMProviderConfig(BaseModel):
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096
    base_url: str | None = None


class LLMConfig(BaseModel):
    provider: str  # "openai" | "anthropic" | "gemini"
    openai: LLMProviderConfig
    anthropic: LLMProviderConfig
    gemini: LLMProviderConfig


class AgentStepConfig(BaseModel):
    name: str
    description: str
    system_prompt: str
    user_prompt: str


class AgentsConfig(BaseModel):
    pipeline_order: list[str]
    extractor: AgentStepConfig
    profiler: AgentStepConfig
    recommender: AgentStepConfig


class DatabaseConfig(BaseModel):
    backend: str = "memory"
    sqlite: dict | None = None
    kuzu: dict | None = None


class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["http://localhost:5173"]


class PollingConfig(BaseModel):
    interval_ms: int = 1500
    timeout_seconds: int = 300


class AppConfig(BaseModel):
    domain: DomainConfig
    llm: LLMConfig
    agents: AgentsConfig
    database: DatabaseConfig
    server: ServerConfig
    polling: PollingConfig


@lru_cache()
def get_config() -> AppConfig:
    """Load and cache the application configuration."""
    config_path = Path(__file__).resolve().parent.parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    resolved = _resolve_env_vars(raw)
    return AppConfig(**resolved)


def get_agent_config(agent_name: str) -> AgentStepConfig:
    """Get a specific agent's configuration by name."""
    config = get_config()
    return getattr(config.agents, agent_name)


def get_llm_provider_config() -> tuple[str, LLMProviderConfig]:
    """Return (provider_name, provider_config) for the active LLM."""
    config = get_config()
    provider = config.llm.provider
    provider_config = getattr(config.llm, provider)
    return provider, provider_config
