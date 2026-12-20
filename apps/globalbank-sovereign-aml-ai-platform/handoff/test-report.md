# Test report (tester role, written from requirements and plan, not from the code)

| Suite | Result | Notes |
| :-- | :-- | :-- |
| `apps/.../tests/unit` | RAN: 89 passed, coverage 98.6% | developer-owned |
| `qe/itest/.../test_t03_routing_policy.py` | RAN: 70 tests passed (23 scenarios x Python, x OPA, x reason parity, plus `opa test`) | needs `OPA_BIN`/`opa` on PATH; **skips with a loud reason if missing, which is not a T-03 pass** |
| `qe/itest/.../test_iac_guardrails.py` | RAN: 13 passed | static text checks on Terraform |
| `opa test` | RAN: 14/14 | `--coverage --threshold 100` is set in CI, NOT RUN locally |

## T-03 scenario coverage
Same-cell allow in na/eu/apac; EU data to NA and APAC denied; NA to EU denied; APAC to NA denied; internal data stays in cell; public data may cross; unknown classification; PRC region and PRC endpoint; no attestation; retention not zero; training allowed; expired; expiry without timezone, basic format, date only; offset form allowed; `claude-fable-5-2`; empty input; missing `now`.

## Defects found by the tests
1. Rego reported `ATTESTATION_EXPIRED` in addition to `MALFORMED_INPUT` when `now` was missing, while Python reported only `MALFORMED_INPUT`. Both denied. Fixed in the Rego (`deny` now returns only `MALFORMED_INPUT` when malformed). Test not weakened.
2. A test of mine was too broad (matched the word "PRC" in a description string). Narrowed to configuration values; the mutation check shows the guardrail still bites.

## NOT tested
FR-SOV-03 failover behaviour under real fault injection (T-04, M1-06); any live endpoint; residency of logs/cache/embeddings (T-05, T-06); `terraform plan`; the image build.
