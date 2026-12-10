# Відкат v0.1.1 на v0.1.0

## Що сталось

Після релізу `v0.1.1` сервіс було запущено тією самою командою, що й для `v0.1.0`, без передачі `APP_ENV`:

```bash
docker run --rm -p 8000:8000 ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
```

Контейнер зупинився за кілька секунд під час старту застосунку з такою помилкою у логах:

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  ...
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Причина стала очевидною за 15 секунд з одного рядка логу:

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

У версії `v0.1.1` прибрали значення за замовчуванням для `APP_ENV`, а перевірка виконується в `lifespan` при старті сервера, тому автотести в CI пройшли, але контейнер без `-e APP_ENV=...` не піднявся.

## Що зробили

Спочатку повернули робочу версію `v0.1.0` з GHCR:

```bash
docker run --rm -p 8000:8000 ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.0
curl http://127.0.0.1:8000/health
```

Відповідь `/health`:

```json
{"status":"ok","version":"0.1.0"}
```

Час від першого запуску `v0.1.1` до зеленого `/health` на `v0.1.0` склав **1 хвилину** (`1 хв`).

## Що далі

Після відновлення сервісу перевірено коректний запуск `v0.1.1` із явною передачею змінної оточення `APP_ENV`:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
```

Образ залишився тим самим — змінилася лише конфігурація запуску. У `README.md` оновлено команду запуску з релізу на `v0.1.1` із `-e APP_ENV=production`, щоб копіювання команди з документації одразу піднімало сервіс.

## Що зробили б інакше

- У `CHANGELOG.md` та release notes для `v0.1.1` варто було винести явне попередження про breaking-зміну конфігурації (обов'язковий `-e APP_ENV=...`) і приклад оновленої команди `docker run`.
- Додати в CI smoke-перевірку запуску зібраного контейнера (або тест `lifespan` із `TestClient(app)` у контекстному менеджері `with`), щоб помилки старту ловилися ще до публікації тега.
- Оновлювати команду запуску в `README.md` у тому самому pull request, який змінює вимоги до змінних оточення.
