
from datetime import datetime
from decimal import Decimal

from sqlalchemy import delete as sql_delete
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.booking import Booking, BookingStatus
from app.models.event import Event, EventCategory


class EventRepository:
    """The only place that reads and writes the events table."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_by_code(self, code: str) -> Event | None:
        return self.db.scalar(select(Event).where(Event.code == code))

    def add(self, event: Event) -> Event:
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_upcoming(self, now: datetime) -> list[Event]:
        stmt = select(Event).where(Event.starts_at > now).order_by(Event.starts_at)
        return list(self.db.scalars(stmt))

    def search(
        self,
        now: datetime,
        name: str | None = None,
        venue: str | None = None,
        category: EventCategory | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[Event]:
        """Each filter is added only if it was given. Past events are never returned."""
        stmt = select(Event).where(Event.starts_at > now)
        if name:
            stmt = stmt.where(Event.name.ilike(f"%{name}%"))
        if venue:
            stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
        if category:
            stmt = stmt.where(Event.category == category)
        if date_from:
            stmt = stmt.where(Event.starts_at >= date_from)
        if date_to:
            stmt = stmt.where(Event.starts_at <= date_to)
        if min_price is not None:
            stmt = stmt.where(Event.price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Event.price <= max_price)
        return list(self.db.scalars(stmt.order_by(Event.starts_at)))

    def save(self, event: Event) -> Event:
        self.db.commit()
        self.db.refresh(event)
        return event

    def has_confirmed_bookings(self, event_id: int) -> bool:
        stmt = (
            select(Booking.id)
            .where(
                Booking.event_id == event_id,
                Booking.status == BookingStatus.CONFIRMED,
            )
            .limit(1)
        )
        return self.db.scalar(stmt) is not None

    def delete(self, event: Event) -> None:
        """Removes the event and its cancelled booking records together."""
        self.db.execute(sql_delete(Booking).where(Booking.event_id == event.id))
        self.db.delete(event)
        self.db.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        """Adds seats in ONE database statement to avoid losing simultaneous updates."""
        self.db.execute(
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )
        self.db.commit()
        event = self.get(event_id)
        self.db.refresh(event)
        return event

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool:
        """Reserves seats only if enough are available, in one SQL statement.

        If two people race for the last seat, the database lets only one win.
        Does NOT commit: the booking service commits this with the booking.
        """
        result = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
            .execution_options(synchronize_session=False)
        )
        return result.rowcount == 1

    def release_seats(self, event_id: int, tickets: int) -> None:
        """Gives seats back in one SQL statement. Does NOT commit (the caller does)."""
        self.db.execute(
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + tickets)
            .execution_options(synchronize_session=False)
        )
