"""Endpoint registry: which model endpoints exist, and which of them may be enabled.

Implements: M1-05, FR-SOV-04, FR-SOV-03, BR-01
Registration records an endpoint but leaves it disabled. `enable` refuses an endpoint without a current
zero-retention, no-training attestation (requirements FR-SOV-04 acceptance criterion). `candidates` returns only
enabled endpoints in the data's own cell for anything but public data, in the order tiers were registered, so a
failover never leaves the cell with customer data (FR-GW-02 uses this ordering in M1-06).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from globalbank_sovereign_aml_ai_platform.gateway.policy import build_input, decide

TIERS = ("managed", "regional", "slm")


class EnablementRefused(ValueError):  # noqa: N818 - reads as the decision it reports
    """Raised when an endpoint may not be enabled; `reasons` are policy reason codes."""

    def __init__(self, endpoint_id: str, reasons: frozenset[str]) -> None:
        super().__init__(f"endpoint {endpoint_id!r} cannot be enabled: {sorted(reasons)}")
        self.reasons = reasons


@dataclass(frozen=True)
class Attestation:
    """Contractual evidence (reference only, never the contract) that an endpoint keeps no prompts."""

    reference: str
    zero_retention: bool
    no_training: bool
    expires: datetime

    def as_input(self) -> dict[str, Any]:
        return {
            "reference": self.reference,
            "zero_retention": self.zero_retention,
            "no_training": self.no_training,
            "expires": self.expires.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }


@dataclass(frozen=True)
class Endpoint:
    """One model endpoint in one sovereign cell."""

    endpoint_id: str
    cell: str
    tier: str
    model: str
    attestation: Attestation | None = None

    def as_input(self) -> dict[str, Any]:
        out: dict[str, Any] = {"cell": self.cell, "model": self.model, "tier": self.tier}
        if self.attestation is not None:
            out["attestation"] = self.attestation.as_input()
        return out


@dataclass
class EndpointRegistry:
    """In-memory registry. The persistent registry arrives with the gateway service (M1-05)."""

    _endpoints: dict[str, Endpoint] = field(default_factory=dict)
    _enabled: set[str] = field(default_factory=set)

    def register(self, endpoint: Endpoint) -> None:
        """Record an endpoint, disabled. Re-registering replaces it and disables it again."""
        if endpoint.tier not in TIERS:
            raise ValueError(f"tier must be one of {TIERS}, got {endpoint.tier!r}")
        self._endpoints[endpoint.endpoint_id] = endpoint
        self._enabled.discard(endpoint.endpoint_id)

    def enable(self, endpoint_id: str, *, now: datetime | None = None) -> None:
        """Enable an endpoint if the policy would allow public traffic to it; otherwise refuse."""
        endpoint = self._endpoints[endpoint_id]
        decision = decide(
            build_input(data_region=endpoint.cell, classification="public", endpoint=endpoint.as_input(), now=now)
        )
        if not decision.allow:
            raise EnablementRefused(endpoint_id, decision.reasons)
        self._enabled.add(endpoint_id)

    def disable(self, endpoint_id: str) -> None:
        self._enabled.discard(endpoint_id)

    def candidates(self, *, data_region: str, classification: str, now: datetime | None = None) -> list[Endpoint]:
        """Enabled endpoints the policy allows for this request, in registration order."""
        allowed: list[Endpoint] = []
        for endpoint_id, endpoint in self._endpoints.items():
            if endpoint_id not in self._enabled:
                continue
            policy_input = build_input(
                data_region=data_region, classification=classification, endpoint=endpoint.as_input(), now=now
            )
            if decide(policy_input).allow:
                allowed.append(endpoint)
        return allowed

    def snapshot(self) -> Mapping[str, bool]:
        """Endpoint id -> enabled, for status pages and tests."""
        return {eid: eid in self._enabled for eid in self._endpoints}
