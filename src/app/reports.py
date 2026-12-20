"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
import os
from collections import Counter

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = "exports"


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        # writerow приймає список значень і екранує їх сам.
        writer.writerow(_as_row(item))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у теці експорту."""
    if filename != os.path.basename(filename) or filename in {"", ".", ".."}:
        raise HTTPException(status_code=400, detail="Некоректне ім'я файла")
    content = build_csv(storage.list_all())
    os.makedirs(EXPORT_DIR, exist_ok=True)
    with open(os.path.join(EXPORT_DIR, filename), "w", encoding="utf-8", newline="") as handle:
        handle.write(content)
    return Response(content=content, media_type="text/csv")
