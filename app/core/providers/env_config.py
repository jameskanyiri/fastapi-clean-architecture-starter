from app.core.config.env_config import EnvConfig
from functools import lru_cache


@lru_cache(maxsize=1)
def get_env_config() -> EnvConfig:
    """Return cached environment settings."""
    return EnvConfig()  # type: ignore
