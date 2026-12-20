"""Unit tests for the health endpoint and the command line. Implements: M0-07"""

import logging
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from globalbank_sovereign_aml_ai_platform import __version__
from globalbank_sovereign_aml_ai_platform.__main__ import PORT, main
from globalbank_sovereign_aml_ai_platform.app import create_app
from globalbank_sovereign_aml_ai_platform.common.config import Settings


@pytest.mark.covers("M0-07")
def test_health_reports_service_cell_and_version_only() -> None:
    client = TestClient(create_app(Settings.from_env({"AML_CELL": "apac"})))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "gateway", "cell": "apac", "version": __version__}


@pytest.mark.covers("M0-07")
def test_interactive_docs_are_not_exposed() -> None:
    client = TestClient(create_app(Settings.from_env({})))
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 200  # contract, not UI


@pytest.mark.covers("M0-07")
def test_default_app_reads_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AML_CELL", "eu")
    assert TestClient(create_app()).get("/health").json()["cell"] == "eu"


@pytest.mark.covers("M0-07")
def test_version_flag_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == __version__


@pytest.mark.covers("M0-07")
def test_no_arguments_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert capsys.readouterr().out.strip() == __version__


@pytest.mark.covers("M0-07")
def test_check_config_logs_and_returns_zero(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("AML_ENVIRONMENT", "dev")
    try:
        assert main(["--check-config"]) == 0
        assert '"message": "config ok"' in capsys.readouterr().out
    finally:
        logging.getLogger().handlers.clear()


@pytest.mark.covers("M0-07")
def test_serve_starts_uvicorn_on_the_contract_port(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AML_CELL", "eu")
    try:
        with patch("uvicorn.run") as run:
            assert main(["--serve"]) == 0
        assert run.call_args.kwargs["port"] == PORT == 8000
    finally:
        logging.getLogger().handlers.clear()


@pytest.mark.covers("M0-07")
def test_invalid_environment_fails_at_startup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AML_CELL", "cn")
    with pytest.raises(ValueError, match="AML_CELL"):
        main(["--check-config"])
