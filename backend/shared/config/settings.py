from pydantic import EmailStr, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    groq_api_key: str
    groq_model: str = "qwen/qwen3.8-27b"
    database_url: str
    direct_database_url: str | None = None
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret_key: SecretStr = Field(min_length=32)
    jwt_token_ttl_minutes: int = Field(default=60, ge=5, le=1440)
    google_client_id: str | None = None
    bootstrap_admin_email: EmailStr | None = None
    bootstrap_admin_password: SecretStr | None = Field(
        default=None,
        min_length=12,
        max_length=128,
    )
    frontend_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )


settings = Settings()  # type: ignore[call-arg]