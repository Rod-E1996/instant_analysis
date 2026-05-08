import json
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
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173"
    )

    def parsed_cors_origins(self) -> list[str]:
        raw = self.cors_origins.strip()
        if not raw:
            return []

        # Accept JSON array format: ["https://foo.com", "http://localhost:5173"]
        if raw.startswith("["):
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except json.JSONDecodeError:
                pass

        # Fallback for comma-separated format: https://foo.com,http://localhost:5173
        return [item.strip() for item in raw.split(",") if item.strip()]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()