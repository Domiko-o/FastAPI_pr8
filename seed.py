"""Заполнение базы тестовыми данными (роли и пользователи)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from config import engine
from models import Base, Role, User


def main() -> None:
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        roles: dict[str, Role] = {}
        for name in ("user", "admin", "assistant"):
            role = session.execute(
                select(Role).where(Role.name == name)
            ).scalar_one_or_none()
            if role is None:
                role = Role(name=name)
                session.add(role)
            roles[name] = role
        session.flush()

        if session.execute(select(User)).scalar_one_or_none() is None:
            session.add_all(
                [
                    User(name="Иван", role=roles["user"]),
                    User(name="Мария", role=roles["admin"]),
                    User(name="Анна", role=roles["assistant"]),
                ]
            )

        session.commit()
        print("Готово: роли user/admin/assistant и тестовые пользователи.")


if __name__ == "__main__":
    main()
