.PHONY: help up-db down restart reset fresh install install-dev test check-connection check-schema query clean format lint logs-db

.DEFAULT_GOAL := help

COMPOSE = docker-compose --profile with-db

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

up-db:  ## Start PostgreSQL database
	@echo "Starting database..."
	@$(COMPOSE) up -d postgres
	@echo "✓ Database started. Use 'make logs-db' to view logs."

down:  ## Stop database
	@$(COMPOSE) down

restart:  ## Restart database
	@$(COMPOSE) restart

reset:  ## Reset database (removes all data, with confirmation)
	@echo "⚠️  This will delete all database data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(COMPOSE) down -v; \
		echo "✓ Database reset. Run 'make up-db' to start fresh."; \
	fi

fresh:  ## Reset database and start with sample data
	@echo "Resetting database and starting fresh..."
	@$(COMPOSE) down -v 2>/dev/null || true
	@$(COMPOSE) up -d
	@echo "✓ Fresh database created with sample data!"
	@echo "  Use 'make logs-db' to view initialization logs"
	@echo "  Use 'make check-schema' to verify tables"

logs-db:  ## View database logs
	@$(COMPOSE) logs -f postgres

install:  ## Install Python dependencies
	uv sync

install-dev:  ## Install with development dependencies
	uv sync --all-extras

check-connection:  ## Test database connection
	uv run python scripts/check_connection.py

check-schema:  ## View database schema
	uv run python scripts/check_schema.py

query:  ## Run a test query (use QUERY='SELECT...')
	@if [ -z "$(QUERY)" ]; then \
		uv run python scripts/check_query.py "SELECT 1 as test"; \
	else \
		uv run python scripts/check_query.py "$(QUERY)"; \
	fi

format:  ## Format code with black
	uv run black src/

lint:  ## Lint code with ruff
	uv run ruff check src/

clean:  ## Clean up containers, volumes, and Python cache
	$(COMPOSE) down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .venv
