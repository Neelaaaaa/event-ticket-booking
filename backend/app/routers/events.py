
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.repositories.event_repository import EventRepository
from app.routers.deps import require_admin
from app.schemas.event import EventCreate, EventOut
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(EventRepository(db))


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(
    data: EventCreate,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.create(data)
