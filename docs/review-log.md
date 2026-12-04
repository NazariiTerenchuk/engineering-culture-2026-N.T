# Журнал рев'ю

## ЛР3

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу (таблиця ротації ще не опублікована): знайдено баг у зрізі пагінації `items[offset:limit]` замість `items[offset : offset + limit]`, відсутність валідації від'ємних `limit`/`offset` та зайвий повторний виклик `storage.list_all()`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу (таблиця ротації ще не опублікована): знайдено обчислення `datetime.now(UTC)` в аргументі за замовчуванням із затиранням `created_at`, створення нового запису замість `404` для неіснуючого `id` та використання `ItemCreate` замість моделі часткового оновлення.

Примітка щодо власного PR рефакторингу (#15): сторонніх коментарів до моменту злиття не надійшло.
