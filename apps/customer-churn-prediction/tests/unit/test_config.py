"""Unit tests for config loading. Implements: T-006, OD-10."""

import pytest

from customer_churn_prediction.config import ConfigError, Settings


def test_defaults_are_local_info_centralindia() -> None:
    s = Settings.from_env({})
    assert (s.environment, s.log_level, s.region) == ("local", "INFO", "centralindia")


@pytest.mark.parametrize("env", ["local", "dev", "staging", "prod"])
def test_all_plan_environments_accepted(env: str) -> None:
    assert Settings.from_env({"CHURN_ENVIRONMENT": env}).environment == env


def test_values_are_normalised() -> None:
    s = Settings.from_env({"CHURN_ENVIRONMENT": " DEV ", "CHURN_LOG_LEVEL": "debug", "CHURN_REGION": "SouthIndia"})
    assert (s.environment, s.log_level, s.region) == ("dev", "DEBUG", "southindia")


@pytest.mark.parametrize(
    "bad",
    [
        {"CHURN_ENVIRONMENT": "pre-prod"},
        {"CHURN_ENVIRONMENT": ""},
        {"CHURN_LOG_LEVEL": "TRACE"},
        {"CHURN_REGION": "central india"},
        {"CHURN_REGION": ""},
    ],
)
def test_invalid_values_fail_fast(bad: dict[str, str]) -> None:
    with pytest.raises(ConfigError):
        Settings.from_env(bad)


def test_reads_process_environment_when_not_given(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CHURN_ENVIRONMENT", "staging")
    assert Settings.from_env().environment == "staging"
