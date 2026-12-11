
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.booking import Booking, BookingStatus


class BookingRepository:
    """The only place that reads and writes the bookings table."""

    def __init__(self, db: Session):
        self.db = db

    def add(self, booking: Booking) -> Booking:
        """Commits the booking AND any seat change made earlier in the same session,
        so both are saved together or not at all."""
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        self.db.refresh(booking.event)
        return booking

    def list_for_user(self, user_id: int) -> list[Booking]:
        stmt = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(stmt))
