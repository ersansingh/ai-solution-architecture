"""Unit tests for JSON logging and redaction. Implements: T-006, NFR-08."""

import json
import logging

import pytest

from customer_churn_prediction.logging_setup import JsonFormatter, configure_logging


def _record(**extra: object) -> logging.LogRecord:
    rec = logging.LogRecord("t", logging.INFO, __file__, 1, "hello %s", ("world",), None)
    rec.__dict__.update(extra)
    return rec


def test_record_is_one_json_object_with_core_fields() -> None:
    out = json.loads(JsonFormatter().format(_record(customer_ref="c-123")))
    assert out["message"] == "hello world"
    assert out["level"] == "INFO"
    assert out["customer_ref"] == "c-123"
    assert out["ts"].endswith("+00:00")


@pytest.mark.parametrize("key", ["email", "Phone", "features", "token", "address", "name"])
def test_personal_and_secret_keys_are_dropped(key: str) -> None:
    out = json.loads(JsonFormatter().format(_record(**{key: "x"})))
    assert key not in out


def test_exception_is_included() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        rec = _record()
        rec.exc_info = sys.exc_info()
    assert "ValueError: boom" in json.loads(JsonFormatter().format(rec))["exc"]


def test_configure_logging_writes_json_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("INFO")
    logging.getLogger("x").info("ready", extra={"environment": "dev"})
    line = capsys.readouterr().out.strip().splitlines()[-1]
    assert json.loads(line)["environment"] == "dev"
    logging.getLogger().handlers.clear()
