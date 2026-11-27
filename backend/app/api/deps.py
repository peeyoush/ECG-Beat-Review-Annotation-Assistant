"""FastAPI dependencies for the frozen M7 model and database session."""
from __future__ import annotations

from functools import lru_cache
from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.io.validators import IngestionError
from app.ml.m7_pipeline import create_m7_pipeline
from app.ml.pipeline import Pipeline
from app.storage.cleanup import cleanup_expired_records
from app.storage.database import get_session_factory


@lru_cache(maxsize=1)
def get_model_pipeline() -> Pipeline:
    settings = get_settings()
    try:
        return create_m7_pipeline(settings.model_artifact_path)
    except Exception as exc:
        # No fallback to StubPipeline is allowed after M7 integration.
        raise IngestionError(
            "MODEL_NOT_LOADED",
            503,
            "The frozen M7 model could not be loaded. Check the artifact file and pinned dependencies.",
            {"reason": str(exc)},
        ) from exc


def get_db() -> Generator[Session, None, None]:
    factory = get_session_factory()
    with factory() as session:
        # Expired records are removed opportunistically on every DB-backed request.
        cleanup_expired_records(session)
        yield session
