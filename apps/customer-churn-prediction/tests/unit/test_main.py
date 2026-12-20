"""Unit tests for the CLI entry point. Implements: T-006."""

import json

import pytest

import customer_churn_prediction
from customer_churn_prediction.__main__ import main


def test_version_is_printed(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == customer_churn_prediction.__version__


def test_check_config_logs_json(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("CHURN_ENVIRONMENT", "dev")
    assert main(["--check-config"]) == 0
    assert json.loads(capsys.readouterr().out.strip().splitlines()[-1])["environment"] == "dev"


def test_check_config_rejects_bad_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CHURN_ENVIRONMENT", "nope")
    with pytest.raises(ValueError, match="CHURN_ENVIRONMENT"):
        main(["--check-config"])
