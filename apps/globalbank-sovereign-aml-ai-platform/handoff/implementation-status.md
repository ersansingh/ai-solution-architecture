# Implementation status: globalbank-sovereign-aml-ai-platform

Last updated 2026-12-20. Labels: **RAN** (executed here, result seen), **READ** (read, not executed), **ASSUMED**, **NOT RUN**.

## Slice built (user-selected: "M0 build + gateway policy slice only")

| Task | Status | Evidence |
| :-- | :-- | :-- |
| M0-07 App scaffold | Built. `./gradlew ... check` NOT RUN (no Java); equivalents RAN | `uv run ruff check`, `ruff format --check`, `mypy --strict`, `pytest` 89 passed, coverage 98.6% |
| M0-08 CI | Partly built: `aml-ci.yml` written. NOT RUN (never executed on a runner). Image signing and publish not done (OD-10) | READ only |
| M0-09 Terraform foundation, NA dev | Built. `terraform fmt -check` and `terraform validate` RAN (v1.17.3, AWS provider 6.75.0). `terraform plan` NOT RUN (no AWS credentials, no state bucket). No apply | `deploy/.../terraform/envs/na/dev` |
| M0-14 `plan_extract.py` regex gap (GAP-23) | Interim check only: `grep -o "FR-[A-Z]*-[0-9]*"`. The upstream issue is NOT raised (needs the skill maintainer, and `gh`/`bd` are not installed here) | |
| M1-05 gateway policy slice | Built: Rego + Python policy, endpoint registry. T-03: `opa test` 14/14 RAN, parity suite 83 passed RAN | `policy/gateway/`, `qe/itest/.../test_t03_routing_policy.py` |
| T-51 (static part) | 13 IaC guardrail tests RAN; mutation check RAN (public EKS endpoint makes the test fail). Trivy/checkov NOT RUN (tools missing) | `qe/itest/.../test_iac_guardrails.py` |

## NOT built (outside the chosen slice)
The rest of M1 (redaction, vault, OIDC, quotas, breakers, audit/WORM), M2 to M7, web UI, Helm/Argo, `aml-eval.yml`, `aml-promote.yml`, DR and other cells.

## External dependencies (not code, so not done): stubs
M0-01 to M0-06, M0-10 to M0-13: business, data, procurement, DPIA, threat model, financial re-run (M0-10 says to re-run the strategy model at 99.99% sizing). Model endpoint attestations (OD-6): **none exist**, so the endpoint registry is empty and every model call is refused until legal supplies them.

## ASSUMPTIONS (plan defaults accepted by the user)
1. Pilot cell NA: us-east-1, DR us-west-2 (OD-8 / ADR-10).
2. No model is approved yet (OD-6); `claude-fable-5-2` is forbidden outright.
3. Allowed AWS regions per C-1: us-east-1, us-west-2, ap-southeast-1.
4. Classification model is ASSUMED: `public`, `internal`, `customer_data`. Only `public` may cross cells (my reading of GAP-01). Needs compliance sign-off.
5. Attestation = zero retention + no training on prompts + expiry date. The exact legal wording and evidence format is NOT specified in the requirements.
6. Egress allow-list starts empty (fail closed).
7. Kubernetes 1.33, EKS private endpoint only. Reaching a private EKS API from CI needs a VPC runner (same limit as the churn app); decision for the platform lead.

## Environment limits on the authoring machine
Missing: Java (Gradle not run), docker, trivy, checkov, tflint, gh, bd. Terraform 1.17.3 and OPA 1.23.3 were downloaded (checksums verified) to `D:\tf-validate-scratch` because C: had under 100 MB free; they are not part of the repo.

## Deviations from the plan
- D-1: no `contracts/` OpenAPI yet (only `/health` exists; the gateway API is M1-05 proper).
- D-2: single `aws-cell` Terraform module instead of the plan's `modules/{aws-cell,azure-cell,global}` split; Azure/global are out of the slice.
- D-3: Rego and Python both implement the policy (ADR-7 says OPA is the decision point). The gateway service will call OPA; the Python module is a tested mirror used for registry checks and unit tests. T-03 parity keeps them honest.
