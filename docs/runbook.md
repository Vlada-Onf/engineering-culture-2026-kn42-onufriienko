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
## Сервіс віддає 500

Як побачити: у лозі рядки з `"level": "error"` і полем `error`, у `/metrics` росте `errors_total`,
у звіті `tools/load.py` з'являється рядок `500`.

```bash
grep -c '"status": 500' service.log
grep '"status": 500' service.log | head -3
curl -s http://127.0.0.1:8000/metrics
```

Що зробити першим: зупинити шкоду, причину шукати потім.

1. Знайти файл і рядок, де впало (трасування лежить у тому ж лозі, після рядка з 500):

```bash
grep -n -m1 -A1 'src/app/' service.log
grep -n -m1 'Error:' service.log
```

2. Знайти останню злиту зміну. Якщо 500 почались після неї, відкотити її в гілці і злити через PR
   (прямий push у `main` захист не пропустить):

```bash
git log --oneline -5 main
git switch -c fix/revert-<коротка-назва>
git revert --no-edit <хеш>
```

3. Після злиття перезапустити сервіс і перевірити, що аварію закрито:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo $?
python3 tools/load.py --seconds 120
```

Очікувано: `0` і жодного рядка `500` у звіті. Прогін довший за 90 с, бо частина дефектів
(як у [постмортемі 2026-12-20](postmortems/2026-12-20-items-500-zero-division.md)) проявляється
лише через деякий час роботи процесу.

4. Протягом доби написати постмортем у `docs/postmortems/РРРР-ММ-ДД-назва.md`.
