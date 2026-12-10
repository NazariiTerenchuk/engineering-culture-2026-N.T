# Контейнерний образ сервісу «Бюро знахідок».

FROM python:3.12-slim

WORKDIR /app

# Конфігурація передається через змінні оточення, а не через .env усередині образу.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності встановлюються окремим шаром до копіювання коду для кешування збірки.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо лише вихідний код застосунку (без .env і тестових файлів).
COPY src/ ./src/

# Запускаємо процес від непривілейованого користувача, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Оголошуємо порт і запускаємо сервіс тією самою точкою входу, що й make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
