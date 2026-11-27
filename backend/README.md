# ECG Beat Review Backend

Educational ECG beat review and annotation assistance. **Not for clinical use or diagnosis.**

## Run locally (Windows CMD)

From this `backend` folder:

```cmd
call .venv\Scripts\activate.bat
python -m uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/api/v1/docs
- Health: http://127.0.0.1:8000/api/v1/health

## Database

The application uses PostgreSQL. Connection settings are read from `backend/.env`.
Run `python -m scripts.init_db` only when creating the database schema for a new setup or after an approved schema change.

## Model

The frozen M7 model is `app/model_artifacts/m7_final_ecg_pipeline.joblib`.
Its runtime dependencies are pinned in `requirements.txt`. Do not replace the artifact or change those versions without revalidating the model.

## Input and workflow

Upload a signal CSV with the MLII lead and its matching annotation text file. The backend builds beat windows and features, returns model predictions and review flags, stores records and human corrections in PostgreSQL, and supports CSV/JSON exports. Records are retained for seven days.

## Verify changes

```cmd
python -m pytest -q
```
