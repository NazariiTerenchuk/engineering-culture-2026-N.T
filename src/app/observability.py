"""Структуроване JSON-логування та метрики в пам'яті процесу."""

from __future__ import annotations

import json
import logging
import sys
import threading
from datetime import UTC, datetime
from typing import Any


class JsonFormatter(logging.Formatter):
    """Форматує записи лога як один рядок JSON із часом у UTC."""

    _BUILTIN_ATTRS = frozenset(logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys())

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        for key, value in record.__dict__.items():
            if key not in self._BUILTIN_ATTRS and not key.startswith("_"):
                payload[key] = value
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "info") -> logging.Logger:
    """Налаштовує логер застосунку для запису JSON у stdout."""
    app_logger = logging.getLogger("app")
    app_logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    app_logger.propagate = False

    if not app_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        app_logger.addHandler(handler)
    else:
        for handler in app_logger.handlers:
            handler.setFormatter(JsonFormatter())
    return app_logger


class MetricsRegistry:
    """Потокобезпечні лічильники запитів, 5xx-помилок і тривалості в пам'яті."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._requests_total = 0
            self._errors_total = 0
            self._status_codes: dict[str, int] = {}
            self._durations_ms: list[float] = []

    def record(self, status_code: int, duration_ms: float) -> None:
        with self._lock:
            self._requests_total += 1
            if status_code >= 500:
                self._errors_total += 1
            key = str(status_code)
            self._status_codes[key] = self._status_codes.get(key, 0) + 1
            self._durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            if self._durations_ms:
                ordered = sorted(self._durations_ms)
                index = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
                p95 = round(ordered[index], 2)
            else:
                p95 = 0.0
            return {
                "requests_total": self._requests_total,
                "errors_total": self._errors_total,
                "status_codes": dict(sorted(self._status_codes.items())),
                "duration_ms_p95": p95,
            }


metrics = MetricsRegistry()
