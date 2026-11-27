from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.api.deps import get_model_pipeline
from app.core.config import get_settings
from app.ml.pipeline import Pipeline
from app.schemas.common import HealthResponse, ModelRuntimeInfo

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Health")
async def health(pipeline: Pipeline = Depends(get_model_pipeline)) -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        api_version=settings.api_version,
        time_utc=datetime.now(timezone.utc).isoformat(),
        model=ModelRuntimeInfo(
            loaded=True,
            version=pipeline.version,
            is_stub=pipeline.is_stub,
            calibrated=pipeline.calibrated,
            confidence_threshold=pipeline.confidence_threshold,
        ),
    )
