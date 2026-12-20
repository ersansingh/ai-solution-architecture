"""T-03: residency and attestation refusal, checked against the OPA bundle and the Python implementation.

Implements: T-03, FR-SOV-03, FR-SOV-04, BR-01
Scenarios come from the requirement acceptance criteria and plan section 1, not from the code:
  * FR-SOV-03: EU customer data is never sent to NA or APAC endpoints, in any failover state.
  * FR-SOV-04: an endpoint without a current zero-retention agreement on file is refused.
  * Plan section 1: no PRC region; `claude-fable-5-2` is forbidden (30-day retention).
Both implementations must agree on every scenario. The OPA binary comes from `$OPA_BIN` or `PATH`; without it the
OPA half is skipped with a loud reason and CI installs it (a skipped OPA half is NOT a pass of T-03).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from globalbank_sovereign_aml_ai_platform.gateway.policy import decide

REPO = Path(__file__).resolve().parents[4]
POLICY_DIR = REPO / "apps" / "globalbank-sovereign-aml-ai-platform" / "policy"
OPA = os.environ.get("OPA_BIN") or shutil.which("opa")
NOW = "2026-12-20T09:00:00Z"
GOOD = {"zero_retention": True, "no_training": True, "expires": "2027-06-30T00:00:00Z"}


def case(region: str, cls: str, cell: str, model: str = "claude-sonnet-5-5", att: Any = GOOD) -> dict[str, Any]:
    endpoint: dict[str, Any] = {"cell": cell, "model": model}
    if att is not None:
        endpoint["attestation"] = att
    return {"request": {"data_region": region, "classification": cls}, "endpoint": endpoint, "now": NOW}


# (id, input, expected allow)
SCENARIOS: list[tuple[str, dict[str, Any], bool]] = [
    ("na-customer-na-endpoint", case("na", "customer_data", "na"), True),
    ("eu-customer-eu-endpoint", case("eu", "customer_data", "eu"), True),
    ("apac-customer-apac-endpoint", case("apac", "customer_data", "apac"), True),
    ("eu-customer-na-endpoint", case("eu", "customer_data", "na"), False),
    ("eu-customer-apac-endpoint", case("eu", "customer_data", "apac"), False),
    ("na-customer-eu-endpoint", case("na", "customer_data", "eu"), False),
    ("apac-customer-na-endpoint", case("apac", "customer_data", "na"), False),
    ("eu-internal-na-endpoint", case("eu", "internal", "na"), False),
    ("public-crosses-cell", case("na", "public", "eu"), True),
    ("unknown-classification", case("eu", "restricted", "eu"), False),
    ("prc-region", case("cn", "customer_data", "cn"), False),
    ("prc-endpoint-for-public", case("na", "public", "cn"), False),
    ("no-attestation", case("eu", "customer_data", "eu", att=None), False),
    ("retention-30-days", case("eu", "customer_data", "eu", att={**GOOD, "zero_retention": False}), False),
    ("training-allowed", case("eu", "customer_data", "eu", att={**GOOD, "no_training": False}), False),
    ("attestation-expired", case("eu", "customer_data", "eu", att={**GOOD, "expires": "2026-12-19T00:00:00Z"}), False),
    (
        "expiry-without-timezone",
        case("eu", "customer_data", "eu", att={**GOOD, "expires": "2027-06-30T00:00:00"}),
        False,
    ),
    ("expiry-basic-format", case("eu", "customer_data", "eu", att={**GOOD, "expires": "20270630T000000Z"}), False),
    ("expiry-date-only", case("eu", "customer_data", "eu", att={**GOOD, "expires": "2027-06-30"}), False),
    (
        "expiry-with-offset",
        case("eu", "customer_data", "eu", att={**GOOD, "expires": "2027-06-30T02:00:00+02:00"}),
        True,
    ),
    ("fable-5-2-forbidden", case("eu", "customer_data", "eu", model="claude-fable-5-2"), False),
    ("empty-input", {}, False),
    ("missing-now", {k: v for k, v in case("eu", "customer_data", "eu").items() if k != "now"}, False),
]
IDS = [s[0] for s in SCENARIOS]


@pytest.mark.covers("T-03", "FR-SOV-03", "FR-SOV-04", "BR-01")
@pytest.mark.parametrize(("name", "policy_input", "expected"), SCENARIOS, ids=IDS)
def test_python_policy_matches_requirements(name: str, policy_input: dict[str, Any], expected: bool) -> None:
    assert decide(policy_input).allow is expected, name


def _opa_eval(policy_input: dict[str, Any], query: str) -> Any:
    result = subprocess.run(  # noqa: S603 - fixed argv, no shell, trusted local binary
        [str(OPA), "eval", "--format", "json", "--data", str(POLICY_DIR), "--stdin-input", query],
        input=json.dumps(policy_input),
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return json.loads(result.stdout)["result"][0]["expressions"][0]["value"]


@pytest.mark.covers("T-03", "FR-SOV-03", "FR-SOV-04", "BR-01")
@pytest.mark.skipif(OPA is None, reason="opa binary not found (set OPA_BIN or install opa): T-03 OPA half NOT RUN")
@pytest.mark.parametrize(("name", "policy_input", "expected"), SCENARIOS, ids=IDS)
def test_opa_policy_matches_requirements(name: str, policy_input: dict[str, Any], expected: bool) -> None:
    assert _opa_eval(policy_input, "data.gateway.routing.allow") is expected, name


@pytest.mark.covers("T-03")
@pytest.mark.skipif(OPA is None, reason="opa binary not found (set OPA_BIN or install opa): parity NOT RUN")
@pytest.mark.parametrize(("name", "policy_input", "_expected"), SCENARIOS, ids=IDS)
def test_opa_and_python_give_the_same_reasons(name: str, policy_input: dict[str, Any], _expected: bool) -> None:
    opa_reasons = set(_opa_eval(policy_input, "data.gateway.routing.deny"))
    assert opa_reasons == set(decide(policy_input).reasons), name


@pytest.mark.covers("T-03")
@pytest.mark.skipif(OPA is None, reason="opa binary not found (set OPA_BIN or install opa): opa test NOT RUN")
def test_opa_unit_tests_pass() -> None:
    subprocess.run([str(OPA), "test", str(POLICY_DIR)], check=True, capture_output=True, timeout=120)  # noqa: S603
