PYTHON ?= python3

.PHONY: setup dev lint test

setup:
	$(PYTHON) -m pip install -e ".[dev]"
	npm install

dev:
	PYTHONPATH=src $(PYTHON) -m uvicorn app.main:app --reload

lint:
	$(PYTHON) -m ruff check src tests
	npm run typecheck

test:
	$(PYTHON) -m pytest -q
	npm run test:ui
