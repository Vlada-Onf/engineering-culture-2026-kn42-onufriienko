from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _seed():
    storage.clear()
    client.post("/items", json={"title": "Ключ від гаража", "status": "new"})
    client.post("/items", json={"title": "Запасний КЛЮЧ", "status": "done"})
    client.post("/items", json={"title": "Замок", "status": "new"})


def _titles(params):
    response = client.get("/items", params=params)
    assert response.status_code == 200
    return sorted(item["title"] for item in response.json())


def test_search_ignores_case():
    _seed()
    expected = ["Запасний КЛЮЧ", "Ключ від гаража"]
    for q in ("ключ", "Ключ", "КЛЮЧ", "кЛюЧ"):
        assert _titles({"q": q}) == expected


def test_search_works_with_status_filter():
    _seed()
    assert _titles({"q": "ключ", "status": "new"}) == ["Ключ від гаража"]


def test_empty_q_returns_everything():
    _seed()
    assert len(_titles({"q": ""})) == 3
    assert len(_titles({"q": "   "})) == 3
