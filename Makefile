.PHONY: install-backend install-frontend run-backend run-frontend test lint migrate

install-backend:
	cd backend && python -m venv .venv && .venv/Scripts/pip install -e ".[dev]"

install-frontend:
	cd frontend && npm install

run-backend:
	cd backend && .venv/Scripts/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev

test:
	cd backend && .venv/Scripts/pytest -q

lint:
	cd backend && .venv/Scripts/ruff check .
	cd frontend && npm run lint

migrate:
	cd backend && .venv/Scripts/alembic upgrade head

grade:
	cd backend && .venv/Scripts/python scripts/grade.py --manual $(MANUAL) --submission $(SUBMISSION) --persona $(PERSONA)
