def register(client, email="neela@testmail.com", password="secret123", name="Neela"):
    return client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )


def test_register_creates_user_and_hides_password(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "neela@testmail.com"
    assert body["name"] == "Neela"
    assert body["is_admin"] is False
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_rejects_duplicate_email(client):
    register(client)

    response = register(client)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered"


def test_register_treats_email_case_insensitively(client):
    register(client, email="neela@testmail.com")

    response = register(client, email="NEELA@testmail.com")

    assert response.status_code == 409


def test_register_rejects_short_password(client):
    response = register(client, password="123")

    assert response.status_code == 422