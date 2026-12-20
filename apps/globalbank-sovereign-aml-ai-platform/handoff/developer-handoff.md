# Developer hand-off

**Built:** scaffold, config, JSON logging, `/health`, routing policy (`gateway/policy.py`), endpoint registry (`gateway/endpoints.py`), Rego bundle, 89 unit tests.
**Checked (RAN):** ruff, ruff format, mypy strict (9 files), pytest 89 passed, coverage 98.6%, `opa check --strict`, `opa test` 14/14.
**Not checked:** Gradle wrapper (no Java).

## Design notes
- `decide()` never raises; malformed input is denied with only `MALFORMED_INPUT`. Rego matches that.
- Timestamps must be strict RFC 3339 in both implementations. Found by my own review: Python's lenient `fromisoformat` would have accepted `20270630T000000Z` that OPA rejects. Fixed and covered by parity tests.
- `EndpointRegistry.enable()` evaluates the policy for public traffic in the endpoint's own cell, so an unattested endpoint cannot be enabled. `candidates()` re-checks on every call, so an attestation that lapses stops serving.
- Logging drops keys such as `prompt`, `content`, `messages`, `iban`; `name` is a reserved LogRecord attribute that the standard library already rejects in `extra=`.

## Known gaps
- Registry is in memory; persistent registry, OIDC, quotas, request log are the rest of M1-05.
- The classification of a request (`public`/`internal`/`customer_data`) is an input; nothing yet derives it (redaction service, M1-03).
- `fastapi` TestClient prints a Starlette deprecation warning about `httpx`; harmless now, revisit when upgrading.
