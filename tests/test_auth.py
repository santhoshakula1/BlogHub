
import pytest

from models.user import User


def test_register_user_success(client, db_session):
    payload = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "StrongPass@123"
    }

    response = client.post(
        "/api/auth/register",
        json=payload
    )

    # Check HTTP response
    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "testuser"
    assert data["email"] == "testuser@example.com"
    assert "id" in data
    assert "created_at" in data

    # Check database record
    user = db_session.query(User).filter(
        User.email == "testuser@example.com"
    ).first()

    assert user is not None
    assert user.username == "testuser"

    # Password must not be stored as plain text
    assert user.password_hash != payload["password"]


def test_register_duplicate_email(client):
    first_user = {
        "username": "firstuser",
        "email": "duplicate@example.com",
        "password": "StrongPass@123"
    }

    second_user = {
        "username": "seconduser",
        "email": "duplicate@example.com",
        "password": "AnotherPass@123"
    }

    response1 = client.post(
        "/api/auth/register",
        json=first_user
    )

    response2 = client.post(
        "/api/auth/register",
        json=second_user
    )

    assert response1.status_code == 200
    assert response2.status_code == 400

    assert response2.json()["detail"] == (
        "Username or email already exists"
    )


def test_register_duplicate_username(client):
    first_user = {
        "username": "sameuser",
        "email": "first@example.com",
        "password": "StrongPass@123"
    }

    second_user = {
        "username": "sameuser",
        "email": "second@example.com",
        "password": "AnotherPass@123"
    }

    response1 = client.post(
        "/api/auth/register",
        json=first_user
    )

    response2 = client.post(
        "/api/auth/register",
        json=second_user
    )

    assert response1.status_code == 200
    assert response2.status_code == 400
@pytest.mark.parametrize(
    "payload",
    [
        {
            "username": "ab",
            "email": "valid@example.com",
            "password": "StrongPass@123"
        },
        {
            "username": "test@user",
            "email": "valid@example.com",
            "password": "StrongPass@123"
        },
        {
            "username": "validuser",
            "email": "invalid-email",
            "password": "StrongPass@123"
        },
        {
            "username": "validuser",
            "email": "valid@example.com",
            "password": "short"
        },
        {
            "username": "validuser",
            "email": "valid@example.com",
            "password": "        "
        },
        {
            "username": "validuser",
            "email": "valid@example.com",
            "password": "password123"
        },
        {
            "email": "valid@example.com",
            "password": "StrongPass@123"
        }
    ]
)
def test_register_invalid_data(client, payload):
    response = client.post(
        "/api/auth/register",
        json=payload
    )

    assert response.status_code == 422
def test_register_duplicate_username_ignores_capitalization(client):
    first = {
        "username": "Anita",
        "email": "anita@example.com",
        "password": "StrongPass@123"
    }
    second = {
        "username": "anita",
        "email": "other@example.com",
        "password": "StrongPass@123"
    }

    assert client.post("/api/auth/register", json=first).status_code == 200
    assert client.post("/api/auth/register", json=second).status_code == 400


def test_register_duplicate_email_ignores_capitalization(client):
    first = {
        "username": "firstperson",
        "email": "person@example.com",
        "password": "StrongPass@123"
    }
    second = {
        "username": "secondperson",
        "email": "PERSON@example.com",
        "password": "StrongPass@123"
    }

    assert client.post("/api/auth/register", json=first).status_code == 200
    assert client.post("/api/auth/register", json=second).status_code == 400


def test_register_cannot_make_yourself_admin(client, db_session):
    payload = {
        "username": "sneaky",
        "email": "sneaky@example.com",
        "password": "StrongPass@123",
        "is_admin": True
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 200

    user = db_session.query(User).filter(User.username == "sneaky").first()
    assert user.is_admin is False