
from utils.auth import create_access_token


def test_access_me_with_valid_token(client, test_user):
    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == test_user.id
    assert data["username"] == test_user.username
    assert data["email"] == test_user.email
    assert data["is_admin"] == test_user.is_admin


def test_access_me_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_access_me_with_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid_token"
        }
    )

    assert response.status_code == 401


def test_access_me_with_malformed_token(client):
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer abc.def.ghi"
        }
    )

    assert response.status_code == 401


def test_access_me_with_nonexistent_user_id(client):
    token = create_access_token(
        data={"sub": "999999"}
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401
