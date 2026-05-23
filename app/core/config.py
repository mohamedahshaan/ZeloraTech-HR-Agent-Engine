# Configuration layer: reads environment values from .env.
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from .env or environment variables."""

    app_name: str = "ZeloraTech HR Agent Engine"
    environment: str = "development"
    database_url: str = "sqlite:///./hr_agents.db"

    classifier_confidence_threshold: float = 0.65
    ltm_significance_threshold: int = 5
    stm_limit: int = 10
    agent_timeout_seconds: int = 8

    # Optional LLM integration. The system works with deterministic mock mode by default,
    # and can call OpenAI or Ollama when ENABLE_LLM=true.
    enable_llm: bool = False
    llm_provider: str = "mock"  # mock | openai | ollama
    llm_model: str = "gpt-4o-mini"
    llm_timeout_seconds: int = 10
    openai_api_key: str | None = None
    ollama_base_url: str = "http://localhost:11434"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return cached app settings."""
    return Settings()
