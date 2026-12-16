# Runbook

## Як запустити

Запуск актуального релізного образу з GHCR:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
```

Якщо потрібен ендпойнт `/summary`, додайте ключ через змінну оточення:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production -e INTERNAL_API_KEY="<key>" ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
```

Локальний запуск з репозиторію (потрібен `APP_ENV=local` у `.env`):

```bash
make run
```

## Як перевірити, що сервіс живий

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
```

Очікуваний вивід `healthcheck.py` — код виходу `0`. Ендпойнт `/metrics` повертає `requests_total`, `errors_total`, розбивку `status_codes` і `duration_ms_p95`.

## Де логи

При локальному запуску з перенаправленням виводу структуровані JSON-логи пишуться у файл (наприклад, `make run > service.log 2>&1`), у Docker — в `stdout`/`stderr` контейнера без буферизації (`PYTHONUNBUFFERED=1`):

```bash
grep '"level": "error"' service.log | head -20
grep '"status": 404' service.log | head -5
docker logs -f <container_id>
```

Кожен запис має поля `ts` (UTC), `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`. Власний access-лог uvicorn вимкнений (`access_log=False`), тому дублювання форматів немає.

## Як відкотити реліз

Детальна процедура та хронологія попереднього відкату описані в [docs/rollback.md](rollback.md).

Команда негайного відкату на попередній стабільний образ `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.0
```

Після запуску перевірити відновлення через `curl -fsS http://127.0.0.1:8000/health` (має повернути `"version":"0.1.0"`).

## Якщо сервіс почав віддавати 500

1. Перевірити стан сервісу та кількість серверних помилок:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
```

2. Знайти першу та останні помилки `500` у структурованих логах (`incident.log` або `docker logs`):

```bash
grep '"status": 500' incident.log | head -n 5
grep -c '"status": 500' incident.log
```

3. Якщо помилка повторюється після нещодавньої зміни — негайно відкотити проблемний коміт або повернути попередній образ за [docs/rollback.md](rollback.md):

```bash
git log --oneline -5 main
git revert <хеш_проблемного_коміту>
```
