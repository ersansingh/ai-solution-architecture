"""Unit tests for the plan section 1 guardrails. Implements: T-006, TC-39."""

import pytest

from customer_churn_prediction.guardrails import (
    FORBIDDEN_PERMISSIONS,
    GuardrailViolationError,
    assert_no_transcript_features,
    assert_permissions_allowed,
    transcript_features,
)


@pytest.mark.covers("TC-39")
def test_clean_feature_set_passes() -> None:
    assert_no_transcript_features(["tenure_months", "support_calls_30d", "late_payments_90d"])


@pytest.mark.covers("TC-39")
@pytest.mark.parametrize("name", ["call_Transcript_sentiment", "speech_rate", "STT_confidence", "call_text_len"])
def test_transcript_feature_is_rejected(name: str) -> None:
    with pytest.raises(GuardrailViolationError, match="transcript"):
        assert_no_transcript_features(["tenure_months", name])


def test_offenders_are_listed_sorted() -> None:
    assert transcript_features(["b_transcript", "a_transcript", "ok"]) == ["a_transcript", "b_transcript"]


def test_empty_feature_set_is_fine() -> None:
    assert_no_transcript_features([])


@pytest.mark.covers("TC-39")
@pytest.mark.parametrize("perm", sorted(FORBIDDEN_PERMISSIONS))
def test_forbidden_permission_is_rejected(perm: str) -> None:
    with pytest.raises(GuardrailViolationError, match="forbidden"):
        assert_permissions_allowed(["crm.read", perm])


@pytest.mark.covers("TC-39")
def test_read_only_permissions_pass() -> None:
    assert_permissions_allowed(["crm.read", "billing.read", "marketing.read"])
