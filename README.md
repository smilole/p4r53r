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

Backend configuration is centralized in `backend/app/core/config.py` and loaded with `pydantic-settings` from environment variables and `.env`.

Settings are grouped into logical sections:

- Application: `APP_NAME`, `APP_ENV`, `DEBUG`, `API_PREFIX`, `HOST`, `PORT`, `CORS_ORIGINS`, `VERSION`
- Database: `DATABASE_URL`, `POOL_SIZE`, `MAX_OVERFLOW`, `POOL_TIMEOUT`
- Telegram placeholders: `API_ID`, `API_HASH`, `SESSION_NAME`, `DEVICE_MODEL`, `SYSTEM_VERSION`, `APP_VERSION`, `LANG_CODE`, `SYSTEM_LANG_CODE`
- Logging: `LOG_LEVEL`
- Frontend: `FRONTEND_URL`

Docker Compose provides local defaults and can be overridden with a root `.env` file. For backend-only local development, copy `backend/.env.example` to `backend/.env` and edit values there.

To change environments, set `APP_ENV` and related values before starting the project:

```bash
APP_ENV=production DEBUG=false docker compose up --build
```

The backend exposes `/health`, which returns application metadata, uptime, and a live PostgreSQL connectivity check.
