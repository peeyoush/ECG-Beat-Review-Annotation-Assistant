install:
	python -m pip install -r requirements-dev.txt

run:
	uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

test:
	pytest -q

openapi:
	python scripts/export_openapi.py
