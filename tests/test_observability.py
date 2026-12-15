"""Тести структурованого логування, заголовка X-Request-ID та /metrics."""

import json
import logging

from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, metrics
from app.storage import storage

client = TestClient(app)


def test_responses_include_unique_request_id():
    storage.clear()

    first = client.get("/health")
    second = client.get("/items")

    assert "X-Request-ID" in first.headers
    assert "X-Request-ID" in second.headers
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_metrics_counts_all_requests_including_4xx():
    storage.clear()
    metrics.reset()

    client.get("/health")
    client.get("/items/999999")
    client.post("/items", json={"title": ""})

    snapshot = client.get("/metrics").json()
    assert snapshot["requests_total"] == 3
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"]["200"] == 1
    assert snapshot["status_codes"]["404"] == 1
    assert snapshot["status_codes"]["422"] == 1
    assert isinstance(snapshot["duration_ms_p95"], float)


def test_json_formatter_outputs_utc_timestamp_and_extra_fields():
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="app",
        level=logging.WARNING,
        pathname=__file__,
        lineno=1,
        msg="request",
        args=(),
        exc_info=None,
    )
    record.request_id = "abc12345"
    record.status = 404

    parsed = json.loads(formatter.format(record))
    assert parsed["level"] == "warning"
    assert parsed["event"] == "request"
    assert parsed["request_id"] == "abc12345"
    assert parsed["status"] == 404
    assert "+00:00" in parsed["ts"]
