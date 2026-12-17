"""REST API для работы с пользователями и их ролями."""

import uvicorn
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config import get_session
from models import Role, User
from response_models import UserCreate, UserResponse, UserUpdate

app = FastAPI(
    title="FastAPI + SQLAlchemy ORM",
    description="API для учёта пользователей и их ролей",
    version="1.0.0",
)


def _get_role_by_name(session: Session, role_name: str) -> Role | None:
    return session.execute(
        select(Role).where(Role.name == role_name)
    ).scalar_one_or_none()


def _to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        name=user.name,
        role=user.role.name if user.role else None,
    )


@app.get("/users/{user_id}", response_model=UserResponse | None)
def get_user(user_id: int, session: Session = Depends(get_session)):
    """GET: получить пользователя по id (null, если не найден)."""
    try:
        user = session.execute(
            select(User).where(User.id == user_id)
        ).scalar_one_or_none()
        return _to_response(user) if user else None
    except Exception:
        return None


@app.post("/users", response_model=UserResponse)
def create_user(payload: UserCreate, session: Session = Depends(get_session)):
    """POST: создать пользователя с указанной ролью."""
    try:
        role = _get_role_by_name(session, payload.role)
        if role is None:
            raise HTTPException(
                status_code=404,
                detail=f'Роль "{payload.role}" не найдена',
            )

        user = User(name=payload.name, role=role)
        session.add(user)
        session.commit()
        session.refresh(user)
        return _to_response(user)
    except HTTPException:
        raise
    except Exception as exc:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    payload: UserUpdate,
    session: Session = Depends(get_session),
):
    """PUT: обновить имя и/или роль пользователя."""
    try:
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(
                status_code=404,
                detail=f"Пользователь с id {user_id} не найден",
            )

        if payload.name is not None:
            user.name = payload.name
        if payload.role is not None:
            role = _get_role_by_name(session, payload.role)
            if role is None:
                raise HTTPException(
                    status_code=404,
                    detail=f'Роль "{payload.role}" не найдена',
                )
            user.role = role

        session.commit()
        session.refresh(user)
        return _to_response(user)
    except HTTPException:
        raise
    except Exception as exc:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.delete("/users/{user_id}", response_model=UserResponse)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    """DELETE: удалить пользователя по id."""
    try:
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(
                status_code=404,
                detail=f"Пользователь с id {user_id} не найден",
            )

        deleted = _to_response(user)
        session.delete(user)
        session.commit()
        return deleted
    except HTTPException:
        raise
    except Exception as exc:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
