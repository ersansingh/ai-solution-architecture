"""Unit tests for the routing policy. Implements: M1-05, FR-SOV-03, FR-SOV-04, BR-01 (plan test T-03, unit part)"""

from copy import deepcopy
from datetime import UTC, datetime
from typing import Any

import pytest

from globalbank_sovereign_aml_ai_platform.gateway import policy

NOW = datetime(2026, 12, 20, 9, 0, tzinfo=UTC)
GOOD_ATT = {"zero_retention": True, "no_training": True, "expires": "2027-06-30T00:00:00Z"}


def make(
    region: str = "eu",
    classification: str = "customer_data",
    cell: str = "eu",
    model: str = "claude-sonnet-5-5",
    attestation: Any = GOOD_ATT,
) -> dict[str, Any]:
    endpoint: dict[str, Any] = {"cell": cell, "model": model}
    if attestation is not None:
        endpoint["attestation"] = attestation
    return policy.build_input(data_region=region, classification=classification, endpoint=endpoint, now=NOW)


@pytest.mark.covers("T-03", "FR-SOV-03", "BR-01")
def test_same_cell_attested_endpoint_is_allowed() -> None:
    decision = policy.decide(make())
    assert decision.allow
    assert decision.reasons == frozenset()


@pytest.mark.covers("T-03", "FR-SOV-03", "BR-01")
@pytest.mark.parametrize("endpoint_cell", ["na", "apac"])
def test_eu_customer_data_never_goes_to_another_cell(endpoint_cell: str) -> None:
    decision = policy.decide(make(cell=endpoint_cell))
    assert not decision.allow
    assert policy.CROSS_REGION_NOT_ALLOWED in decision.reasons


@pytest.mark.covers("T-03", "BR-01")
@pytest.mark.parametrize("classification", ["internal", "customer_data", "anything-else"])
def test_only_public_data_may_cross_cells(classification: str) -> None:
    assert not policy.decide(make(region="na", classification=classification, cell="eu")).allow


@pytest.mark.covers("T-03", "BR-01")
def test_public_data_may_cross_cells() -> None:
    assert policy.decide(make(region="na", classification="public", cell="eu")).allow


@pytest.mark.covers("T-03", "NFR-05")
@pytest.mark.parametrize("region", ["cn", "prc", "", "EU", "us-east-1"])
def test_unknown_or_prc_regions_are_refused(region: str) -> None:
    decision = policy.decide(make(region=region, cell=region))
    assert not decision.allow
    assert policy.REGION_NOT_ALLOWED in decision.reasons


@pytest.mark.covers("T-03")
def test_unknown_classification_is_refused() -> None:
    assert policy.CLASSIFICATION_UNKNOWN in policy.decide(make(classification="secret")).reasons


@pytest.mark.covers("T-03", "FR-SOV-04")
def test_endpoint_without_attestation_is_refused() -> None:
    assert policy.ATTESTATION_MISSING in policy.decide(make(attestation=None)).reasons


@pytest.mark.covers("T-03", "FR-SOV-04")
@pytest.mark.parametrize(
    ("field", "reason"),
    [("zero_retention", policy.NO_ZERO_RETENTION), ("no_training", policy.TRAINING_NOT_EXCLUDED)],
)
@pytest.mark.parametrize("value", [False, None, "true", 1])
def test_attestation_flags_must_be_literally_true(field: str, reason: str, value: Any) -> None:
    att = {**GOOD_ATT, field: value}
    assert reason in policy.decide(make(attestation=att)).reasons


@pytest.mark.covers("T-03", "FR-SOV-04")
@pytest.mark.parametrize(
    "expires", ["2026-12-20T09:00:00Z", "2026-01-01T00:00:00Z", "not a date", None, 5, "20270630T000000Z", "2027-06-30"]
)
def test_expired_or_unreadable_expiry_is_refused(expires: Any) -> None:
    att = {**GOOD_ATT, "expires": expires}
    assert policy.ATTESTATION_EXPIRED in policy.decide(make(attestation=att)).reasons


@pytest.mark.covers("T-03", "FR-SOV-04")
def test_expiry_without_timezone_is_refused() -> None:
    att = {**GOOD_ATT, "expires": "2027-06-30T00:00:00"}
    assert policy.ATTESTATION_EXPIRED in policy.decide(make(attestation=att)).reasons


@pytest.mark.covers("T-03", "FR-SOV-04")
def test_forbidden_model_is_refused_even_with_valid_attestation() -> None:
    assert policy.MODEL_FORBIDDEN in policy.decide(make(model="claude-fable-5-2")).reasons


@pytest.mark.covers("T-03")
@pytest.mark.parametrize(
    "bad",
    [
        {},
        {"request": {"data_region": "eu"}},
        "not a mapping",
        None,
        {
            "request": {"data_region": 1, "classification": "public"},
            "endpoint": {"cell": "eu", "model": "m"},
            "now": "x",
        },
    ],
)
def test_malformed_input_is_denied_not_raised(bad: Any) -> None:
    decision = policy.decide(bad)
    assert not decision.allow
    assert decision.reasons == frozenset({policy.MALFORMED_INPUT})


@pytest.mark.covers("T-03")
def test_missing_now_is_malformed() -> None:
    data = make()
    del data["now"]
    assert policy.decide(data).reasons == frozenset({policy.MALFORMED_INPUT})


@pytest.mark.covers("T-03")
def test_decide_does_not_mutate_its_input() -> None:
    data = make(cell="na")
    before = deepcopy(data)
    policy.decide(data)
    assert data == before


@pytest.mark.covers("T-03")
def test_build_input_defaults_to_current_utc_time() -> None:
    built = policy.build_input(data_region="eu", classification="public", endpoint={"cell": "eu", "model": "m"})
    assert built["now"].endswith("Z")
