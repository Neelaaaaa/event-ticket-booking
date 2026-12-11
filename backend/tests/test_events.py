
from tests.helpers import create_event, days_from_now_iso, event_payload, insert_past_event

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
