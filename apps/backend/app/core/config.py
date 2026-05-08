import json
from functools import lru_cache
from typing import Any

from pydantic import Field, field_validator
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

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> Any:
        if isinstance(value, list):
            return value

        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []

            # Accept JSON array format: ["https://foo.com", "http://localhost:5173"]
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except json.JSONDecodeError:
                pass

            # Fallback for comma-separated format: https://foo.com,http://localhost:5173
            return [item.strip() for item in raw.split(",") if item.strip()]

        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()