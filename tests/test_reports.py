from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_returns_csv_with_created_item(tmp_path, monkeypatch):
    monkeypatch.setattr("app.reports.EXPORT_DIR", str(tmp_path / "exports"))
    storage.clear()
    client.post("/items", json={"title": "Знайдений ключ"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert "Знайдений ключ" in response.text


def test_export_rejects_filename_outside_export_dir(tmp_path, monkeypatch):
    monkeypatch.setattr("app.reports.EXPORT_DIR", str(tmp_path / "exports"))
    storage.clear()
    client.post("/items", json={"title": "Знайдений ключ"})

    response = client.get("/reports/export.csv", params={"filename": "../escaped.txt"})

    assert response.status_code == 400
    assert not (tmp_path / "escaped.txt").exists()
