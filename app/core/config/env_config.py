from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvConfig(BaseSettings):
    """Environment-backed application settings."""

    app_name: str = "FastAPI Clean Architecture Starter"
    database_url: str = "sqlite:///./starter.db"
    database_echo: bool = False
    auto_create_tables: bool = True
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
