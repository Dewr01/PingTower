from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    env: str = Field(default="dev", alias="ENV")
    log_level: str = Field(default="info", alias="LOG_LEVEL")

    secret_key: str = Field(default="change-me", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=120, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    database_url: str = Field(default="postgresql+psycopg2://pingtower:pingtower@postgres:5432/pingtower",
                              alias="DATABASE_URL")
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")

    ch_host: str = Field(default="clickhouse", alias="CLICKHOUSE_HOST")
    ch_port: int = Field(default=9000, alias="CLICKHOUSE_PORT")
    ch_db: str = Field(default="pingtower", alias="CLICKHOUSE_DB")
    ch_user: str = Field(default="default", alias="CLICKHOUSE_USER")
    ch_password: str = Field(default="", alias="CLICKHOUSE_PASSWORD")

    smtp_host: str | None = Field(default=None, alias="SMTP_HOST")
    smtp_port: int | None = Field(default=None, alias="SMTP_PORT")
    smtp_user: str | None = Field(default=None, alias="SMTP_USER")
    smtp_password: str | None = Field(default=None, alias="SMTP_PASSWORD")
    smtp_tls: bool = Field(default=False, alias="SMTP_TLS")
    smtp_from: str = Field(default="PingTower <alerts@pingtower.local>", alias="SMTP_FROM")

    telegram_bot_token: str | None = Field(default=None, alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str | None = Field(default=None, alias="TELEGRAM_CHAT_ID")
    slack_webhook_url: str | None = Field(default=None, alias="SLACK_WEBHOOK_URL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
