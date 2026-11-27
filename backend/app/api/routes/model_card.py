import json
from pathlib import Path
from fastapi import APIRouter
from app.schemas.model_card import ModelCardResponse

router = APIRouter()


@router.get("/model-card", response_model=ModelCardResponse, summary="Get Model Card")
async def get_model_card() -> ModelCardResponse:
    artifact = Path(__file__).resolve().parents[2] / "model_artifacts" / "model_card.json"
    if not artifact.is_file():
        return ModelCardResponse(evaluation=None)
    payload = json.loads(artifact.read_text(encoding="utf-8"))
    # M7 owns the final model-card structure. B2 only exposes its evaluation section.
    evaluation = payload.get("evaluation") if isinstance(payload, dict) else None
    return ModelCardResponse(evaluation=evaluation)
