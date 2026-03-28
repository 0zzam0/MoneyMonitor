from functools import lru_cache
from typing import Any, Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MoneyMonitor"
    environment: str = "development"
    debug: bool = False
    database_url: str = "postgresql+psycopg:///moneymonitor"

    fred_api_key: Optional[str] = None
    alpha_vantage_api_key: Optional[str] = None
    newsapi_api_key: Optional[str] = None
    kis_app_key: Optional[str] = None
    kis_app_secret: Optional[str] = None
    kis_access_token: Optional[str] = None
    kis_base_url: str = "https://openapivts.koreainvestment.com:29443"
    kis_ws_url: str = "ws://ops.koreainvestment.com:31000"
    opendart_api_key: Optional[str] = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: Any) -> Any:
        if not isinstance(value, str):
            return value

        normalized = value.strip().lower()
        if normalized in {"1", "true", "t", "yes", "y", "on"}:
            return True
        if normalized in {"0", "false", "f", "no", "n", "off", ""}:
            return False
        return False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
