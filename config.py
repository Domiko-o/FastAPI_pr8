"""Настройки приложения и подключение к базе данных."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class DBSettings(BaseSettings):
    """Строка подключения к PostgreSQL (может переопределяться через .env)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    db_url: str = "postgresql+psycopg2://postgres:@localhost:5432/fastapi_orm"


settings = DBSettings()
engine = create_engine(settings.db_url)


def get_session():
    """Открывает сессию БД и закрывает её после обработки запроса."""
    with Session(engine) as session:
        yield session
