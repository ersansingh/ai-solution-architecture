"""Plan section 1 guardrails that can be enforced in code today.

Implements: T-006, TC-39
- No transcript-derived features until the DPO approves Q-5 (OD-4): a registered feature whose name
  carries a transcript marker fails the check. Feast registration (M1, T-018) must call this.
- Source identities are read-only and campaign execution is never written to: `FORBIDDEN_PERMISSIONS`
  is the deny-list that IaC tests (qe/itest) and the publisher (T-042) share.
"""

from __future__ import annotations

from collections.abc import Iterable

TRANSCRIPT_MARKERS = ("transcript", "speech", "stt_", "call_text", "voice_text")

# Permission names that must never be granted to any platform identity (plan section 1, TC-39).
FORBIDDEN_PERMISSIONS = frozenset({"crm.write", "billing.write", "campaign.execute", "campaign.write"})


class GuardrailViolationError(Exception):
    """A plan guardrail would be broken."""


def transcript_features(names: Iterable[str]) -> list[str]:
    """Return the feature names that look transcript-derived (case-insensitive), sorted."""
    return sorted(n for n in names if any(marker in n.lower() for marker in TRANSCRIPT_MARKERS))


def assert_no_transcript_features(names: Iterable[str]) -> None:
    """Raise if any feature is transcript-derived."""
    bad = transcript_features(names)
    if bad:
        raise GuardrailViolationError(f"transcript-derived features are out of scope until Q-5 is approved: {bad}")


def assert_permissions_allowed(granted: Iterable[str]) -> None:
    """Raise if any granted permission is on the deny-list."""
    bad = sorted(set(granted) & FORBIDDEN_PERMISSIONS)
    if bad:
        raise GuardrailViolationError(f"forbidden permissions granted: {bad}")
