# Backend

FastAPI backend skeleton for Telegram Leads CRM.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Health check:

```bash
curl http://localhost:8000/health
```

## Database migrations

Alembic is configured for SQLAlchemy async engines. Run commands from the `backend` directory:

```bash
alembic revision --autogenerate -m "initial"
alembic upgrade head
```
