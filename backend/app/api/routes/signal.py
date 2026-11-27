from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.signal import SignalResponse
from app.schemas.errors import ErrorResponse
from app.services.signal_service import get_signal_window

router = APIRouter()


@router.get("/records/{record_id}/signal", response_model=SignalResponse, summary="Get Signal", responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def get_signal(
    record_id: UUID,
    start_sec: float = Query(0, ge=0),
    end_sec: float | None = Query(None, ge=0),
    max_points: int = Query(4000, ge=2),
    session: Session = Depends(get_db),
) -> SignalResponse:
    return get_signal_window(session, record_id, start_sec, end_sec, max_points)
