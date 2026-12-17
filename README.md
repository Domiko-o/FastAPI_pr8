# Практическая работа: FastAPI + SQLAlchemy ORM

API для учёта пользователей и их ролей. Зависимости управляются пакетным
менеджером **uv** (вместо Poetry, описанного в методических указаниях).

## Структура проекта

| Файл | Назначение |
| --- | --- |
| `pyproject.toml`, `uv.lock`, `.python-version` | Конфигурация и зависимости uv (Python 3.12) |
| `config.py` | Настройки подключения (`DBSettings`) и сессия БД (`get_session`) |
| `models.py` | ORM-модели `Role` и `User`, связь «многие к одному» |
| `response_models.py` | Pydantic-схемы запросов и ответов |
| `api.py` | FastAPI-приложение с методами GET, POST, PUT, DELETE |
| `seed.py` | Заполнение справочника ролей и тестовых пользователей |
| `alembic.ini`, `alembic/` | Миграции базы данных (Alembic) |
| `.env.example`, `.env` | Строка подключения к PostgreSQL |

## Подготовка и запуск

1. Установить uv (если ещё не установлен):

   ```powershell
   winget install astral-sh.uv
   ```

2. Создать базу данных PostgreSQL (локальный сервер, пользователь `postgres`):

   ```powershell
   & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -c "CREATE DATABASE fastapi_orm;"
   ```

3. Установить зависимости и интерпретатор:

   ```powershell
   uv python install 3.12
   uv sync
   ```

4. Скопировать `.env.example` в `.env` и при необходимости изменить строку
   подключения (`DB_URL`). Формат:

   ```text
   DB_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/DB_NAME
   ```

5. Применить миграции и заполнить базу тестовыми данными:

   ```powershell
   uv run alembic upgrade head
   uv run python seed.py
   ```

6. Запустить приложение:

   ```powershell
   uv run uvicorn api:app --reload --host 127.0.0.1 --port 8000
   ```

   либо `uv run python api.py`.

7. Открыть Swagger: <http://127.0.0.1:8000/docs>.

## Эндпоинты

| Метод | URL | Описание |
| --- | --- | --- |
| `GET` | `/users/{user_id}` | Получить пользователя по id (`null`, если не найден) |
| `POST` | `/users` | Создать пользователя: `{"name": "Иван", "role": "admin"}` |
| `PUT` | `/users/{user_id}` | Обновить имя и/или роль: `{"name": "Иван Петров", "role": "user"}` |
| `DELETE` | `/users/{user_id}` | Удалить пользователя |

Доступные роли: `user`, `admin`, `assistant`. Если роль не найдена, сервер
возвращает `404`.

## Проверка (выполнено)

- `/docs` отвечает `200`, в OpenAPI-схеме 4 операции: GET, POST, PUT, DELETE;
- `GET /users/1` → пользователь с ролью, `GET /users/9999` → `null`;
- `POST` создаёт запись, `PUT` обновляет имя и роль;
- `DELETE` удаляет запись, повторный `GET` возвращает `null`;
- `POST` с несуществующей ролью → `404`.

## Полезные команды uv

```powershell
uv add fastapi sqlalchemy          # добавить зависимость
uv remove <пакет>                  # удалить зависимость
uv lock --upgrade                  # обновить uv.lock
uv run <команда>                   # запустить в виртуальном окружении
```
