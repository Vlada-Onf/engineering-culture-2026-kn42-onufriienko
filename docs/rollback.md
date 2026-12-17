# Відкат 0.1.1 на 0.1.0

## Що сталось

Запустила 0.1.1 без змінної APP_ENV о 01:47:54:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.1
```

Сервіс не стартував:

```
ERROR:    Traceback (most recent call last):
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Останній рядок traceback прямо каже, чого бракує: змінної APP_ENV. Образ при цьому цілий, завантажився без помилок, тож проблема в конфігурації запуску, а не в збірці. На це пішло близько 10 секунд.

## Що зробили

Відкотилась на попередню версію, яка працює без APP_ENV:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.0
curl http://127.0.0.1:8000/health
```

Відповідь: {"status":"ok","version":"0.1.0"}. Від першого запуску 0.1.1 (01:47:54) до зеленого /health на 0.1.0 (01:49:06) минуло 1 хв.

## Що далі

0.1.1 запускається правильно, якщо передати змінну:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 -e APP_ENV=production ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.1
```

Образ той самий, змінилась тільки конфігурація запуску. У README тепер стоїть ця команда.

## Що зробили б інакше

У release notes 0.1.1 одразу виділила б жирним, що без APP_ENV сервіс не стартує, і дала б готову команду запуску. Перед тегом запустила б новий образ локально без змінної, а не покладалась тільки на зелений CI, бо тести не піднімають сервер як у контейнері.
