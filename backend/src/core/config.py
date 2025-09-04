import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    DJANGO_DB_URL: str

    # 默认windows下开发环境，linux生产环境
    if os.name == "nt":
        model_config = SettingsConfigDict(env_file=".env.dev")
    else:
        model_config = SettingsConfigDict(env_file=".env.prod")


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
