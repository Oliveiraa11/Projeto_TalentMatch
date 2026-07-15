from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TalentMatch"
    secret_key: str = "development-secret-change-me"
    storage_secret: str = "development-storage-change-me"
    database_url: str = "sqlite:///./talentmatch.db"
    cookie_secure: bool = False
    session_hours: int = 12

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

