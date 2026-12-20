"""Unit tests for the endpoint registry. Implements: M1-05, FR-SOV-04, FR-SOV-03, BR-01"""

from datetime import UTC, datetime, timedelta

import pytest

from globalbank_sovereign_aml_ai_platform.gateway.endpoints import (
    Attestation,
    EnablementRefused,
    Endpoint,
    EndpointRegistry,
)
from globalbank_sovereign_aml_ai_platform.gateway.policy import ATTESTATION_MISSING, NO_ZERO_RETENTION

NOW = datetime(2026, 12, 20, 9, 0, tzinfo=UTC)


def attestation(*, zero: bool = True, days: int = 90) -> Attestation:
    return Attestation(reference="ATT-1", zero_retention=zero, no_training=True, expires=NOW + timedelta(days=days))


def endpoint(eid: str, cell: str, tier: str = "managed", att: Attestation | None = None) -> Endpoint:
    return Endpoint(eid, cell, tier, "claude-sonnet-5-5", att if att is not None else attestation())


@pytest.mark.covers("FR-SOV-04", "T-03")
def test_registration_does_not_enable() -> None:
    reg = EndpointRegistry()
    reg.register(endpoint("eu-1", "eu"))
    assert reg.snapshot() == {"eu-1": False}
    assert reg.candidates(data_region="eu", classification="customer_data", now=NOW) == []


@pytest.mark.covers("FR-SOV-04", "T-03")
def test_endpoint_without_attestation_cannot_be_enabled() -> None:
    reg = EndpointRegistry()
    reg.register(Endpoint("eu-x", "eu", "managed", "claude-sonnet-5-5", None))
    with pytest.raises(EnablementRefused) as err:
        reg.enable("eu-x", now=NOW)
    assert ATTESTATION_MISSING in err.value.reasons
    assert reg.snapshot() == {"eu-x": False}


@pytest.mark.covers("FR-SOV-04", "T-03")
def test_endpoint_without_zero_retention_cannot_be_enabled() -> None:
    reg = EndpointRegistry()
    reg.register(endpoint("eu-2", "eu", att=attestation(zero=False)))
    with pytest.raises(EnablementRefused, match="eu-2") as err:
        reg.enable("eu-2", now=NOW)
    assert NO_ZERO_RETENTION in err.value.reasons


@pytest.mark.covers("FR-SOV-03", "BR-01", "T-03")
def test_candidates_never_include_another_cell_for_customer_data() -> None:
    reg = EndpointRegistry()
    for eid, cell in (("eu-m", "eu"), ("na-m", "na"), ("apac-m", "apac")):
        reg.register(endpoint(eid, cell))
        reg.enable(eid, now=NOW)
    got = reg.candidates(data_region="eu", classification="customer_data", now=NOW)
    assert [e.endpoint_id for e in got] == ["eu-m"]


@pytest.mark.covers("FR-SOV-03", "BR-01", "T-03")
def test_all_eu_endpoints_down_leaves_no_candidate_not_a_foreign_one() -> None:
    reg = EndpointRegistry()
    reg.register(endpoint("eu-m", "eu"))
    reg.register(endpoint("na-m", "na"))
    reg.enable("eu-m", now=NOW)
    reg.enable("na-m", now=NOW)
    reg.disable("eu-m")
    assert reg.candidates(data_region="eu", classification="customer_data", now=NOW) == []


@pytest.mark.covers("BR-01", "T-03")
def test_candidates_keep_tier_registration_order() -> None:
    reg = EndpointRegistry()
    for eid, tier in (("eu-a", "managed"), ("eu-b", "regional"), ("eu-c", "slm")):
        reg.register(endpoint(eid, "eu", tier))
        reg.enable(eid, now=NOW)
    got = reg.candidates(data_region="eu", classification="customer_data", now=NOW)
    assert [e.tier for e in got] == ["managed", "regional", "slm"]


@pytest.mark.covers("FR-SOV-04", "T-03")
def test_attestation_that_lapses_after_enabling_stops_serving() -> None:
    reg = EndpointRegistry()
    reg.register(endpoint("eu-m", "eu", att=attestation(days=1)))
    reg.enable("eu-m", now=NOW)
    later = NOW + timedelta(days=2)
    assert reg.candidates(data_region="eu", classification="customer_data", now=later) == []


@pytest.mark.covers("FR-SOV-04")
def test_reregistering_disables_the_endpoint() -> None:
    reg = EndpointRegistry()
    reg.register(endpoint("eu-m", "eu"))
    reg.enable("eu-m", now=NOW)
    reg.register(endpoint("eu-m", "eu"))
    assert reg.snapshot() == {"eu-m": False}


@pytest.mark.covers("M1-05")
def test_unknown_tier_is_rejected() -> None:
    with pytest.raises(ValueError, match="tier"):
        EndpointRegistry().register(endpoint("x", "eu", tier="turbo"))
