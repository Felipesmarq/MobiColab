# Atalhos do MobiColab. `make` sozinho lista os comandos.
.DEFAULT_GOAL := ajuda
.PHONY: ajuda up down logs dados admin testes dev dev-dados dev-admin

# Ambiente local sem Docker: SQLite em dados/externos/ (fora do git).
DEV := SECRET_KEY=dev DEBUG=1 DATABASE_URL=sqlite:///dados/externos/dev.sqlite3 PAINEL_URL=http://localhost:8501 SITE_URL=http://localhost:8000

ajuda: ## Lista os comandos
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

up: ## Sobe banco, site e painel no Docker, já com os dados de demonstração
	docker compose up -d --build --wait
	@echo ""
	@echo "  Site:   http://localhost:8000"
	@echo "  Admin:  http://localhost:8000/admin/   (crie o usuário com: make admin)"
	@echo "  Painel: http://localhost:8501"

down: ## Para tudo (os dados do banco continuam no volume)
	docker compose down

logs: ## Acompanha os logs do site e do painel
	docker compose logs -f web painel

dados: ## Gera de novo os dados mockados até hoje e atualiza o painel (Docker)
	docker compose exec web python manage.py preparar_demo --forcar

admin: ## Cria um usuário administrador (Docker)
	docker compose exec web python manage.py createsuperuser

testes: ## Roda os testes dentro do Docker
	docker compose exec web pytest

dev: dev-dados ## Sobe site e painel sem Docker (SQLite local); Ctrl+C para os dois
	@echo "  Site: http://localhost:8000   Painel: http://localhost:8501"
	@$(DEV) uv run --group dashboard streamlit run dados/dashboard/app.py --server.headless true & PAINEL=$$!; \
	trap 'kill $$PAINEL 2>/dev/null' EXIT INT TERM; \
	$(DEV) uv run python manage.py runserver

dev-dados: ## Prepara o banco local e os dados de demonstração (sem Docker)
	@$(DEV) uv run python manage.py migrate --noinput -v0
	@$(DEV) uv run python manage.py preparar_demo

dev-admin: ## Cria um usuário administrador no banco local (sem Docker)
	@$(DEV) uv run python manage.py createsuperuser
