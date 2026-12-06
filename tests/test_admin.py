
from models.user import User
from utils.auth import create_access_token


def test_admin_can_list_users(client, db_session):
    # Create an admin user
    admin_user = User(
        username="adminuser",
        email="admin@example.com",
        password_hash="hashed_password",
        is_admin=True
    )

    db_session.add(admin_user)
    db_session.commit()
    db_session.refresh(admin_user)

    token = create_access_token(
        data={"sub": str(admin_user.id)}
    )

    response = client.get(
        "/api/admin/users",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert any(
        user["username"] == "adminuser"
        for user in data
    )


def test_normal_user_cannot_list_users(client, test_user):
    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.get(
        "/api/admin/users",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403

    assert response.json()["detail"] == "Admin access required"


def test_unauthenticated_user_cannot_list_users(client):
    response = client.get("/api/admin/users")

    assert response.status_code == 401
