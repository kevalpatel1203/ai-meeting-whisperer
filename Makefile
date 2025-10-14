SHELL := /bin/bash

.PHONY: setup api web test format lint

setup:
	python -m venv .venv && source .venv/bin/activate && pip install -U pip

api:
	cd api && uvicorn main:app --reload

web:
	cd frontend && streamlit run streamlit_app.py

test:
	cd api && pytest -q

format:
	cd api && ruff check . --fix; black .

lint:
	cd api && ruff check .; black --check .
