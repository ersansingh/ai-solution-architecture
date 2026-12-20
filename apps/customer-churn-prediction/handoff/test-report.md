# Test Report: customer-churn-prediction - slice M0

Plan: `../docs/engineering-implementation-plan.md` · Slice: M0 (T-006..T-009) · Author role: tester · Date: 2026-12-20
Status vocabulary: RAN · READ · ASSUMED

Expectations were taken from plan sections 1, 11, 12, 13 and requirement NFR-07, not from the Terraform modules' wording.

## Results by plan test ID (only IDs relevant to M0)
| Test ID | Level | File | Result | Evidence |
| :-- | :-- | :-- | :-- | :-- |
| TC-32 (TLS 1.2, private endpoints, CMK) | Security (policy over IaC) | `qe/itest/customer-churn-prediction/tests/test_iac_guardrails.py` | PASS (static part) | 17 passed. Checkov and staging enforcement are NOT done (see below) |
| TC-39 (no write permissions, no GPU, no secrets) | Guardrail | same file + `apps/.../tests/unit/test_guardrails.py` | PASS (IaC + code part) | Feast-registry part blocked until T-018 |
| TC-01..TC-31, TC-33..TC-38, TC-40, TC-41 | various | none | NOT WRITTEN | Belong to M1-M6 |

Command: `./gradlew :qe:itest:customer-churn-prediction:itest` -> RAN, 17 passed, 0 failed (also `...:check`: ruff + mypy clean).
Unit level (developer-owned): 36 passed, 98.8% coverage, RAN.

## Defects
| ID | Sev | Broken guardrail | Repro | Expected vs actual | Suspected component |
| :-- | :-- | :-- | :-- | :-- | :-- |
| DEF-1 | Medium | TC-32 no public network on data services | `pytest ...::test_data_services_have_no_public_network_by_default[azurerm_storage_account]` | state account sets no `public_network_access_enabled` (Azure default is public) | `terraform/bootstrap/main.tf` |

DEF-1 round 1: devops set public access explicitly with default-deny IP rules and recorded deviation D-1. The tester kept
the rule for `modules/` and `envs/` and added a separate test for the state account (`test_state_account_is_entra_only_default_deny_tls12`).
This narrows the test scope for `bootstrap/` on the grounds that Terraform state holds no customer data; the approver
listed in D-1 should confirm that reasoning. No assertion was loosened for the data lake or Key Vault.

## Coverage honesty
- The tests parse HCL text with regular expressions. They do not evaluate Terraform, so they cannot see computed values or module wiring errors. `terraform validate` covers syntax and schema, nothing about real Azure behaviour.
- No test exercised an actual Azure deployment, an Entra tenant, GitHub OIDC, or the workflows.
- TC-32 "zero high findings" needs Checkov or Trivy config in CI; Checkov was run once by hand (see devops hand-off), Trivy was not run.
- Flaky tests: none seen (3 runs).

## Re-run
`./gradlew :apps:customer-churn-prediction:check :qe:itest:customer-churn-prediction:check :qe:itest:customer-churn-prediction:itest`
