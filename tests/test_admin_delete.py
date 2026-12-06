
from models.user import User
from models.post import Post
from utils.auth import create_access_token


def create_admin(db_session):
    admin = User(
        username="deleteadmin",
        email="deleteadmin@example.com",
        password_hash="hashed_password",
        is_admin=True
    )

    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    return admin


def test_admin_can_delete_normal_user(client, db_session):
    admin = create_admin(db_session)

    normal_user = User(
        username="deleteuser",
        email="deleteuser@example.com",
        password_hash="hashed_password",
        is_admin=False
    )

    db_session.add(normal_user)
    db_session.commit()
    db_session.refresh(normal_user)

    user_id = normal_user.id

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        f"/api/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "User and their posts deleted successfully"
    )

    deleted_user = db_session.query(User).filter(
        User.id == user_id
    ).first()

    assert deleted_user is None


def test_admin_cannot_delete_own_account(client, db_session):
    admin = create_admin(db_session)

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        f"/api/admin/users/{admin.id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Admins cannot delete their own account"
    )


def test_admin_cannot_delete_another_admin(client, db_session):
    admin = create_admin(db_session)

    another_admin = User(
        username="anotheradmin",
        email="anotheradmin@example.com",
        password_hash="hashed_password",
        is_admin=True
    )

    db_session.add(another_admin)
    db_session.commit()
    db_session.refresh(another_admin)

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        f"/api/admin/users/{another_admin.id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Admin accounts cannot be deleted"
    )


def test_admin_delete_nonexistent_user(client, db_session):
    admin = create_admin(db_session)

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        "/api/admin/users/999999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_unauthenticated_user_cannot_delete_user(client, test_user):
    response = client.delete(
        f"/api/admin/users/{test_user.id}"
    )

    assert response.status_code == 401


def test_admin_delete_user_also_deletes_posts(client, db_session):
    admin = create_admin(db_session)

    normal_user = User(
        username="postowner",
        email="postowner@example.com",
        password_hash="hashed_password",
        is_admin=False
    )

    db_session.add(normal_user)
    db_session.commit()
    db_session.refresh(normal_user)

    user_id = normal_user.id

    # Create two posts belonging to this user
    post1 = Post(
        title="First test post",
        content="This is the first test post.",
        author_id=user_id
    )

    post2 = Post(
        title="Second test post",
        content="This is the second test post.",
        author_id=user_id
    )

    db_session.add_all([post1, post2])
    db_session.commit()

    # Verify posts exist before deletion
    posts_before = db_session.query(Post).filter(
        Post.author_id == user_id
    ).count()

    assert posts_before == 2

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        f"/api/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    # Verify user is deleted
    deleted_user = db_session.query(User).filter(
        User.id == user_id
    ).first()

    assert deleted_user is None

    # Verify associated posts are deleted
    remaining_posts = db_session.query(Post).filter(
        Post.author_id == user_id
    ).count()

    assert remaining_posts == 0
