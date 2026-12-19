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

Стан сервісу і лічильники з моменту старту (обнуляються при перезапуску):

```bash
curl http://127.0.0.1:8000/metrics
```

Очікувано: `requests_total`, `errors_total` (тільки 5xx), `status_codes`,
`duration_ms_p95`.

Перевірка кодом виходу, для скриптів і нічних перевірок:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
echo $?
```

Очікувано: `0`, поки сервіс живий; `1`, якщо `/health` не відповів 200 за 3 секунди.

## Де логи

Сервіс пише логи в stdout, у файл нічого не пишеться.

```bash
docker logs --tail 50 lost-found
```

Локально логи йдуть у той термінал, де запущений `make run`.

Кожен запит пише один рядок JSON у stdout: `ts` (UTC), `level`, `event`,
`request_id`, `method`, `path`, `status`, `duration_ms`. Рівень `warning`
означає 4xx, `error` означає 5xx. `request_id` повертається клієнту в
заголовку `X-Request-ID`, за ним шукається конкретний запит.

Локально зручно писати лог у файл і шукати в ньому:

```bash
make run > service.log 2>&1
grep '"level": "error"' service.log
grep '"request_id": "372cb86d"' service.log
```

## Як відкотити реліз

Повний порядок і розбір: [rollback.md](rollback.md). Відкат починається з цього:

```bash
docker stop lost-found && docker rm lost-found
docker run -d --name lost-found --platform linux/amd64 -p 8000:8000 ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.0
curl http://127.0.0.1:8000/health
```

Очікувано: `{"status":"ok","version":"0.1.0"}`.