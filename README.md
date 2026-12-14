# Бюро знахідок

[![CI](https://github.com/NazariiTerenchuk/engineering-culture-2026-N.T/actions/workflows/ci.yml/badge.svg)](https://github.com/NazariiTerenchuk/engineering-culture-2026-N.T/actions/workflows/ci.yml)

## Призначення

Веб-сервіс «Бюро знахідок» на базі FastAPI для обліку загублених і знайдених речей (ключі, навушники, парасольки, зарядні пристрої тощо). Сервіс дозволяє створювати записи, переглядати список із фільтрацією за статусом та сортуванням за датою створення, оновлювати статус знахідки і формувати службове текстове зведення. Продукт орієнтований на відвідувачів та адміністраторів приміщення або кампусу, яким потрібен простий централізований реєстр.

Усі тестові дані в сервісі вигадані; персональні дані реальних людей у репозиторії не зберігаються.

## Вимоги

- **Запуск із готового образу:** Docker (версія 24+).
- **Локальний запуск і розробка:** Python 3.12 або новіший та `make` (Linux/macOS або WSL/Git Bash на Windows).
- **Без локального встановлення:** GitHub Codespaces (конфігурація `.devcontainer/` у репозиторії).

## Запуск

### Із релізного образу (GHCR)

Запуск готового контейнерного образу однією командою:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nazariiterenchuk/engineering-culture-2026-n.t:v0.1.1
```

### Локально з репозиторію

```bash
git clone https://github.com/NazariiTerenchuk/engineering-culture-2026-N.T.git
cd engineering-culture-2026-N.T
cp .env.example .env
```

Додайте `APP_ENV=local` у створений `.env`, після чого запустіть сервіс:

```bash
make run
```

Під час першого запуску `make run` створить `.venv` і встановить залежності. Інтерактивна документація API буде доступна на `http://127.0.0.1:8000/docs`.

### Перевірка, що сервіс живий

В окремому вікні термінала виконайте:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь (`HTTP 200`):

```json
{"status":"ok","version":"0.1.1"}
```

## Конфігурація

Конфігурація читається зі змінних оточення (`src/app/config.py` і `src/app/summary.py`). Скопіюйте `.env.example` у `.env` і заповніть потрібні значення. Файл `.env` ігнорується git.

| Змінна | За замовчуванням | Опис |
| --- | --- | --- |
| `APP_ENV` | *(обов'язкова)* | Назва середовища (`local`, `test`, `production`). Без неї сервер не стартує |
| `APP_NAME` | `Starter Service` | Назва сервісу в OpenAPI та при старті |
| `APP_HOST` | `127.0.0.1` (`0.0.0.0` у Docker) | Адреса, на якій слухає HTTP-сервер |
| `APP_PORT` | `8000` | Порт HTTP-сервера |
| `APP_LOG_LEVEL` | `info` | Рівень деталізації логів |
| `APP_RELOAD` | `0` | Автоперезавантаження при зміні файлів (`1`/`true`/`yes`) |
| `INTERNAL_API_KEY` | *(порожньо)* | Ключ для заголовка `X-Internal-Key` на `/summary` (без нього ендпойнт повертає `503`) |

## Тести

Запуск автотестів і перевірки стилю коду:

```bash
make test
make lint
```

Очікуваний результат: `pytest` завершується зі статусом `passed` (усі тести сервісу, інтеграційні тести та `tests/legacy/`), а `make lint` (`ruff format --check .` + `ruff check .`) виводить `All checks passed!`.

### Контракт Makefile

| Команда | Призначення |
| --- | --- |
| `make install` | Створити `.venv` і встановити залежності |
| `make lint` | Перевірити форматування та правила лінтера (`ruff`) |
| `make test` | Запустити автотести (`pytest`) |
| `make run` | Підняти сервіс локально |
| `make build` | Зібрати Docker-образ (`docker build`) |
| `make clean` | Прибрати `.venv` і кеші |

## Документація

- **Сайт документації (GitHub Pages):** https://nazariiterenchuk.github.io/engineering-culture-2026-N.T/
- **Каталог документації в репозиторії:** [docs/](docs/index.md)
  - [Runbook експлуатації](docs/runbook.md)
  - [Безпека сервісу та модель загроз](docs/security.md)
  - [Порядок відкату релізу](docs/rollback.md)
  - [Опис CI-пайплайна](docs/ci.md)
  - [ADR 0001 — Лінтер і форматер](docs/adr/0001-code-style.md)
  - [ADR 0002 — Рефакторинг pricing.py](docs/adr/0002-pricing-refactoring.md)
  - [ADR 0003 — Ключ доступу в оточенні](docs/adr/0003-internal-key-in-env.md)
