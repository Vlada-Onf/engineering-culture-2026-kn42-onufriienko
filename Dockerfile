# Образ сервісу. Збирається командою make build.

FROM python:3.12-slim

WORKDIR /app

# Налаштування приходять тільки зі змінних оточення, .env в образ не копіюється.
# PYTHONPATH, бо код лежить у src/app; APP_HOST=0.0.0.0, щоб сервіс був доступний ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: зміна коду не перевстановлює пакети.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес працює від звичайного користувача app, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Порт і запуск такі самі, як у make run: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
