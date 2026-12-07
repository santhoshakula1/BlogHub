
from models.post import Post
from utils.auth import create_access_token
import pytest
from models.user import User

def test_authenticated_user_can_create_post(client, test_user, db_session):

    token = create_access_token(data={"sub": str(test_user.id)})

    response = client.post(
        "/api/posts",
        json={
            "title": "My First Test Post",
            "content": "This is my first post created using Pytest."
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    # Check HTTP response
    assert response.status_code == 200

    data = response.json()

    # Check response data
    assert data["title"] == "My First Test Post"
    assert data["content"] == "This is my first post created using Pytest."
    assert data["author_id"] == test_user.id

    # Check database record
    saved_post = db_session.query(Post).filter(
        Post.id == data["id"]
    ).first()

    assert saved_post is not None
    assert saved_post.title == "My First Test Post"
    assert saved_post.author_id == test_user.id
def test_unauthenticated_user_cannot_create_post(client):

    response = client.post(
        "/api/posts",
        json={
            "title": "Unauthorized Post",
            "content": "This post should not be created."
        }
    )

    assert response.status_code == 401
def test_create_post_with_invalid_data(client, test_user):

    token = create_access_token(data={"sub": str(test_user.id)})

    response = client.post(
        "/api/posts",
        json={
            "title": "",
            "content": ""
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 422
def test_get_all_posts(client, test_user, db_session):

    post1 = Post(
        title="Python Basics",
        content="Learn Python programming.",
        author_id=test_user.id
    )

    post2 = Post(
        title="FastAPI Tutorial",
        content="Learn how to build APIs.",
        author_id=test_user.id
    )

    db_session.add_all([post1, post2])
    db_session.commit()

    response = client.get("/api/posts")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    assert data[0]["title"] == "FastAPI Tutorial"
    assert data[1]["title"] == "Python Basics"

    assert data[0]["author"]["username"] == test_user.username
    assert data[1]["author"]["username"] == test_user.username

def test_get_posts_with_pagination(client, test_user, db_session):

    posts = [
        Post(
            title=f"Post {i}",
            content=f"Content for post {i}",
            author_id=test_user.id
        )
        for i in range(1, 6)
    ]

    db_session.add_all(posts)
    db_session.commit()

    response = client.get("/api/posts?limit=2&offset=2")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    assert data[0]["title"] == "Post 3"
    assert data[1]["title"] == "Post 2"
@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 51},
        {"offset": -1}
    ]
)
def test_get_posts_invalid_pagination(client, params):

    response = client.get("/api/posts", params=params)

    assert response.status_code == 422
def test_get_single_post(client, test_user, db_session):

    post = Post(
        title="FastAPI Testing",
        content="Learning how to test FastAPI endpoints.",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    response = client.get(f"/api/posts/{post.id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == post.id
    assert data["title"] == "FastAPI Testing"
    assert data["content"] == "Learning how to test FastAPI endpoints."
    assert data["author_id"] == test_user.id
def test_get_nonexistent_post(client):

    response = client.get("/api/posts/99999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Post not found"

def test_user_can_update_own_post(client, test_user, db_session):

    post = Post(
        title="Old Title",
        content="Old content",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    token = create_access_token(data={"sub": str(test_user.id)})

    response = client.put(
        f"/api/posts/{post.id}",
        json={
            "title": "Updated Title",
            "content": "Updated content"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated Title"
    assert data["content"] == "Updated content"
    assert data["author_id"] == test_user.id

def test_user_cannot_update_another_users_post(client, test_user, db_session):

    # Create another user
    another_user = User(
        username="anotheruser",
        email="anotheruser@example.com",
        password_hash="hashed_password"
    )

    db_session.add(another_user)
    db_session.commit()
    db_session.refresh(another_user)

    # Create a post owned by test_user
    post = Post(
        title="Original Title",
        content="Original content",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    # Generate token for another_user
    token = create_access_token(
        data={"sub": str(another_user.id)}
    )

    response = client.put(
        f"/api/posts/{post.id}",
        json={
            "title": "Hacked Title",
            "content": "Modified by another user"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You can only update your own posts"

    # Verify original post remains unchanged
    db_session.refresh(post)

    assert post.title == "Original Title"
    assert post.content == "Original content"
def test_unauthenticated_user_cannot_update_post(client, test_user, db_session):

    post = Post(
        title="Original Title",
        content="Original content",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    response = client.put(
        f"/api/posts/{post.id}",
        json={
            "title": "Updated Title",
            "content": "Updated content"
        }
    )

    assert response.status_code == 401

def test_update_nonexistent_post(client, test_user):

    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.put(
        "/api/posts/99999",
        json={
            "title": "Updated Title",
            "content": "Updated content"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"
def test_user_can_delete_own_post(client, test_user, db_session):

    post = Post(
        title="Post to Delete",
        content="This post will be deleted.",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    post_id = post.id

    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.delete(
        f"/api/posts/{post_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Post deleted successfully"

    deleted_post = db_session.query(Post).filter(
        Post.id == post_id
    ).first()

    assert deleted_post is None

def test_admin_can_delete_another_users_post(client, test_user, db_session):

    # Create another user's post
    post = Post(
        title="User Post",
        content="Post created by a normal user.",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    post_id = post.id

    # Create admin
    admin = User(
        username="postadmin",
        email="postadmin@example.com",
        password_hash="hashed_password",
        is_admin=True
    )

    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    token = create_access_token(
        data={"sub": str(admin.id)}
    )

    response = client.delete(
        f"/api/posts/{post_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Post deleted successfully"

    deleted_post = db_session.query(Post).filter(
        Post.id == post_id
    ).first()

    assert deleted_post is None
def test_user_cannot_delete_another_users_post(
    client, test_user, db_session
):
    another_user = User(
        username="deleteuser",
        email="deleteuser@example.com",
        password_hash="hashed_password"
    )

    db_session.add(another_user)
    db_session.commit()
    db_session.refresh(another_user)

    post = Post(
        title="Protected Post",
        content="Only the owner or admin can delete this.",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    post_id = post.id

    token = create_access_token(
        data={"sub": str(another_user.id)}
    )

    response = client.delete(
        f"/api/posts/{post_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You can only delete your own posts"

    # Verify that the post still exists
    existing_post = db_session.query(Post).filter(
        Post.id == post_id
    ).first()

    assert existing_post is not None

def test_unauthenticated_user_cannot_delete_post(
    client, test_user, db_session
):
    post = Post(
        title="Protected Post",
        content="This post should not be deleted.",
        author_id=test_user.id
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    response = client.delete(f"/api/posts/{post.id}")

    assert response.status_code == 401

    # Verify post still exists
    existing_post = db_session.query(Post).filter(
        Post.id == post.id
    ).first()

    assert existing_post is not None

def test_delete_nonexistent_post(client, test_user):

    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.delete(
        "/api/posts/99999",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"

def test_delete_post_with_invalid_id(client, test_user):

    token = create_access_token(
        data={"sub": str(test_user.id)}
    )

    response = client.delete(
        "/api/posts/invalid",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 422
    
def test_missing_blog_page_returns_404(client):
    assert client.get("/blog/99999").status_code == 404
    assert client.get("/edit-post/99999").status_code == 404


def test_existing_blog_page_loads(client, test_user, db_session):
    post = Post(title="Page test", content="Body", author_id=test_user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    assert client.get(f"/blog/{post.id}").status_code == 200
    assert client.get(f"/edit-post/{post.id}").status_code == 200
def test_updated_at_is_empty_for_new_post_and_set_after_edit(client, test_user):
    token = create_access_token(data={"sub": str(test_user.id)})
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/api/posts",
        json={"title": "First", "content": "Body"},
        headers=headers
    )
    assert created.status_code == 200
    assert created.json()["updated_at"] is None

    post_id = created.json()["id"]

    edited = client.put(
        f"/api/posts/{post_id}",
        json={"title": "First edited", "content": "Body edited"},
        headers=headers
    )
    assert edited.status_code == 200
    assert edited.json()["updated_at"] is not None
