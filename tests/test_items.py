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


def test_delete_item_removes_it_from_list():
    storage.clear()

    created = client.post("/items", json={"title": "Загублені ключі"})
    item_id = created.json()["id"]

    response = client.delete(f"/items/{item_id}")
    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_delete_item_twice_returns_404():
    storage.clear()

    created = client.post("/items", json={"title": "Парасолька біля входу"})
    item_id = created.json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404
