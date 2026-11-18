# not to be confused with real files
.PHONY: help install style seed dev prod lint update-deps test

# default target when you just run "make"
.DEFAULT_GOAL: help
PROJECT=Mimifua Makefile

help: ## Show this help message
	@command -v awk >/dev/null 2>&1 || { \
		printf >&2 '%s\n' "awk not found. Install gawk: https://www.gnu.org/software/gawk/"; \
		exit 1; \
	}
	@awk 'BEGIN { \
			FS = ":.*##"; \
			printf "$(PROJECT)\n"; \
			printf "\nUsage:\n  make \033[36m<target>\033[0m\n\n"; \
		} \
		/^##@/ { \
			line = $$0; \
			sub(/^##@[ \t]*/, "", line); \
			printf "\n\033[1m%s\033[0m\n", line; \
			next; \
		} \
		/^[a-zA-Z0-9_%\/.$$()-]+:.*##/ { \
			found = 1; \
			desc = $$2; \
			gsub(/^[ \t]+|[ \t]+$$/, "", desc); \
			printf "  \033[36m%-24s\033[0m %s\n", $$1, desc; \
		} \
		END { if (!found) printf "  (no documented targets)\n"; }' \
		$(MAKEFILE_LIST)

install: ## Install project dependencies
	echo "Installing project dependencies..."
	@pip install -r requirements.txt

style: install ## Run application styling script
	echo "Running the application styling script..."
	python -m scripts.styling --watch --no-source-map --style=expanded

seed: ## Run the application seed database
	echo "Running the application seed database script..."
	python -m scripts.seed --demo

migrations: install ## Run database migrations with alembic
	echo "Running database migrations with alembic..."
	alembic upgrade head

test: install ## Run test suite
	echo "Running application test suit..."
	pytest tests/ -v

dev: ## Start local development server
	@echo "Starting local development server with live reloads..."
	fastapi dev src/main.py

prod: ## Start production server
	@echo "Starting production server..."
	fastapi run src/main.py
