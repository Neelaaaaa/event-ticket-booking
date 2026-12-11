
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

    def get(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def mark_cancelled(self, booking_id: int) -> bool:
        """Flips confirmed -> cancelled in one statement. Returns False if it was
        already cancelled, so two cancel clicks at once can't return seats twice.
        Does NOT commit."""
        result = self.db.execute(
            update(Booking)
            .where(
                Booking.id == booking_id,
                Booking.status == BookingStatus.CONFIRMED,
            )
            .values(status=BookingStatus.CANCELLED)
            .execution_options(synchronize_session=False)
        )
        return result.rowcount == 1

    def save(self, booking: Booking) -> Booking:
        self.db.commit()
        self.db.refresh(booking)
        self.db.refresh(booking.event)
        return booking
