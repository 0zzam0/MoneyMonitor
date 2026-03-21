PYTHON ?= python3

.PHONY: setup dev lint test

setup:
	$(PYTHON) -m pip install \
		alembic \
		apscheduler \
		fastapi \
		httpx \
		"psycopg[binary]" \
		pydantic-settings \
		pytest \
		pytest-cov \
		ruff \
		sqlalchemy \
		"uvicorn[standard]"

dev:
	$(PYTHON) -m uvicorn app.main:app --reload

lint:
	$(PYTHON) -m ruff check src tests

test:
	$(PYTHON) -m pytest -q
