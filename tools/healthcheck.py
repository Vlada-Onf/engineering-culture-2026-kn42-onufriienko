#!/usr/bin/env python3
"""Перевірка живості: стукає в <адреса>/health і каже кодом виходу, чи сервіс живий.

Запуск:

    python3 tools/healthcheck.py http://127.0.0.1:8000
    echo $?        0, якщо /health відповів 200; 1, якщо ні

Тільки стандартна бібліотека. Таймаут обов'язковий: перевірка, яка висить
вічно, гірша за її відсутність.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT = 3.0


def main() -> int:
    if len(sys.argv) < 2:
        print("Використання: python3 tools/healthcheck.py http://127.0.0.1:8000", file=sys.stderr)
        return 2
    url = sys.argv[1].rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as error:
        print(f"FAIL {url}: {type(error).__name__}", file=sys.stderr)
        return 1
    if status == 200:
        print(f"OK {url}: 200")
        return 0
    print(f"FAIL {url}: {status}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
