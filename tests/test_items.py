from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_patch_item_updates_only_provided_fields():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Навушники в кейсі", "description": "Знайдено біля холу"},
    )
    item_id = created.json()["id"]

    patched = client.patch(f"/items/{item_id}", json={"status": "done"})
    assert patched.status_code == 200
    body = patched.json()
    assert body["status"] == "done"
    assert body["title"] == "Навушники в кейсі"
    assert body["description"] == "Знайдено біля холу"

    patched_again = client.patch(
        f"/items/{item_id}",
        json={"title": "Навушники повернено власнику"},
    )
    assert patched_again.status_code == 200
    assert patched_again.json()["title"] == "Навушники повернено власнику"
    assert patched_again.json()["status"] == "done"


def test_patch_missing_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "in_progress"})
    assert response.status_code == 404


def test_search_items_matches_case_insensitively():
    storage.clear()
    client.post("/items", json={"title": "Загублені КЛЮЧІ від шафки"})
    client.post("/items", json={"title": "Чорна парасолька"})

    response = client.get("/items", params={"q": "ключі"})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Загублені КЛЮЧІ від шафки"]


def test_search_items_combines_with_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Ключі нові", "status": "new"})
    client.post("/items", json={"title": "Ключі видані", "status": "done"})

    response = client.get("/items", params={"q": "ключі", "status": "done"})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Ключі видані"]


def test_search_items_with_empty_query_returns_all():
    storage.clear()
    client.post("/items", json={"title": "Перша знахідка"})
    client.post("/items", json={"title": "Друга знахідка"})

    response = client.get("/items", params={"q": "   "})

    assert response.status_code == 200
    assert len(response.json()) == 2
