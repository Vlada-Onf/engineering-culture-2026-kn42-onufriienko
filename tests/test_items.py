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


def test_delete_removes_only_that_item():
    storage.clear()
    first = client.post("/items", json={"title": "Перший"}).json()["id"]
    second = client.post("/items", json={"title": "Другий"}).json()["id"]

    assert client.delete(f"/items/{first}").status_code == 204
    assert client.get(f"/items/{first}").status_code == 404
    assert client.get(f"/items/{second}").status_code == 200


def test_delete_twice_gives_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Запис"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404



def test_empty_title_gives_readable_error():
    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    errors = response.json()["errors"]
    assert errors[0]["field"] == "title"
    assert errors[0]["reason"]