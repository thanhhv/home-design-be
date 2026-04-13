from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Home Design AI"
    app_version: str = "1.0.0"
    debug: bool = False
    port: int = 3010

    # Google Gemini
    gemini_api_key: str
    gemini_model: str = "gemini-1.5-flash"
    gemini_timeout: float = 30.0

    # Replicate
    replicate_api_token: str
    replicate_model: str = (
        "stability-ai/stable-diffusion"
        ":db21e45d3f7023abc2a46ee38a23973f6dce16bb0bb9f28da4d0aff13f7c4be5"
    )
    replicate_timeout: float = 120.0

    # CORS
    allowed_origins: list[str] = ["*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
