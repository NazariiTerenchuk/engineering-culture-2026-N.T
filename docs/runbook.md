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
curl -fsS http://127.0.0.1:8000/health
```

Очікуваний вивід (`HTTP 200`):

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

При запуску в Docker логи пишуться в `stdout`/`stderr` контейнера без буферизації (`PYTHONUNBUFFERED=1`):

```bash
docker ps --filter ancestor=ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
docker logs -f <container_id>
```

При локальному запуску через `make run` логи виводяться безпосередньо в термінал процесу `uvicorn`.

## Як відкотити реліз

Детальна процедура та хронологія попереднього відкату описані в [docs/rollback.md](rollback.md).

Команда негайного відкату на попередній стабільний образ `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.0
```

Після запуску перевірити відновлення через `curl -fsS http://127.0.0.1:8000/health` (має повернути `"version":"0.1.0"`).
