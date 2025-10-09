# Blacklake Makefile

# --- Compose wrapper ---
PROJECT ?= blacklake
COMPOSE ?= docker compose
PROFILES ?= db,storage,search,app
COMPOSE_ARGS = --project-name $(PROJECT) --env-file .env

.PHONY: help install test test-unit test-integration test-all lint typecheck format clean docs
.PHONY: up up-core up-app up-all up-monitoring up-search down logs ps restart backup smoke clean

help: ## Show this help message
	@echo "Available commands:"
	@echo "Compose targets:"
	@echo "  up-core        Start db+storage profiles"
	@echo "  up-app         Start app profile (api+migrate)"
	@echo "  up-search      Start search profile (solr)"
	@echo "  up-monitoring  Start monitoring stack"
	@echo "  up-all         Start db,storage,search,app,monitoring"
	@echo "  down           Stop all"
	@echo "  logs           Tail logs"
	@echo "  ps             Show status"
	@echo "  backup         Run pgBackrest full backup and register in blacklake"
	@echo "  smoke          DB infra smoke test with failover"
	@echo "  clean          Remove volumes"
	@echo ""
	@echo "Development targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install blacklake in development mode
	pip install -e ".[dev,server,docs]"

test-unit: ## Run unit tests only
	pytest -m unit -v

test-integration: ## Run integration tests (requires docker-compose)
	./scripts/test-integration.sh

test-all: ## Run all tests
	pytest -v

test: test-unit ## Run tests (default: unit tests only)

lint: ## Run linting
	ruff check src/ tests/
	ruff format --check src/ tests/

format: ## Format code
	ruff format src/ tests/
	ruff check --fix src/ tests/

typecheck: ## Run type checking
	mypy src/blacklake

clean: ## Clean up build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf site/

docs: ## Build documentation
	mkdocs build

docs-serve: ## Serve documentation locally
	mkdocs serve

docs-deploy: ## Deploy documentation to GitHub Pages
	mkdocs gh-deploy

# Development helpers
dev-setup: install ## Set up development environment
	pre-commit install

dev-test: test-unit lint typecheck ## Run all development checks

# --- Compose targets ---
up: ## Start services with specified profiles
	$(COMPOSE) $(COMPOSE_ARGS) --profile $(PROFILES) up -d

up-core: ## Start db+storage profiles
	$(COMPOSE) $(COMPOSE_ARGS) --profile db --profile storage up -d

up-app: ## Start app profile (api+migrate)
	$(COMPOSE) $(COMPOSE_ARGS) --profile app up -d

up-search: ## Start search profile (solr)
	$(COMPOSE) $(COMPOSE_ARGS) --profile search up -d

up-monitoring: ## Start monitoring stack
	$(COMPOSE) $(COMPOSE_ARGS) --profile monitoring up -d

up-all: ## Start db,storage,search,app,monitoring
	$(COMPOSE) $(COMPOSE_ARGS) \
	  --profile db --profile storage --profile search --profile app --profile monitoring up -d

down: ## Stop all services
	$(COMPOSE) $(COMPOSE_ARGS) down

logs: ## Tail logs
	$(COMPOSE) $(COMPOSE_ARGS) logs -f --tail=200

ps: ## Show service status
	$(COMPOSE) $(COMPOSE_ARGS) ps

restart: ## Restart all services
	$(COMPOSE) $(COMPOSE_ARGS) restart

backup: ## Run pgBackrest full backup and register in blacklake
	$(COMPOSE) $(COMPOSE_ARGS) --profile backup run --rm backup-cron /usr/local/bin/backup.sh

smoke: ## DB infra smoke test with failover
	bash scripts/test-db-infrastructure.sh

clean: ## Remove volumes and containers
	$(COMPOSE) $(COMPOSE_ARGS) down -v

# Legacy Docker helpers (deprecated)
docker-up: ## Start services with docker-compose (deprecated: use up-core)
	@echo "Warning: docker-up is deprecated. Use 'make up-core' instead."
	$(COMPOSE) $(COMPOSE_ARGS) --profile db --profile storage up -d

docker-down: ## Stop services (deprecated: use down)
	@echo "Warning: docker-down is deprecated. Use 'make down' instead."
	$(COMPOSE) $(COMPOSE_ARGS) down

docker-logs: ## Show service logs (deprecated: use logs)
	@echo "Warning: docker-logs is deprecated. Use 'make logs' instead."
	$(COMPOSE) $(COMPOSE_ARGS) logs -f

# CI helpers
ci-test: ## Run tests as in CI
	pytest -m unit --cov=blacklake --cov-report=xml --cov-report=term -v

ci-lint: ## Run linting as in CI
	ruff check src/
	ruff format --check src/

ci-typecheck: ## Run type checking as in CI
	mypy src/blacklake
