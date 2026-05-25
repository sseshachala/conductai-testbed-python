import pytest


def _create_post(client, title="Sample Post"):
    resp = client.post(
        "/posts/",
        json={"title": title, "body": "Post body content.", "author": "author@example.com"},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_list_comments_empty(client):
    post_id = _create_post(client)
    response = client.get(f"/posts/{post_id}/comments/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_comment(client):
    post_id = _create_post(client)
    payload = {"body": "Great post!", "author": "alice@example.com"}
    response = client.post(f"/posts/{post_id}/comments/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["body"] == "Great post!"
    assert data["author"] == "alice@example.com"
    assert data["post_id"] == post_id


def test_list_comments(client):
    post_id = _create_post(client)
    for i in range(3):
        client.post(
            f"/posts/{post_id}/comments/",
            json={"body": f"Comment {i}", "author": f"user{i}@example.com"},
        )
    response = client.get(f"/posts/{post_id}/comments/")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_comment_on_missing_post(client):
    response = client.post(
        "/posts/99999/comments/",
        json={"body": "Orphan comment", "author": "ghost@example.com"},
    )
    assert response.status_code == 404


def test_get_comment(client):
    post_id = _create_post(client)
    create_resp = client.post(
        f"/posts/{post_id}/comments/",
        json={"body": "Specific comment", "author": "dave@example.com"},
    )
    comment_id = create_resp.json()["id"]

    response = client.get(f"/posts/{post_id}/comments/{comment_id}")
    assert response.status_code == 200
    assert response.json()["body"] == "Specific comment"


def test_delete_comment(client):
    post_id = _create_post(client)
    create_resp = client.post(
        f"/posts/{post_id}/comments/",
        json={"body": "Delete me", "author": "carol@example.com"},
    )
    comment_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/posts/{post_id}/comments/{comment_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/posts/{post_id}/comments/{comment_id}")
    assert get_resp.status_code == 404


def test_comments_deleted_with_post(client):
    post_id = _create_post(client)
    client.post(
        f"/posts/{post_id}/comments/",
        json={"body": "Will be gone", "author": "eve@example.com"},
    )
    client.delete(f"/posts/{post_id}")
    # Accessing the now-deleted post's comments should 404
    response = client.get(f"/posts/{post_id}/comments/")
    assert response.status_code == 404
