"""配置管理"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # GitHub
    GITHUB_TOKEN: str = ""
    GITHUB_WEBHOOK_SECRET: str = ""

    # LLM
    LLM_PROVIDER: str = "openai"   # openai | anthropic | ollama
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_BASE_URL: str = "https://api.openai.com/v1"

    # Ollama (本地模型)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "codellama:7b"

    # 服务
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # 审查
    ENABLE_LLM_REVIEW: bool = True
    ENABLE_STATIC_ANALYSIS: bool = True
    MIN_SEVERITY: str = "low"    # low | medium | high | critical
    AUTO_SUMMARY: bool = True


settings = Settings()
