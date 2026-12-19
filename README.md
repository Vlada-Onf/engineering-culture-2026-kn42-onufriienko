[![CI](https://github.com/Vlada-Onf/engineering-culture-2026-kn42-onufriienko/actions/workflows/ci.yml/badge.svg)](https://github.com/Vlada-Onf/engineering-culture-2026-kn42-onufriienko/actions/workflows/ci.yml)

# Бюро знахідок

## Призначення

Невеликий веб-сервіс для обліку загублених і знайдених речей. Той, хто знайшов
річ, додає запис з описом і датою. Той, хто загубив, переглядає список і
перевіряє, чи є серед записів його річ. Сервіс уміє показати список записів,
створити запис, прочитати один запис і відповісти на перевірку живості.

Статуси записів: `new` (знайдено, чекає на власника), `in_progress` (власник
відгукнувся), `done` (річ повернено власнику).

## Вимоги

- Python 3.12 або новіший
- `make`
- `git`
- Docker, тільки для запуску з релізу і для `make build`

Нічого не ставлячи, проєкт можна відкрити в GitHub Codespaces: кнопка «Code»,
вкладка «Codespaces», «Create codespace on main». Там уже є Python, `make` і
залежності.

## Запуск

### Локально

```bash
git clone https://github.com/Vlada-Onf/engineering-culture-2026-kn42-onufriienko.git
cd engineering-culture-2026-kn42-onufriienko
cp .env.example .env
echo "APP_ENV=local" >> .env
make run
```

Без `APP_ENV` сервіс не стартує, тому `.env` створюється до `make run`
([ADR 0003](docs/adr/0003-app-env-obovyazkova.md)). Перший запуск сам створить
`.venv` і поставить залежності, це займе хвилину. `make run` тримає термінал
зайнятим і сам перезапускає сервіс, коли ви правите код.

Перевірка, що сервіс живий (у другому вікні термінала):

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь: `{"status":"ok","version":"0.1.1"}`. Документація API:
http://127.0.0.1:8000/docs.

### З релізу

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 -e APP_ENV=production ghcr.io/vlada-onf/engineering-culture-2026-kn42-onufriienko:v0.1.1
```

Образ зібраний під linux/amd64; на Mac з Apple Silicon прапорець `--platform`
потрібен, на інших машинах нічого не змінює. Зупинити: `Ctrl+C`.

## Конфігурація

Змінні оточення читаються з `.env` (шаблон `.env.example`, сам `.env` у git не
потрапляє) або з оточення контейнера. Порожнє значення означає «взяти значення
за замовчуванням з `src/app/config.py`».

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_ENV` | назва оточення: `local`, `production` | немає, **обов'язкова**, без неї сервіс не стартує |
| `APP_NAME` | назва сервісу в лозі старту | `Starter Service` |
| `APP_HOST` | адреса, на якій слухає сервіс | `127.0.0.1` |
| `APP_PORT` | порт | `8000` |
| `APP_LOG_LEVEL` | рівень логів | `info` |
| `APP_RELOAD` | перезапуск при зміні коду (`1`/`0`) | `0`, `make run` ставить `1` |
| `INTERNAL_API_KEY` | ключ до `/summary` у заголовку `X-Internal-Key` | немає; без нього `/summary` віддає 503 |

Секрети в репозиторій не потрапляють, вони живуть у GitHub Secrets.

## Тести

```bash
make test
make lint
```

`make test` проганяє pytest; на свіжому клоні в кінці буде рядок на кшталт
`N passed` без `failed`. `make lint` перевіряє код ruff і має завершитись без
помилок.

Інші цілі: `make build` збирає образ, `make install` ставить залежності,
`make clean` прибирає `.venv` і кеші.

## Документація

- Сайт документації: https://vlada-onf.github.io/engineering-culture-2026-kn42-onufriienko/
- Тека [docs/](docs/): [runbook](docs/runbook.md), [ADR](docs/adr/),
  [відкат релізу](docs/rollback.md), [безпека](docs/security.md), [CI](docs/ci.md)
- [CONTRIBUTING.md](CONTRIBUTING.md), правила роботи над проєктом;
  [CHANGELOG.md](CHANGELOG.md), історія версій

Репозиторій публічний: реальних даних, прізвищ і контактів у ньому немає, усі
записи в сервісі вигадані.
