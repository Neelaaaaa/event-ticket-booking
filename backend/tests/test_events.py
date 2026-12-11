
from tests.helpers import create_event, days_from_now_iso, event_payload, insert_past_event
from tests.helpers import book


# ---------- Create ----------


def test_admin_can_create_event(client, admin_headers):
    response = create_event(client, admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["code"] == "EVT-001"
    assert body["name"] == "Coldplay Live"
    assert body["category"] == "concert"
    assert body["price"] == 2500
    assert body["seats_available"] == 100


def test_event_code_is_saved_trimmed_and_uppercase(client, admin_headers):
    response = create_event(client, admin_headers, code="  evt-xyz ")

    assert response.json()["code"] == "EVT-XYZ"


def test_duplicate_event_code_is_rejected(client, admin_headers):
    create_event(client, admin_headers, code="EVT-001")

    response = create_event(client, admin_headers, code="evt-001")

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


def test_regular_user_cannot_create_event(client, user_headers):
    response = create_event(client, user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_create_event_requires_login(client):
    response = client.post("/api/events", json=event_payload())

    assert response.status_code == 401


def test_cannot_create_event_in_the_past(client, admin_headers):
    response = create_event(client, admin_headers, starts_at=days_from_now_iso(-1))

    assert response.status_code == 400
    assert response.json()["detail"] == "Event date must be in the future"


def test_invalid_category_is_rejected(client, admin_headers):
    response = create_event(client, admin_headers, category="party")

    assert response.status_code == 422


def test_negative_price_is_rejected(client, admin_headers):
    response = create_event(client, admin_headers, price=-10)

    assert response.status_code == 422


def test_negative_seats_are_rejected(client, admin_headers):
    response = create_event(client, admin_headers, seats_available=-1)

    assert response.status_code == 422


# ---------- List & search ----------


def test_list_shows_only_upcoming_events_sorted_by_date(client, admin_headers, user_headers, db_session):
    create_event(client, admin_headers, code="LATER", starts_at=days_from_now_iso(20))
    create_event(client, admin_headers, code="SOONER", starts_at=days_from_now_iso(5))
    insert_past_event(db_session, code="PAST")

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert [e["code"] for e in response.json()] == ["SOONER", "LATER"]


def test_list_events_requires_login(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def search(client, headers, **params):
    return client.get("/api/events/search", params=params, headers=headers)


def test_search_by_name_is_partial_and_case_insensitive(client, admin_headers, user_headers):
    create_event(client, admin_headers, code="A", name="Coldplay Live")
    create_event(client, admin_headers, code="B", name="Tech Summit")

    response = search(client, user_headers, name="coldplay")

    assert [e["code"] for e in response.json()] == ["A"]


def test_search_by_venue(client, admin_headers, user_headers):
    create_event(client, admin_headers, code="A", venue="Bangalore Palace")
    create_event(client, admin_headers, code="B", venue="Chinnaswamy Stadium")

    response = search(client, user_headers, venue="stadium")

    assert [e["code"] for e in response.json()] == ["B"]


def test_search_by_category(client, admin_headers, user_headers):
    create_event(client, admin_headers, code="A", category="concert")
    create_event(client, admin_headers, code="B", category="sports")

    response = search(client, user_headers, category="sports")

    assert [e["code"] for e in response.json()] == ["B"]


def test_search_by_price_range(client, admin_headers, user_headers):
    create_event(client, admin_headers, code="CHEAP", price=500)
    create_event(client, admin_headers, code="MID", price=2500)
    create_event(client, admin_headers, code="COSTLY", price=5000)

    response = search(client, user_headers, min_price=1000, max_price=3000)

    assert [e["code"] for e in response.json()] == ["MID"]


def test_search_by_date_range(client, admin_headers, user_headers):
    create_event(client, admin_headers, code="EARLY", starts_at=days_from_now_iso(5))
    create_event(client, admin_headers, code="MIDDLE", starts_at=days_from_now_iso(15))
    create_event(client, admin_headers, code="LATE", starts_at=days_from_now_iso(30))

    response = search(
        client, user_headers, date_from=days_from_now_iso(10), date_to=days_from_now_iso(20)
    )

    assert [e["code"] for e in response.json()] == ["MIDDLE"]


def test_search_never_returns_past_events(client, user_headers, db_session):
    insert_past_event(db_session, code="PAST", name="Coldplay Old Show")

    response = search(client, user_headers, name="coldplay")

    assert response.json() == []


# ---------- Update ----------


def test_admin_can_update_event(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json={"name": "Coldplay Encore", "price": 3000},
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Coldplay Encore"
    assert body["price"] == 3000
    assert body["code"] == "EVT-001"


def test_update_to_an_existing_code_is_rejected(client, admin_headers):
    create_event(client, admin_headers, code="EVT-001")
    second_id = create_event(client, admin_headers, code="EVT-002").json()["id"]

    response = client.put(
        f"/api/events/{second_id}", json={"code": "evt-001"}, headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


def test_update_can_keep_its_own_code(client, admin_headers):
    event_id = create_event(client, admin_headers, code="EVT-001").json()["id"]

    response = client.put(
        f"/api/events/{event_id}", json={"code": "EVT-001", "name": "Renamed"}, headers=admin_headers
    )

    assert response.status_code == 200


def test_update_cannot_move_event_into_the_past(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}", json={"starts_at": days_from_now_iso(-1)}, headers=admin_headers
    )

    assert response.status_code == 400


def test_update_unknown_event_returns_404(client, admin_headers):
    response = client.put("/api/events/999", json={"name": "Ghost"}, headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_regular_user_cannot_update_event(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.put(f"/api/events/{event_id}", json={"name": "Hacked"}, headers=user_headers)

    assert response.status_code == 403


# ---------- Delete ----------


def test_admin_can_delete_event(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_delete_unknown_event_returns_404(client, admin_headers):
    response = client.delete("/api/events/999", headers=admin_headers)

    assert response.status_code == 404


def test_regular_user_cannot_delete_event(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.delete(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 403
    assert len(client.get("/api/events", headers=user_headers).json()) == 1


# ---------- Add seats ----------


def test_admin_can_add_seats(client, admin_headers):
    event_id = create_event(client, admin_headers, seats_available=100).json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 150


def test_add_seats_must_be_at_least_one(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 0},
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_add_seats_to_unknown_event_returns_404(client, admin_headers):
    response = client.post(
        "/api/events/999/add-seats", json={"seats": 10}, headers=admin_headers
    )

    assert response.status_code == 404


def test_regular_user_cannot_add_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 10}, headers=user_headers
    )

    assert response.status_code == 403


# ---------- Deleting events that have bookings ----------


def test_admin_cannot_delete_event_with_confirmed_bookings(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers).json()["id"]
    book(client, user_headers, event_id, 1)

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Cannot delete an event that has confirmed bookings"


def test_admin_can_delete_event_when_all_bookings_are_cancelled(
    client, admin_headers, user_headers
):
    event_id = create_event(client, admin_headers).json()["id"]
    booking_id = book(client, user_headers, event_id, 1).json()["id"]
    cancel_response = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=user_headers
    )
    assert cancel_response.status_code == 200

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/bookings/me", headers=user_headers).json() == []
