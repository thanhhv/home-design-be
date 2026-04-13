.PHONY: install install-dev run dev lint format test

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

run:
	uvicorn app.main:app --host 0.0.0.0 --port 3010

dev:
	uvicorn app.main:app --host 0.0.0.0 --port 3010 --reload --log-level debug

lint:
	ruff check app/

format:
	ruff format app/

test:
	pytest tests/ -v
