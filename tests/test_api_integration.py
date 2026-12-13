"""Інтеграційні тести HTTP-ендпойнтів сервісу «Бюро знахідок»."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_list_items_combines_status_filter_and_descending_sort():
    storage.clear()
    client.post("/items", json={"title": "Перша знахідка", "status": "done"})
    client.post("/items", json={"title": "Активна знахідка", "status": "new"})
    client.post("/items", json={"title": "Друга знахідка", "status": "done"})

    response = client.get("/items?status=done&sort=-created_at")

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Друга знахідка", "Перша знахідка"]


def test_create_item_rejects_description_over_limit():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Загублений рюкзак", "description": "x" * 2001},
    )

    assert response.status_code == 422


def test_patch_item_rejects_description_over_limit():
    storage.clear()
    created = client.post("/items", json={"title": "Ключі"})
    item_id = created.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"description": "x" * 2001},
    )

    assert response.status_code == 422
