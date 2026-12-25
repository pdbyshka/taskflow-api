# TaskFlow API

Сервис управления личными задачами с **совместным доступом** на FastAPI + PostgreSQL.

## Стек

- Python 3.11, FastAPI, SQLAlchemy 2.0, PostgreSQL 16
- Alembic (миграции), JWT (python-jose), bcrypt (passlib)
- Docker Compose, pytest.

## Возможности

- Регистрация и логин (JWT, OAuth2 password flow)
- CRUD задач: создание, чтение, обновление (PATCH), удаление
- Фильтры: `status`, `is_important`; пагинация: `limit` / `offset`
- Спец-эндпоинт `/tasks/overdue` — просроченные задачи
- **Шаринг задач**: владелец делится задачей с другим пользователем
- Разграничение прав: читать/обновлять может владелец **или** тот, с кем поделились; удалять и управлять шарой — только владелец
- Автогенерируемая Swagger-документация

## Чем отличается от URL Shortener (первый пет-проект)

| | URL Shortener | TaskFlow |
|---|---|---|
| Домен | короткие ссылки | задачи |
| Публичный эндпоинт | `GET /{code}` без авторизации | нет — всё под токеном |
| Связи | one-to-many (`user → links`) | **many-to-many** (`tasks ↔ users` через `task_shares`) |
| Права доступа | только владелец | **владелец или тот, с кем поделились** |
| Фильтры + пагинация | нет | `status`, `important`, `limit/offset` |
| Enum-статусы | нет | `TaskStatus` |
| PATCH-семантика | нет | `exclude_unset=True` |

## Запуск

## Запуск

1. Установите зависимости: `pip install -r requirements.txt`
2. Поднимите БД: `docker compose up -d`
3. Запустите приложение: `uvicorn app.main:app --reload`

# отредактируй .env — задай SECRET_KEY
#   python -c "import secrets; print(secrets.token_hex(32))"

docker compose up --build -d
docker compose logs -f app
```

Swagger: http://localhost:8000/docs

### Запуск без Docker (только БД в контейнере)

```bash
docker compose up -d db

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload
```

## Тесты

```bash
pytest -v
```

## Схема БД

```
users(id, email, hashed_password, created_at)
tasks(id, title, description, status, is_important, created_at, due_at, owner_id → users.id)
task_shares(id, task_id → tasks.id, user_id → users.id, created_at)
           UNIQUE(task_id, user_id)
```

## Эндпоинты

| Метод  | Путь                                   | Описание                              |
|--------|----------------------------------------|---------------------------------------|
| POST   | /api/v1/auth/register                  | регистрация                           |
| POST   | /api/v1/auth/login                     | логин (OAuth2 password flow)          |
| GET    | /api/v1/auth/me                        | текущий пользователь                  |
| GET    | /api/v1/tasks                          | список доступных задач (фильтры, пагинация) |
| GET    | /api/v1/tasks/overdue                  | просроченные задачи                   |
| POST   | /api/v1/tasks                          | создать задачу                        |
| GET    | /api/v1/tasks/{id}                     | получить задачу                       |
| PATCH  | /api/v1/tasks/{id}                     | обновить задачу                       |
| DELETE | /api/v1/tasks/{id}                     | удалить задачу (только владелец)      |
| POST   | /api/v1/tasks/{id}/share               | поделиться задачей (только владелец)  |
| GET    | /api/v1/tasks/{id}/shares              | список тех, с кем поделились          |
| DELETE | /api/v1/tasks/{id}/share/{user_id}     | отозвать доступ (только владелец)     |
| GET    | /health                                | проверка живости                      |