"""Unit tests for env-driven settings. Implements: M0-07"""

import pytest

from globalbank_sovereign_aml_ai_platform.common.config import ConfigError, Settings


@pytest.mark.covers("M0-07")
def test_defaults_are_safe_local_values() -> None:
    s = Settings.from_env({})
    assert (s.environment, s.log_level, s.cell, s.service) == ("local", "INFO", "na", "gateway")


@pytest.mark.covers("M0-07")
def test_values_are_normalised() -> None:
    s = Settings.from_env({"AML_ENVIRONMENT": " DEV ", "AML_LOG_LEVEL": "debug", "AML_CELL": "EU"})
    assert (s.environment, s.log_level, s.cell) == ("dev", "DEBUG", "eu")


@pytest.mark.covers("M0-07", "NFR-05")
@pytest.mark.parametrize("cell", ["cn", "prc", "us-east-1", "", "global"])
def test_cell_must_be_a_known_jurisdiction_never_prc(cell: str) -> None:
    with pytest.raises(ConfigError, match="AML_CELL"):
        Settings.from_env({"AML_CELL": cell})


@pytest.mark.covers("M0-07")
@pytest.mark.parametrize(
    ("name", "value"),
    [("AML_ENVIRONMENT", "production"), ("AML_LOG_LEVEL", "TRACE"), ("AML_SERVICE", "rag")],
)
def test_invalid_values_are_rejected(name: str, value: str) -> None:
    with pytest.raises(ConfigError, match=name):
        Settings.from_env({name: value})


@pytest.mark.covers("M0-07")
def test_from_env_reads_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AML_CELL", "apac")
    assert Settings.from_env().cell == "apac"
