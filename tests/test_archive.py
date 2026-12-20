"""Вікно звернень не має ламати GET /items після оновлення.

Постмортем: docs/postmortems/2026-12-20-items-500-zero-division.md
"""

from fastapi.testclient import TestClient

from app import archive
from app.main import app


def test_average_before_rotation():
    window = archive.RecentWindow()

    assert window.observe(4) is None
    assert window.observe(6) is None
    assert window.observe(0) == 5


def test_window_rotates_once_and_collects_again():
    window = archive.RecentWindow()
    window._started -= archive.WINDOW_SECONDS + 1

    assert window.observe(2) is None
    assert window.observe(4) is None
    assert window.observe(0) == 3


def test_empty_window_returns_none(monkeypatch):
    monkeypatch.setattr(archive, "WINDOW_SECONDS", 0)
    window = archive.RecentWindow()

    results = [window.observe(3) for _ in range(9)]

    assert results[2::3] == [None, None, None]


def test_list_items_survives_rotation(monkeypatch):
    monkeypatch.setattr(archive, "WINDOW_SECONDS", 0)
    monkeypatch.setattr("app.storage.window", archive.RecentWindow())
    client = TestClient(app, raise_server_exceptions=False)

    codes = [client.get("/items").status_code for _ in range(9)]

    assert 500 not in codes
