from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Instant Analysis API"
    app_version: str = "0.1.0"
    api_prefix: str = "/api"
    max_upload_size_bytes: int = 10 * 1024 * 1024
    allowed_extensions: tuple[str, ...] = (".csv", ".xlsx")
    llm_api_key: str = ""
    llm_model: str = "mixtral-8x7b-32768"
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_timeout_seconds: int = 30
    llm_max_suggestions: int = 5
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()