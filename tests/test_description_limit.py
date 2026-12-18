from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_description_at_limit_is_accepted():
    response = client.post("/items", json={"title": "Ліміт", "description": "а" * 2000})
    assert response.status_code == 201


def test_description_over_limit_is_rejected():
    response = client.post("/items", json={"title": "Забагато", "description": "а" * 2001})
    assert response.status_code == 422
