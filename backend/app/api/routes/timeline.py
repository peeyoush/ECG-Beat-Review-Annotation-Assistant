from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.timeline import TimelineResponse
from app.schemas.errors import ErrorResponse
from app.services.timeline_service import get_timeline

router = APIRouter()


@router.get("/records/{record_id}/timeline", response_model=TimelineResponse, summary="Get Timeline", responses={404: {"model": ErrorResponse}})
def get_record_timeline(record_id: UUID, session: Session = Depends(get_db)) -> TimelineResponse:
    return get_timeline(session, record_id)
