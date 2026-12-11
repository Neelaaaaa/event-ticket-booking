
from datetime import timedelta

import pytest

from app.core.time import utc_now
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from tests.helpers import book, create_event, insert_past_event, seats_left


# ---------- Booking tickets ----------


def test_user_can_book_tickets(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, price=2500, seats_available=100).json()["id"]

    response = book(client, user_headers, event_id, 2)

    assert response.status_code == 201
    body = response.json()
    assert body["tickets"] == 2
    assert body["total_price"] == 5000
    assert body["status"] == "confirmed"
    assert body["event"]["id"] == event_id
    assert "booked_at" in body
    assert seats_left(client, user_headers, event_id) == 98


def test_booking_requires_login(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.post(f"/api/events/{event_id}/book", json={"tickets": 1})

    assert response.status_code == 401


@pytest.mark.parametrize("bad_tickets", [0, -1, 2.5, "2", None])
def test_invalid_ticket_count_is_rejected_and_seats_do_not_change(
    client, admin_headers, user_headers, bad_tickets
):
    event_id = create_event(client, admin_headers, seats_available=100).json()["id"]

    response = book(client, user_headers, event_id, bad_tickets)

    assert response.status_code == 422
    assert seats_left(client, user_headers, event_id) == 100


def test_booking_more_tickets_than_available_is_rejected(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=5).json()["id"]

    response = book(client, user_headers, event_id, 6)

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough seats available"
    assert seats_left(client, user_headers, event_id) == 5


def test_user_can_book_exactly_all_remaining_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=5).json()["id"]

    response = book(client, user_headers, event_id, 5)

    assert response.status_code == 201
    assert seats_left(client, user_headers, event_id) == 0


def test_sold_out_event_cannot_be_booked(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=0).json()["id"]

    response = book(client, user_headers, event_id, 1)

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough seats available"


def test_past_event_cannot_be_booked(client, user_headers, db_session):
    past_event = insert_past_event(db_session)

    response = book(client, user_headers, past_event.id, 1)

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot book an event that has already started"


def test_booking_unknown_event_returns_404(client, user_headers):
    response = book(client, user_headers, 999, 1)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_last_seat_can_only_be_reserved_once(client, admin_headers, db_session):
    """Two people racing for the last seat: the database lets only one win."""
    event_id = create_event(client, admin_headers, seats_available=1).json()["id"]
    repo = EventRepository(db_session)
    event = repo.get(event_id)

    first_try = repo.try_reserve_seats(event_id, 1)
    second_try = repo.try_reserve_seats(event_id, 1)
    db_session.commit()
    db_session.refresh(event)

    assert first_try is True
    assert second_try is False
    assert event.seats_available == 0


# ---------- My bookings ----------


def test_my_bookings_shows_only_my_bookings_newest_first(
    client, admin_headers, user_headers, other_user_headers
):
    first_id = create_event(client, admin_headers, code="A").json()["id"]
    second_id = create_event(client, admin_headers, code="B").json()["id"]
    book(client, user_headers, first_id, 1)
    book(client, user_headers, second_id, 2)
    book(client, other_user_headers, first_id, 1)

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert [b["event"]["code"] for b in response.json()] == ["B", "A"]


def test_booking_keeps_the_price_from_booking_time(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, price=2500).json()["id"]
    book(client, user_headers, event_id, 2)

    client.put(f"/api/events/{event_id}", json={"price": 4000}, headers=admin_headers)
    booking = client.get("/api/bookings/me", headers=user_headers).json()[0]

    assert booking["total_price"] == 5000
    assert booking["event"]["price"] == 4000


def test_upcoming_confirmed_booking_can_be_cancelled(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers).json()["id"]
    book(client, user_headers, event_id, 1)

    booking = client.get("/api/bookings/me", headers=user_headers).json()[0]

    assert booking["can_cancel"] is True


def test_my_bookings_requires_login(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


# ---------- Cancel ----------


def cancel(client, headers, booking_id: int):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def test_user_can_cancel_booking_and_seats_are_returned(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=100).json()["id"]
    booking_id = book(client, user_headers, event_id, 3).json()["id"]

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["can_cancel"] is False
    assert seats_left(client, user_headers, event_id) == 100


def test_booking_cannot_be_cancelled_twice(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, seats_available=100).json()["id"]
    booking_id = book(client, user_headers, event_id, 3).json()["id"]
    cancel(client, user_headers, booking_id)

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 400
    assert response.json()["detail"] == "Booking is already cancelled"
    assert seats_left(client, user_headers, event_id) == 100  # not 103


def test_user_cannot_cancel_someone_elses_booking(
    client, admin_headers, user_headers, other_user_headers
):
    event_id = create_event(client, admin_headers, seats_available=100).json()["id"]
    booking_id = book(client, user_headers, event_id, 1).json()["id"]

    response = cancel(client, other_user_headers, booking_id)

    assert response.status_code == 403
    assert response.json()["detail"] == "You can only cancel your own bookings"
    assert seats_left(client, user_headers, event_id) == 99


def test_booking_cannot_be_cancelled_after_event_started(
    client, admin_headers, user_headers, db_session
):
    event_id = create_event(client, admin_headers).json()["id"]
    booking_id = book(client, user_headers, event_id, 1).json()["id"]

    # Time-travel: move the event into the past directly in the DB
    event = db_session.get(Event, event_id)
    event.starts_at = utc_now() - timedelta(hours=1)
    db_session.commit()

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot cancel a booking after the event has started"
    booking = client.get("/api/bookings/me", headers=user_headers).json()[0]
    assert booking["status"] == "confirmed"
    assert booking["can_cancel"] is False


def test_cancel_unknown_booking_returns_404(client, user_headers):
    response = cancel(client, user_headers, 999)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_cancel_requires_login(client):
    response = client.post("/api/bookings/1/cancel")

    assert response.status_code == 401
