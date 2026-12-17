"""Pydantic-модели для запросов и ответов API."""

from pydantic import BaseModel, ConfigDict


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role: str | None = None


class UserCreate(BaseModel):
    """Тело POST-запроса: имя пользователя и название роли."""

    name: str
    role: str


class UserUpdate(BaseModel):
    """Тело PUT-запроса: обновляемые поля."""

    name: str | None = None
    role: str | None = None
