COMPOSE=docker compose

.PHONY: up down build logs ps backend-shell frontend-shell migrate

up:
	$(COMPOSE) up

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

backend-shell:
	$(COMPOSE) run --rm backend sh

frontend-shell:
	$(COMPOSE) run --rm frontend sh

migrate:
	$(COMPOSE) run --rm backend alembic upgrade head
