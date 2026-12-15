#!/usr/bin/env python3
"""Перевірка живості сервісу через /health із ненульовим кодом при збої."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 5


def main(argv: list[str]) -> int:
    if len(argv) < 2 or not argv[1].strip():
        print("Використання: python3 tools/healthcheck.py <url>", file=sys.stderr)
        return 2

    url = argv[1].strip().rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            if response.status != 200:
                print(f"Неочікуваний статус {response.status} від {url}", file=sys.stderr)
                return 1
            payload = json.loads(response.read().decode("utf-8"))
            if payload.get("status") != "ok":
                print(f"Сервіс відповів не ok: {payload}", file=sys.stderr)
                return 1
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as error:
        print(f"Помилка перевірки {url}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
