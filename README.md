# fastapi-async-service

Async FastAPI service backed by PostgreSQL 16.

## Run locally

```sh
uv sync
cp .env.example .env
docker run -d --name app-db -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=app postgres:16
uv run alembic upgrade head
uv run fastapi dev
```

- `GET /health`: liveness
- `GET /health/ready`: readiness (503 if the database is unreachable)

## Checks

```sh
uv run ruff check .
uv run mypy
uv run pytest   # starts a throwaway Postgres container, or set TEST_DATABASE_URL
```

See `CLAUDE.md` for project conventions.
