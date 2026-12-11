
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.repositories.event_repository import EventRepository
from app.routers.deps import get_current_user, require_admin
from app.schemas.event import (
    EventCreate,
    EventOut,
    EventSearchParams,
    EventUpdate,
    SeatsAdd,
)
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(EventRepository(db))


@router.get("", response_model=list[EventOut])
def list_upcoming_events(
    _: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.list_upcoming()


@router.get("/search", response_model=list[EventOut])
def search_events(
    filters: Annotated[EventSearchParams, Query()],
    _: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.search(filters)


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(
    data: EventCreate,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.create(data)


@router.put("/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    data: EventUpdate,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.update(event_id, data)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
) -> None:
    service.delete(event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(
    event_id: int,
    data: SeatsAdd,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.add_seats(event_id, data.seats)
