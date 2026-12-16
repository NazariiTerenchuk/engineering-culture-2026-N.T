# Рев'ю згенерованого патча звітів (`src/app/reports.py`)

## Знахідка 1. Виклик неіснуючого методу `write_row`

Що не так. У `src/app/reports.py:31` викликається `writer.write_row(_as_row(item))`, хоча в стандартному `csv.writer` метод називається `writerow` (як на рядку 28).

Чим загрожує. Щойно в сховищі з'являється хоча б один запис, виклик `build_csv` і запит `GET /reports/export.csv` падають з `AttributeError: '_csv.writer' object has no attribute 'write_row'` (HTTP 500).

Як перевірено. Створив запис через `POST /items` і викликав `GET /reports/export.csv` — отримав 500 з `AttributeError`; після заміни на `writerow` і додавання `test_export_csv_returns_created_item` тест проходить.

## Знахідка 2. Path traversal при збереженні файлу експорту

Що не так. У `src/app/reports.py:65` параметр `filename` від клієнта передається в `os.path.join(EXPORT_DIR, filename)` без перевірки на `..`, роздільники шляху або абсолютний шлях.

Чим загрожує. Запит `GET /reports/export.csv?filename=../escaped.csv` дозволяє записати файл за межі теки `exports/` у довільне місце файлової системи, доступне процесу.

Як перевірено. Надіслав запит `GET /reports/export.csv?filename=../escaped.csv` на початковому модулі — файл створився за межами `exports/`; після додавання `_safe_export_path` запит повертає `422` (покрито `test_export_csv_rejects_path_traversal`).

## Знахідка 3. Порожній тест експорту, який завжди зелений

Що не так. У `tests/test_reports.py:18-23` тест `test_export_contains_every_item` викликає `storage.clear()`, не створює жодного запису й ітерує `for item in storage.list_all(): assert item.title in output`.

Чим загрожує. Цикл виконується нуль разів, тому тест проходить навіть тоді, коли `build_csv` падає з `AttributeError` на першому ж записі; він створює хибне відчуття покриття в CI.

Як перевірено. Початковий прогін `make test` був зеленим попри непрацюючий `build_csv`; тест замінено на `test_export_csv_returns_created_item` та `test_export_csv_rejects_path_traversal`, які падають на початковому модулі.

## Знахідка 4. Зайва абстракція `ReportFormatterFactory` для одного формату

Що не так. У `src/app/reports.py:35-52` оголошено три сутності (`ReportFormatter`, `CsvReportFormatter`, `ReportFormatterFactory`) лише для того, щоб викликати одну функцію `build_csv`.

Чим загрожує. Додає 18 рядків шаблонного коду без жодної другої реалізації, ускладнює читання та кожне наступне розширення ендпойнта експорту.

Як перевірено. Переглянув диф `src/app/reports.py` і прибрав ієрархію класів на користь прямого виклику `build_csv(storage.list_all())` без зміни контракту API.
