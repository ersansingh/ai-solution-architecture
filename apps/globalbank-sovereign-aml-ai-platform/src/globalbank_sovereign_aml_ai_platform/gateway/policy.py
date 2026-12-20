"""Region and zero-retention routing policy: may this request go to this model endpoint?

Implements: M1-05, FR-SOV-03, FR-SOV-04, BR-01, BR-02, NFR-05
The decision is a pure function of a JSON-shaped input, so the same input can be fed to the OPA bundle in
`policy/gateway/routing.rego` (ADR-7). The two must agree; `qe/itest/.../test_t03_opa_parity.py` checks it.

Shape of the input (all keys required except `endpoint.attestation`):

    {"request":  {"data_region": "eu", "classification": "customer_data"},
     "endpoint": {"cell": "eu", "model": "...", "attestation": {"zero_retention": true, "no_training": true,
                                                                  "expires": "2027-01-01T00:00:00Z"}},
     "now": "2026-12-20T09:00:00Z"}

Rules, fail-closed (anything not explicitly allowed is denied; a malformed input never raises, it is denied):
  * Cells are `na`, `eu`, `apac`. Anything else, including a PRC cell (Q-5), is refused.
  * Customer data, internal data and unknown classifications stay in the data's own cell. Only `public`
    (PII-free) requests may be served by another cell (GAP-01 resolution).
  * An endpoint needs a current attestation of zero retention and no training on prompts (FR-SOV-04).
  * Models on the forbidden list are refused whatever their attestation says: `claude-fable-5-2` needs 30-day
    retention (plan section 1).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

ALLOWED_CELLS = frozenset({"na", "eu", "apac"})
KNOWN_CLASSIFICATIONS = frozenset({"public", "internal", "customer_data"})
CROSS_CELL_CLASSIFICATIONS = frozenset({"public"})
FORBIDDEN_MODELS = frozenset({"claude-fable-5-2"})

# Reason codes. Keep in step with the `deny contains` rules in policy/gateway/routing.rego.
MALFORMED_INPUT = "MALFORMED_INPUT"
REGION_NOT_ALLOWED = "REGION_NOT_ALLOWED"
ENDPOINT_REGION_NOT_ALLOWED = "ENDPOINT_REGION_NOT_ALLOWED"
CLASSIFICATION_UNKNOWN = "CLASSIFICATION_UNKNOWN"
CROSS_REGION_NOT_ALLOWED = "CROSS_REGION_NOT_ALLOWED"
MODEL_FORBIDDEN = "MODEL_FORBIDDEN"
ATTESTATION_MISSING = "ATTESTATION_MISSING"
NO_ZERO_RETENTION = "NO_ZERO_RETENTION"
TRAINING_NOT_EXCLUDED = "TRAINING_NOT_EXCLUDED"
ATTESTATION_EXPIRED = "ATTESTATION_EXPIRED"


@dataclass(frozen=True)
class Decision:
    """Outcome of a policy check. `reasons` is empty exactly when `allow` is true."""

    allow: bool
    reasons: frozenset[str]


def _get(source: Any, *path: str) -> Any:
    """Return the value at `path`, or None when any step is missing or not a mapping."""
    for key in path:
        if not isinstance(source, Mapping) or key not in source:
            return None
        source = source[key]
    return source


# Strict RFC 3339, the only format OPA's time.parse_rfc3339_ns accepts. `datetime.fromisoformat` is more lenient
# (basic format, date only), and a lenient reading here would let Python allow what the OPA bundle denies.
_RFC3339 = re.compile(r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})")


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not _RFC3339.fullmatch(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else None


def _well_formed(policy_input: Mapping[str, Any]) -> bool:
    required = [("request", "data_region"), ("request", "classification"), ("endpoint", "cell"), ("endpoint", "model")]
    return (
        all(isinstance(_get(policy_input, *p), str) for p in required)
        and _parse_time(policy_input.get("now")) is not None
    )


def decide(policy_input: Mapping[str, Any]) -> Decision:
    """Evaluate the routing policy. Never raises; an unusable input is denied with `MALFORMED_INPUT`."""
    if not isinstance(policy_input, Mapping) or not _well_formed(policy_input):
        return Decision(allow=False, reasons=frozenset({MALFORMED_INPUT}))

    data_region = _get(policy_input, "request", "data_region")
    classification = _get(policy_input, "request", "classification")
    endpoint_cell = _get(policy_input, "endpoint", "cell")
    model = _get(policy_input, "endpoint", "model")
    now = _parse_time(policy_input["now"])
    deny: set[str] = set()

    if data_region not in ALLOWED_CELLS:
        deny.add(REGION_NOT_ALLOWED)
    if endpoint_cell not in ALLOWED_CELLS:
        deny.add(ENDPOINT_REGION_NOT_ALLOWED)
    if classification not in KNOWN_CLASSIFICATIONS:
        deny.add(CLASSIFICATION_UNKNOWN)
    if classification not in CROSS_CELL_CLASSIFICATIONS and endpoint_cell != data_region:
        deny.add(CROSS_REGION_NOT_ALLOWED)
    if model in FORBIDDEN_MODELS:
        deny.add(MODEL_FORBIDDEN)

    attestation = _get(policy_input, "endpoint", "attestation")
    if not isinstance(attestation, Mapping):
        deny.add(ATTESTATION_MISSING)
    else:
        if attestation.get("zero_retention") is not True:
            deny.add(NO_ZERO_RETENTION)
        if attestation.get("no_training") is not True:
            deny.add(TRAINING_NOT_EXCLUDED)
        expires = _parse_time(attestation.get("expires"))
        if expires is None or now is None or expires <= now:
            deny.add(ATTESTATION_EXPIRED)

    return Decision(allow=not deny, reasons=frozenset(deny))


def build_input(
    *, data_region: str, classification: str, endpoint: Mapping[str, Any], now: datetime | None = None
) -> dict[str, Any]:
    """Assemble the policy input from request facts and an endpoint description (see `EndpointRegistry`)."""
    moment = (now or datetime.now(UTC)).astimezone(UTC)
    return {
        "request": {"data_region": data_region, "classification": classification},
        "endpoint": dict(endpoint),
        "now": moment.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
