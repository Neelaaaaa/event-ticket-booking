
from datetime import datetime

from app.core.exceptions import BadRequestError, ConflictError
from app.core.time import to_utc_naive, utc_now
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchParams


def normalize_code(code: str) -> str:
    """Codes are stored trimmed and uppercase, so 'evt-1' and 'EVT-1' count as the same code."""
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

    # ---------- private helpers ----------

    def _ensure_code_is_free(self, code: str, ignore_event_id: int | None = None) -> None:
        existing = self.events.get_by_code(code)
        if existing is not None and existing.id != ignore_event_id:
            raise ConflictError("Event code already exists")

    @staticmethod
    def _ensure_in_future(starts_at: datetime) -> None:
        if starts_at <= utc_now():
            raise BadRequestError("Event date must be in the future")
