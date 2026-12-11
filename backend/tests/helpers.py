
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.core.time import utc_now
from app.models.event import Event, EventCategory


def days_from_now_iso(days: float) -> str:
    """A date N days from now (negative = in the past), as an ISO string for JSON."""
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def event_payload(**overrides) -> dict:
    payload = {
        "code": "EVT-001",
        "name": "Coldplay Live",
        "venue": "Bangalore Palace",
        "category": "concert",
        "starts_at": days_from_now_iso(10),
        "price": 2500,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client, headers, **overrides):
    return client.post("/api/events", json=event_payload(**overrides), headers=headers)


def insert_past_event(db_session, code: str = "PAST-001", name: str = "Old Show") -> Event:
    """The API refuses past events, so we put one straight into the DB for testing."""
    event = Event(
        code=code,
        name=name,
        venue="Old Hall",
        category=EventCategory.CONCERT,
        starts_at=utc_now() - timedelta(days=1),
        price=Decimal("100"),
        seats_available=10,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event

def book(client, headers, event_id: int, tickets):
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers,
    )


def seats_left(client, headers, event_id: int) -> int:
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)
