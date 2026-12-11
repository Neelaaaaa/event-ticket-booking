
from datetime import datetime

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.core.time import to_utc_naive, utc_now
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchParams, EventUpdate


def normalize_code(code: str) -> str:
    """Codes are stored trimmed and uppercase."""
    return code.strip().upper()


class EventService:
    def __init__(self, events: EventRepository):
        self.events = events

    def create(self, data: EventCreate) -> Event:
        code = normalize_code(data.code)
        self._ensure_code_is_free(code)
        starts_at = to_utc_naive(data.starts_at)
        self._ensure_in_future(starts_at)

        event = Event(
            code=code,
            name=data.name.strip(),
            venue=data.venue.strip(),
            category=data.category,
            starts_at=starts_at,
            price=data.price,
            seats_available=data.seats_available,
        )
        return self.events.add(event)

    def list_upcoming(self) -> list[Event]:
        return self.events.list_upcoming(now=utc_now())

    def search(self, filters: EventSearchParams) -> list[Event]:
        return self.events.search(
            now=utc_now(),
            name=filters.name,
            venue=filters.venue,
            category=filters.category,
            date_from=to_utc_naive(filters.date_from) if filters.date_from else None,
            date_to=to_utc_naive(filters.date_to) if filters.date_to else None,
            min_price=filters.min_price,
            max_price=filters.max_price,
        )

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self._get_or_raise(event_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)

        if "code" in changes:
            changes["code"] = normalize_code(changes["code"])
            self._ensure_code_is_free(changes["code"], ignore_event_id=event.id)
        if "starts_at" in changes:
            changes["starts_at"] = to_utc_naive(changes["starts_at"])
            self._ensure_in_future(changes["starts_at"])
        for text_field in ("name", "venue"):
            if text_field in changes:
                changes[text_field] = changes[text_field].strip()

        for field, value in changes.items():
            setattr(event, field, value)
        return self.events.save(event)

    def delete(self, event_id: int) -> None:
        event = self._get_or_raise(event_id)
        if self.events.has_confirmed_bookings(event.id):
            raise ConflictError(
                "Cannot delete an event that has confirmed bookings"
            )
        self.events.delete(event)

    def add_seats(self, event_id: int, seats: int) -> Event:
        self._get_or_raise(event_id)
        return self.events.add_seats(event_id, seats)

    # Private helpers

    def _get_or_raise(self, event_id: int) -> Event:
        event = self.events.get(event_id)
        if event is None:
            raise NotFoundError("Event not found")
        return event

    def _ensure_code_is_free(
        self, code: str, ignore_event_id: int | None = None
    ) -> None:
        existing = self.events.get_by_code(code)
        if existing is not None and existing.id != ignore_event_id:
            raise ConflictError("Event code already exists")

    @staticmethod
    def _ensure_in_future(starts_at: datetime) -> None:
        if starts_at <= utc_now():
            raise BadRequestError("Event date must be in the future")
