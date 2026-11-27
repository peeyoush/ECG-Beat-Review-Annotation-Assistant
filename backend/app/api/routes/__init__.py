from fastapi import APIRouter
from app.api.routes import beats, classes, export, health, model_card, records, signal, timeline

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(classes.router, tags=["classes"])
api_router.include_router(records.router, tags=["records"])
api_router.include_router(beats.router, tags=["beats"])
api_router.include_router(signal.router, tags=["signal"])
api_router.include_router(timeline.router, tags=["timeline"])
api_router.include_router(export.router, tags=["export"])
api_router.include_router(model_card.router, tags=["model-card"])
