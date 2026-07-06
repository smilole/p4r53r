# Telegram Leads CRM

Production-ready project skeleton for a Telegram Leads CRM.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, PostgreSQL, asyncpg, Pydantic Settings, Uvicorn
- Frontend: React, TypeScript, Vite, Material UI
- Infrastructure: Docker and Docker Compose

## Structure

```text
backend/
  app/
    api/
    core/
    database/
    models/
    repositories/
    schemas/
    services/
    telegram/
    websocket/
    main.py
frontend/
  src/
    components/
    pages/
    api/
    hooks/
    types/
```

## Run

```bash
docker compose up
```

Services:

- Backend: `http://localhost:8000`
- Health check: `http://localhost:8000/health`
- Frontend: `http://localhost:5173`
- PostgreSQL: `localhost:5432`

## Environment

Backend variables are documented in `backend/.env.example`. Docker Compose provides local defaults and can be overridden with a root `.env` file.
