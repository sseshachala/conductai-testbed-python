import pytest
from fastapi.testclient import TestClient


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "conductai-testbed-python"


def test_health(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_posts_empty(client):
    response = client.get("/posts/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_post(client):
    payload = {
        "title": "Test Post",
        "body": "This is the body of the test post.",
        "author": "tester@example.com",
    }
    response = client.post("/posts/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Post"
    assert data["author"] == "tester@example.com"
    assert "id" in data
    assert "created_at" in data


def test_get_post(client):
    create_resp = client.post(
        "/posts/",
        json={"title": "Fetch Me", "body": "Body text.", "author": "alice@example.com"},
    )
    post_id = create_resp.json()["id"]

    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Fetch Me"


def test_get_post_not_found(client):
    response = client.get("/posts/99999")
    assert response.status_code == 404


def test_list_posts_with_data(client):
    for i in range(3):
        client.post(
            "/posts/",
            json={"title": f"Post {i}", "body": "Body.", "author": "bob@example.com"},
        )
    response = client.get("/posts/")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_search_posts(client):
    client.post(
        "/posts/",
        json={"title": "Microservices migration guide", "body": "Body.", "author": "alice@example.com"},
    )
    client.post(
        "/posts/",
        json={"title": "Docker networking tips", "body": "Body.", "author": "bob@example.com"},
    )

    response = client.get("/posts/search?q=Microservices")
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert "Microservices" in results[0]["title"]


def test_delete_post(client):
    create_resp = client.post(
        "/posts/",
        json={"title": "Delete Me", "body": "Body.", "author": "carol@example.com"},
    )
    post_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/posts/{post_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/posts/{post_id}")
    assert get_resp.status_code == 404


def test_delete_post_not_found(client):
    response = client.delete("/posts/99999")
    assert response.status_code == 404


# BUG #4: missing test — the PATCH /posts/{post_id} endpoint has no test coverage here.
# An agent should notice update_post is untested and add test_update_post.
