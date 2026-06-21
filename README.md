# FastAPI Clean Architecture Starter

A small FastAPI starter for building APIs with clean architecture. It includes
one sample feature, `country`, so you can copy the pattern when adding your own
features.

## What Is Included

- FastAPI app setup with CORS and global exception handlers.
- SQLAlchemy session provider and database config.
- A runnable `country` CRUD feature organized by clean architecture layers:
  - `domain`: entity
  - `application`: service and repository interface
  - `infrastructure`: SQLAlchemy model, repository, mappers
  - `api`: routes, schemas, dependency wiring, request/response mappers
- SQLite by default for quick local development.
- Optional PostgreSQL dev database via Docker Compose.

## Run Locally

```bash
uv sync
cp .env.example .env
uv run fastapi dev app/main.py
```

Open:

- `GET http://127.0.0.1:8000/health`
- `GET http://127.0.0.1:8000/docs`
- `GET http://127.0.0.1:8000/v1/countries`

## Use PostgreSQL

```bash
docker compose -f docker-compose-dev.yaml up -d
```

Then set this in `.env`:

```bash
DATABASE_URL="postgresql+psycopg2://starter:starter@localhost:5432/starter"
```

## Add A New Feature

Copy `app/features/country` to `app/features/<feature_name>` and update:

- imports
- entity fields
- SQLAlchemy model
- repository methods
- API schemas and routes
- router registration in `app/main.py`

Keep business rules in `application`, persistence in `infrastructure`, and HTTP
details in `api`.

## Test

```bash
uv run pytest
```

The test suite covers:

- architecture dependency boundaries
- country API behavior
- country application service behavior
- country repository persistence behavior
- request/response and infrastructure mappers
