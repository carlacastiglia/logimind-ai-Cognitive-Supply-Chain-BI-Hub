.PHONY: up down build seed models logs clean setup help

DOCKER_COMPOSE = docker compose

help:
	@echo "LogiMind AI — Comandos disponibles:"
	@echo "  make setup    → Levanta servicios + pull modelos + seed de datos"
	@echo "  make up       → Levanta todos los contenedores"
	@echo "  make down     → Detiene contenedores"
	@echo "  make build    → Reconstruye imagen del API"
	@echo "  make seed     → Ejecuta el generador de datos sintéticos"
	@echo "  make models   → Descarga modelos Ollama (nomic-embed-text + llama3.2:1b)"
	@echo "  make logs     → Tail logs del microservicio API"
	@echo "  make clean    → Elimina contenedores Y volúmenes (destruye datos)"

up:
	$(DOCKER_COMPOSE) up -d

down:
	$(DOCKER_COMPOSE) down

build:
	$(DOCKER_COMPOSE) build --no-cache api

models:
	@echo "→ Pulling modelos Ollama (puede tardar varios minutos)..."
	bash scripts/setup_models.sh

seed:
	@echo "→ Generando datos sintéticos..."
	@cd database && \
		if [ ! -d ".venv" ]; then python3 -m venv .venv; fi && \
		.venv/bin/pip install -q -r requirements.txt && \
		.venv/bin/python seed_logistics.py

logs:
	$(DOCKER_COMPOSE) logs -f api

clean:
	$(DOCKER_COMPOSE) down -v --remove-orphans

setup: up
	@echo "→ Esperando que los servicios estén listos (20s)..."
	@sleep 20
	$(MAKE) models
	$(MAKE) seed
	@echo ""
	@echo "✅ Setup completo. API disponible en http://localhost:8000/docs"
