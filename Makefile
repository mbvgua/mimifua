.PHONY: help install style seed test dev prod

# default target when you just run "make"
.DEFAULT_GOAL: help

help:
	@echo "------------------------------------------------------------------"
	@echo " MimiFua Webapp Makefile"
	@echo "------------------------------------------------------------------"
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  help     : Show this help message."
	@echo "  install  : Install dependencies from requirements.txt."
	@echo "  style    : Compile SCSS once into src/static/css/main.css."
	@echo "  watch    : Recompile SCSS while you edit."
	@echo "  seed     : Create the demo account in the local database."
	@echo "  test     : Run the pytest test suite."
	@echo "  dev      : Run the app with live reload."
	@echo "  prod     : Run the app without reload."
	@echo "------------------------------------------------------------------"

install:
	@echo "Installing project dependencies..."
	@python -m pip install -r requirements.txt

style:
	@echo "Compiling styles..."
	@sass src/static/scss/main.scss src/static/css/main.css --no-source-map --style=expanded

watch:
	@sass --watch src/static/scss/main.scss:src/static/css/main.css --no-source-map

seed:
	@echo "Creating the demo accounts..."
	@python -m scripts.seed

test:
	@echo "Running the test suite..."
	@pytest tests/ -v

dev:
	@echo "Starting the development server..."
	@fastapi dev src/main.py

prod:
	@echo "Starting the production server..."
	@fastapi run src/main.py
