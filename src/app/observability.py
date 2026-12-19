"""Спостережуваність: JSON-логи, request_id і лічильники для /metrics.

Один запит дає один рядок JSON у stdout. Лічильники живуть у пам'яті процесу
і після перезапуску починаються з нуля.
"""

import json
import logging
import sys
import time
import uuid
from collections import deque
from datetime import datetime, timezone

from fastapi import FastAPI, Request


class JsonFormatter(logging.Formatter):
    """Перетворює запис логу на один рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        line.update(getattr(record, "fields", {}))
        return json.dumps(line, ensure_ascii=False)


logger = logging.getLogger("app")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def log_event(event: str, level: int = logging.INFO, **fields) -> None:
    """Пише подію з довільними полями: log_event("item.created", item_id=7)."""
    logger.log(level, event, extra={"fields": fields})


class Metrics:
    """Лічильники в пам'яті: скільки запитів, скільки 5xx, коди і тривалість."""

    def __init__(self) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: dict[str, int] = {}
        self.durations: deque[float] = deque(maxlen=10_000)

    def record(self, status: int, duration_ms: float) -> None:
        self.requests_total += 1
        if status >= 500:
            self.errors_total += 1
        key = str(status)
        self.status_codes[key] = self.status_codes.get(key, 0) + 1
        self.durations.append(duration_ms)

    def p95(self) -> float:
        if not self.durations:
            return 0.0
        ordered = sorted(self.durations)
        index = min(len(ordered) - 1, round(0.95 * (len(ordered) - 1)))
        return round(ordered[index], 2)

    def snapshot(self) -> dict:
        return {
            "requests_total": self.requests_total,
            "errors_total": self.errors_total,
            "status_codes": dict(sorted(self.status_codes.items())),
            "duration_ms_p95": self.p95(),
        }


metrics = Metrics()


def level_for(status: int) -> int:
    """info до 400, warning від 400, error від 500."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


def setup(app: FastAPI) -> None:
    """Вішає на застосунок middleware і ендпойнт /metrics."""

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = uuid.uuid4().hex[:8]
        started = time.perf_counter()
        fields = {"request_id": request_id, "method": request.method, "path": request.url.path}
        try:
            response = await call_next(request)
        except Exception as error:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            metrics.record(500, duration_ms)
            log_event(
                "request",
                logging.ERROR,
                **fields,
                status=500,
                duration_ms=duration_ms,
                error=type(error).__name__,
            )
            raise
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(response.status_code, duration_ms)
        log_event(
            "request",
            level_for(response.status_code),
            **fields,
            status=response.status_code,
            duration_ms=duration_ms,
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/metrics")
    def get_metrics() -> dict:
        """Лічильники сервісу з моменту старту процесу."""
        return metrics.snapshot()
