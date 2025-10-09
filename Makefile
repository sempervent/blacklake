# Blacklake Makefile

.PHONY: help install test test-unit test-integration test-all lint typecheck format clean docs

help: ## Show this help message
	@echo "Available commands:"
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

# Docker helpers
docker-up: ## Start services with docker-compose
	docker-compose up -d

docker-down: ## Stop services
	docker-compose down -v

docker-logs: ## Show service logs
	docker-compose logs -f

# CI helpers
ci-test: ## Run tests as in CI
	pytest -m unit --cov=blacklake --cov-report=xml --cov-report=term -v

ci-lint: ## Run linting as in CI
	ruff check src/
	ruff format --check src/

ci-typecheck: ## Run type checking as in CI
	mypy src/blacklake
