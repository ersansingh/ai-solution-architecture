# Work orders: customer-churn-prediction - slice M0 build tasks

Plan: `../docs/engineering-implementation-plan.md` · Author: engineering lead · Date: 2026-12-20
`plan_extract.py workorders` found 0 task rows because the plan uses `T-0nn` IDs, not `M0-nn`; this file was written
by reading plan section 10 (M0). Its other counts (12 requirements, 72 tests, 10 ADRs, 14 ODs, 22 components,
8 interfaces) were not checked against the plan; the "72 tests" is probably a table-row over-count (the plan has TC-01..TC-41).

| Task | Role | In this slice? | Work |
| :-- | :-- | :-: | :-- |
| T-006 | developer | yes | App scaffold: `pyproject.toml`, `build.gradle.kts`, package, README, uv lock |
| T-007 | devops | yes | CI workflow: lint, types, unit, guardrail tests, image build, Trivy |
| T-008 | devops | yes | Terraform foundation: state backend, dev network, Key Vault, ADLS, Log Analytics |
| T-009 | devops | yes | Entra groups/roles and GitHub OIDC |
| T-001..T-005, T-010 | business / data | no | External dependencies (see ledger) |
| tester | tester | yes | IaC guardrail tests for TC-32 and TC-39 (the only M0-relevant test IDs) |
