# Backend

FastAPI backend for Telegram Leads CRM.

## Configuration

Configuration is centralized in `app/core/config.py` and loaded through `pydantic-settings` from environment variables and `.env`.

Use `.env.example` as the local template:

```bash
cp .env.example .env
```

Settings are grouped into application, database, Telegram placeholder, logging, and frontend sections. Change `APP_ENV`, `DEBUG`, `LOG_LEVEL`, `DATABASE_URL`, and CORS values in `.env` or through your shell environment.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

With Docker from the repository root:

```bash
docker compose up --build
```

Health check:

```bash
curl http://localhost:8000/health
```

The health endpoint returns the application name, version, environment, uptime, and live PostgreSQL status.

## Database migrations

Alembic is configured for SQLAlchemy async engines. Run commands from the `backend` directory:

```bash
alembic upgrade head
```
