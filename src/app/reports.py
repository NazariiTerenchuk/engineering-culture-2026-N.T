"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = Path("exports")


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


def _safe_export_path(filename: str) -> Path:
    """Перевіряє ім'я файлу і гарантує запис виключно всередину EXPORT_DIR."""
    cleaned = filename.strip()
    if (
        not cleaned
        or cleaned in {".", ".."}
        or "/" in cleaned
        or "\\" in cleaned
        or Path(cleaned).name != cleaned
    ):
        raise HTTPException(status_code=422, detail="Неприпустиме ім'я файлу експорту")

    export_root = EXPORT_DIR.resolve()
    target = (export_root / cleaned).resolve()
    if not target.is_relative_to(export_root):
        raise HTTPException(status_code=422, detail="Шлях виходить за межі теки експорту")
    return target


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і зберігає копію всередині теки експорту."""
    target = _safe_export_path(filename)
    content = build_csv(storage.list_all())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="")
    return Response(content=content, media_type="text/csv")
