
from jose import jwt

from utils.auth import SECRET_KEY, ALGORITHM
from models.user import User
def test_login_success(client, test_user):
    payload = {
        "username": "loginuser",
        "password": "StrongPass@123"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, test_user):
    payload = {
        "username": "loginuser",
        "password": "WrongPass@123"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )


def test_login_nonexistent_user(client):
    payload = {
        "username": "unknownuser",
        "password": "StrongPass@123"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid username or password"
    )


def test_login_token_contains_user_id(client, test_user):
    payload = {
        "username": "loginuser",
        "password": "StrongPass@123"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    token = response.json()["access_token"]

    decoded_token = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert decoded_token["sub"] == str(test_user.id)
    assert "exp" in decoded_token
def test_login_is_rate_limited(client):
    from main import limiter

    limiter.reset()
    limiter.enabled = True
    try:
        statuses = [
            client.post(
                "/api/auth/login",
                json={"username": "nobody", "password": "wrong-password"}
            ).status_code
            for _ in range(6)
        ]
    finally:
        limiter.enabled = False
        limiter.reset()

    assert statuses[:5] == [401] * 5
    assert statuses[5] == 429