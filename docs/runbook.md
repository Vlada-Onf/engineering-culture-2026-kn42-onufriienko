# Runbook

## Як запустити

З релізу, у фоні:

```bash
docker run -d --name lost-found --platform linux/amd64 -p 8000:8000 -e APP_ENV=production ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.1
```

Локально з клону:

```bash
cp .env.example .env
echo "APP_ENV=local" >> .env
make run
```

Без `APP_ENV` сервіс не стартує: `RuntimeError: Змінна оточення APP_ENV не задана`
(ADR 0003).

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікувано: `{"status":"ok","version":"0.1.1"}` (з `v0.1.0` буде `"version":"0.1.0"`).

```bash
docker ps --filter name=lost-found
```

Очікувано: рядок з `lost-found` і статусом `Up`.

## Де логи

Сервіс пише логи в stdout, у файл нічого не пишеться.

```bash
docker logs --tail 50 lost-found
```

Локально логи йдуть у той термінал, де запущений `make run`.

## Як відкотити реліз

Повний порядок і розбір: [rollback.md](rollback.md). Відкат починається з цього:

```bash
docker stop lost-found && docker rm lost-found
docker run -d --name lost-found --platform linux/amd64 -p 8000:8000 ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.0
curl http://127.0.0.1:8000/health
```

Очікувано: `{"status":"ok","version":"0.1.0"}`.