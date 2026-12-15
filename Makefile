.PHONY: install dev cli ui api telegram test lint format docker-up docker-down backup

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

cli:
	python -m src.main

ui:
	streamlit run src/ui_streamlit.py

api:
	uvicorn src.integrations.fastapi_server:app --reload --host 0.0.0.0 --port 8000

telegram:
	python -m src.integrations.telegram_bot

test:
	pytest -v --cov=src

lint:
	ruff check src tests

format:
	ruff format src tests

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

backup:
	python -m scripts.backup_config
