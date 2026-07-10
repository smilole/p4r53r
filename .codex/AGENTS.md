# Project Instructions for Codex Agent

## Project Overview

This project is a Telegram Lead CRM system.

Purpose:

- collect messages from Telegram chats and channels;
- detect potential SEO leads;
- store messages and leads in PostgreSQL;
- provide a web interface for reviewing and responding.

The project consists of:

- backend: FastAPI + SQLAlchemy + PostgreSQL
- frontend: React
- Telegram integration: Telethon
- background workers for message processing


# General Rules

Before making any changes:

1. Inspect the existing codebase.
2. Understand current architecture.
3. Search for existing implementations.
4. Do not duplicate functionality.

Never rewrite working modules without a strong reason.


# Backend Architecture

The main backend code is located in:

backend/app/


Structure:

backend/app/

    api/
        FastAPI routes

    core/
        configuration
        logging
        middleware
        exceptions

    database/
        SQLAlchemy setup

    models/
        database models

    repositories/
        database access layer

    services/
        business logic

    telegram/
        Telegram client and collectors

    websocket/
        realtime updates


Do not place business logic inside API routers.

API routers should only:

- validate input;
- call services;
- return responses.


# Database Rules

Database:

PostgreSQL

ORM:

SQLAlchemy 2.x


Rules:

- All schema changes require Alembic migrations.
- Never modify database tables without migrations.
- Do not put raw SQL in business logic.
- Use repositories for database operations.


# Models

Models are located in:

backend/app/models/


Before changing models:

1. Check existing relationships.
2. Check existing migrations.
3. Create a migration.


# Configuration

All secrets and environment variables must be loaded from:

backend/app/core/config.py


Never hardcode:

- API keys
- passwords
- tokens
- Telegram credentials


Use:

.env

.env.example


# Telegram Integration

Telegram code belongs only here:

backend/app/telegram/


Do not put Telegram logic into:

- API routers
- repositories
- models


Telegram processing flow:

Telegram
    |
    v
Collector
    |
    v
Normalizer
    |
    v
Classifier
    |
    v
Repository
    |
    v
Database


# Lead Classification

Lead detection belongs to:

backend/app/services/


Classifier should:

- receive message text;
- analyze intent;
- return structured result.


Do not mix:

- Telegram API code;
- database code;
- classification logic.


# Code Quality

Use:

- type hints;
- async where appropriate;
- clear naming;
- small functions.


Avoid:

- print()
- duplicated code
- global mutable state


Use logging instead.


# Testing Requirements

After significant changes:

Run:

- syntax checks;
- application startup;
- Docker build;
- database migrations.


Before finishing a task:

Report:

- changed files;
- created files;
- migrations;
- tests performed;
- remaining issues.


# Change Discipline

Do not:

- change unrelated files;
- remove old code without checking references;
- introduce new frameworks without approval;
- restructure folders without discussion.


When unsure:

ask before making architectural changes.

# Git Discipline

After completing every task:

1. Run `git status` to review changed files.
2. Stage only files relevant to the completed task (`git add <files>`), 
   never `git add .` blindly.
3. Commit with a short, descriptive message summarizing the task 
   (e.g. "Add reply history endpoint and LeadService.get_replies").
4. Push to the current branch: `git push`.

Do not commit:
- Generated files (__pycache__, .pyc, node_modules)
- Local .env files with secrets
- Files unrelated to the current task

If a commit would include unrelated changes (e.g. leftover files from a 
previous incomplete task), flag this instead of committing blindly.