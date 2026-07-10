"""Structured logging.

Every log line is emitted as a single JSON object so it can be shipped to any
log aggregator (CloudWatch, Datadog, Loki, ...) without a parsing pipeline.
A `request_id` is threaded through via `contextvars`, so any log statement
emitted while handling a request is automatically correlated with it, even
several function calls deep, without having to pass a request object around.
"""

import contextvars
import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

from app.core.config import settings

request_id_ctx_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "request_id", default=None
)

_RESERVED_LOG_RECORD_ATTRS = {
    "name",
    "msg",
    "args",
    "levelname",
    "levelno",
    "pathname",
    "filename",
    "module",
    "exc_info",
    "exc_text",
    "stack_info",
    "lineno",
    "funcName",
    "created",
    "msecs",
    "relativeCreated",
    "thread",
    "threadName",
    "processName",
    "process",
    "message",
    "taskName",
}


class JSONFormatter(logging.Formatter):
    """Renders each `LogRecord` as one line of JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        request_id = request_id_ctx_var.get()
        if request_id is not None:
            payload["request_id"] = request_id

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        # Anything passed via `extra={...}` gets merged in, so callers can do
        # `logger.info("event_name", extra={"user_id": 123})` and have it show
        # up as a structured field instead of interpolated into the message.
        for key, value in record.__dict__.items():
            if key not in _RESERVED_LOG_RECORD_ATTRS and key not in payload:
                payload[key] = value

        return json.dumps(payload, default=str)


class PlainFormatter(logging.Formatter):
    """Human-friendly formatter used for local dev when LOG_JSON=false."""

    def __init__(self) -> None:
        super().__init__("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter() if settings.LOG_JSON else PlainFormatter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(settings.LOG_LEVEL)

    # Uvicorn's own access logger duplicates what our request middleware
    # already logs (with more useful fields), so quiet it down.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
