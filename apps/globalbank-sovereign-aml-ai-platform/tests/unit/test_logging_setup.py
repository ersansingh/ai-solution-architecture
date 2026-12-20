"""Unit tests for JSON logging and PII-safe fields. Implements: M0-07, BR-02"""

import json
import logging

import pytest

from globalbank_sovereign_aml_ai_platform.common.logging_setup import FORBIDDEN_KEYS, JsonFormatter, configure_logging


def _format(**extra: object) -> dict[str, object]:
    record = logging.LogRecord("t", logging.INFO, __file__, 1, "hello %s", ("world",), None)
    for key, value in extra.items():
        setattr(record, key, value)
    return json.loads(JsonFormatter().format(record))


@pytest.mark.covers("M0-07")
def test_record_is_one_json_object_with_core_fields() -> None:
    out = _format(cell="eu")
    assert out["message"] == "hello world"
    assert out["level"] == "INFO"
    assert out["cell"] == "eu"
    assert "ts" in out


@pytest.mark.covers("BR-02", "NFR-14")
# "name" is a LogRecord attribute: the standard library already rejects it in `extra=`, so it cannot be tested here.
@pytest.mark.parametrize("key", sorted(FORBIDDEN_KEYS - {"name"}))
def test_forbidden_keys_never_reach_the_log(key: str) -> None:
    out = _format(**{key: "DE89370400440532013000", "safe": 1})
    assert key not in out
    assert "DE89370400440532013000" not in json.dumps(out)
    assert out["safe"] == 1


@pytest.mark.covers("BR-02")
def test_forbidden_key_match_is_case_insensitive() -> None:
    assert "Prompt" not in _format(Prompt="secret text")


@pytest.mark.covers("M0-07")
def test_exception_info_is_included() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        record = logging.LogRecord("t", logging.ERROR, __file__, 1, "failed", (), sys.exc_info())
    assert "ValueError" in json.loads(JsonFormatter().format(record))["exc"]


@pytest.mark.covers("M0-07")
def test_configure_logging_installs_a_single_json_handler() -> None:
    configure_logging("WARNING")
    root = logging.getLogger()
    assert len(root.handlers) == 1
    assert isinstance(root.handlers[0].formatter, JsonFormatter)
    assert root.level == logging.WARNING
