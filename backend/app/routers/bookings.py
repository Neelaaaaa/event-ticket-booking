
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.routers.deps import get_current_user
from app.schemas.booking import BookingCreate, BookingOut
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db), EventRepository(db))


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingOut,
    status_code=status.HTTP_201_CREATED,
)
def book_tickets(
    event_id: int,
    data: BookingCreate,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.book(user, event_id, data.tickets)


@router.get("/api/bookings/me", response_model=list[BookingOut])
def my_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.list_for_user(user)


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.cancel(user, booking_id)
