"""JSON logs to stdout. Personal data, prompts and model output never go into a log record.

Implements: M0-07, BR-02, NFR-14
Callers pass pseudonymised IDs and token counts only. `FORBIDDEN_KEYS` are dropped as a second line of defence, so
a careless `extra={"prompt": ...}` cannot leak: telemetry must carry no PII (plan section 13).
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

FORBIDDEN_KEYS = frozenset(
    {
        "name",
        "customer_name",
        "email",
        "phone",
        "address",
        "iban",
        "account",
        "account_number",
        "card_number",
        "national_id",
        "prompt",
        "messages",
        "completion",
        "content",
        "text",
        "password",
        "token",
        "secret",
        "authorization",
    }
)
_RESERVED = frozenset(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    """One JSON object per line with UTC timestamp, level, logger, message and extra fields."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in record.__dict__.items():
            if key in _RESERVED or key.startswith("_") or key.lower() in FORBIDDEN_KEYS:
                continue
            payload[key] = value
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str, sort_keys=True)


def configure_logging(level: str = "INFO") -> None:
    """Replace root handlers with a single JSON handler on stdout."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
