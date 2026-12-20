from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="forbid")

    app_env: str = Field(default="development")
    app_host: str = Field(default="127.0.0.1")
    app_port: int = Field(default=8000)
    database_url: str = Field(default="")
    auth_owner_subject: str = Field(default="")
    auth_issuer: str = Field(default="")
    auth_audience: str = Field(default="")
    auth_test_jwt_secret: str = Field(default="")
    session_ttl_minutes: int = Field(default=60)
    session_cookie_secure: bool = Field(default=False)

    @field_validator("database_url")
    @classmethod
    def database_url_must_be_present(cls, value: str) -> str:
        if not value:
            raise ValueError("DATABASE_URL must be set")
        return value

    @field_validator("session_ttl_minutes")
    @classmethod
    def session_ttl_minutes_must_be_non_negative(cls, value: int) -> int:
        if value < 0:
            raise ValueError("SESSION_TTL_MINUTES must be non-negative")
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
