# ID trace: slice M0 (hand-built)

`plan_extract.py trace` was run but its output was discarded: it reads plan task IDs (T-nnn) as test IDs, counts the plan and hand-offs as evidence, and does not search `qe/` or `deploy/`. This table is from `grep -rn 'Implements:'`.

| File | Implements line |
| :-- | :-- |
| apps/customer-churn-prediction/src/customer_churn_prediction/config.py | Implements: T-006, OD-10, OD-13 |
| apps/customer-churn-prediction/src/customer_churn_prediction/guardrails.py | Implements: T-006, TC-39 |
| apps/customer-churn-prediction/src/customer_churn_prediction/logging_setup.py | Implements: T-006, NFR-08, FR-SEC-02 |
| apps/customer-churn-prediction/src/customer_churn_prediction/__init__.py | Implements: T-006 |
| apps/customer-churn-prediction/src/customer_churn_prediction/__main__.py | Implements: T-006 |
| apps/customer-churn-prediction/tests/unit/test_config.py | """Unit tests for config loading. Implements: T-006, OD-10.""" |
| apps/customer-churn-prediction/tests/unit/test_guardrails.py | """Unit tests for the plan section 1 guardrails. Implements: T-006, TC-39.""" |
| apps/customer-churn-prediction/tests/unit/test_logging_setup.py | """Unit tests for JSON logging and redaction. Implements: T-006, NFR-08.""" |
| apps/customer-churn-prediction/tests/unit/test_main.py | """Unit tests for the CLI entry point. Implements: T-006.""" |
| qe/itest/customer-churn-prediction/tests/test_iac_guardrails.py | Implements: T-008, T-009, TC-32, TC-39 |
| deploy/customer-churn-prediction/terraform/bootstrap/main.tf | # Implements: T-008 (state backend). Applied ONCE by a human with approval, from a work |
| deploy/customer-churn-prediction/terraform/envs/dev/main.tf | # Implements: T-008, T-009. Dev foundation: network, logging, Key Vault + CMK, ADLS Gen2 |
| deploy/customer-churn-prediction/terraform/envs/dev/providers.tf | # Implements: T-008, T-009. Backend values are passed at init time (see README); no |
| deploy/customer-churn-prediction/terraform/modules/data-lake/main.tf | # Implements: T-008, FR-DATA-01, NFR-07, NFR-08 (design p4 medallion). ADLS Gen |
| deploy/customer-churn-prediction/terraform/modules/identity/main.tf | # Implements: T-009, FR-SEC-02, ADR-7 (CI holds no cluster credentials), plan se |
| deploy/customer-churn-prediction/terraform/modules/key-vault/main.tf | # Implements: T-008, NFR-07 (CMK, private endpoint only), TC-32. Key Vault (pre |
| deploy/customer-churn-prediction/terraform/modules/network/main.tf | # Implements: T-008, NFR-07 (design pages p2, p3). Hub and spoke VNets, peering,  |
| deploy/customer-churn-prediction/terraform/modules/observability/main.tf | # Implements: T-008, NFR-08 (audit retention), NFR-11 (design p8). Log Anal |
| .github/workflows/churn-ci.yml | # Implements: T-007, TC-32, TC-39 |
| .github/workflows/churn-terraform.yml | # Implements: T-008, T-009, TC-32, ADR-7 |

Tasks in slice with no `Implements:` marker: none. Tests with `covers`: TC-32 (7) and TC-39 (4) in `qe/itest`, TC-39 (4) in the unit tests.
