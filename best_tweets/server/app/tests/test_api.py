import pytest
import io
from fastapi.testclient import TestClient
from sqlalchemy import delete
from server.app.db.models import User, Tweets, Media, integration_likes


@pytest.mark.asyncio
def test_get_me(client, test_user):
    response = client.get(
        "/api/users/me",
        headers={"api-key": "test"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert data["user"]["name"] == "Test User"


@pytest.mark.asyncio
def test_create_tweet(client, test_user):
    response = client.post(
        "/api/tweets",
        json={"content": "Hello world"},
        headers={"api-key": "test"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "tweet" in data


@pytest.mark.asyncio
def test_get_all_tweets(client, test_user):
    """GET /api/tweets - получить все твиты"""
    response = client.get("/api/tweets", headers={"api-key": "test"})
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert isinstance(data["tweets"], list)


@pytest.mark.asyncio
def test_like_tweet(client, test_user):
    """POST /api/tweets/{id}/likes - лайкнуть твит"""
    tweet_response = client.post(
        "/api/tweets",
        json={"content": "Like me"},
        headers={"api-key": "test"}
    )
    tweet_id = tweet_response.json()["tweet"]

    response = client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test"}
    )
    assert response.status_code == 200
    assert response.json()["result"] is True


@pytest.mark.asyncio
def test_double_like_tweet(client, test_user):
    """Двойной лайк должен вернуть 'already liked'"""
    tweet_response = client.post(
        "/api/tweets",
        json={"content": "Double like test"},
        headers={"api-key": "test"}
    )
    tweet_id = tweet_response.json()["tweet"]

    # Первый лайк
    client.post(f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test"})

    # Второй лайк
    response = client.post(f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test"})
    assert response.status_code == 200
    assert response.json()["result"] == "already liked"


@pytest.mark.asyncio
def test_delete_tweet(client, test_user):
    """DELETE /api/tweets/{id} - удалить свой твит"""
    tweet_response = client.post(
        "/api/tweets",
        json={"content": "Delete me"},
        headers={"api-key": "test"}
    )
    tweet_id = tweet_response.json()["tweet"]

    response = client.delete(f"/api/tweets/{tweet_id}", headers={"api-key": "test"})
    assert response.status_code == 200
    assert response.json()["result"] is True


@pytest.mark.asyncio
def test_delete_nonexistent_tweet(client, test_user):
    """DELETE несуществующего твита"""
    response = client.delete("/api/tweets/999", headers={"api-key": "test"})
    assert response.status_code == 404


@pytest.mark.asyncio
def test_get_user_by_id(client, test_user):
    """GET /api/users/{id}"""
    response = client.get(f"/api/users/{test_user.id}", headers={"api-key": "test"})
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert data["user"]["id"] == test_user.id


@pytest.mark.asyncio
def test_upload_media(client, test_user):
    """POST /api/medias - загрузка медиа"""
    file = {"upload_file": ("test.png", io.BytesIO(b"fake image"), "image/png")}
    response = client.post(
        "/api/medias",
        files=file,
        headers={"api-key": "test"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "media_id" in data


@pytest.mark.asyncio
def test_tweet_with_media(client, test_user):
    """POST /api/tweets с медиа (если есть endpoint)"""
    response = client.post(
        "/api/tweets",
        json={
            "content": "Tweet with media",
            "tweet_media_ids": []
        },
        headers={"api-key": "test"}
    )
    assert response.status_code == 200


@pytest.mark.asyncio
def test_get_me_invalid_api_key(client):
    """Неверный api-key"""
    response = client.get("/api/users/me", headers={"api-key": "invalid"})
    assert response.status_code == 404


@pytest.mark.asyncio
def test_like_nonexistent_tweet(client, test_user):
    """Лайк несуществующего твита"""
    response = client.post("/api/tweets/999/likes", headers={"api-key": "test"})
    assert response.status_code == 404