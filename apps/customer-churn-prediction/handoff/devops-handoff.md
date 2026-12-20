# DevOps Hand-off: customer-churn-prediction - slice M0

Plan: `../docs/engineering-implementation-plan.md` · Slice: M0 (T-007, T-008, T-009) · Author role: devops · Date: 2026-12-20
Status vocabulary: RAN · READ · NOT RUN

## 1. Gap analysis
| Need (plan section 12) | State after this slice |
| :-- | :-- |
| Hub/spoke VNet, subnets, private DNS | Built (network module), validated. Firewall, Bastion, NAT not built: gap D-3 for M3/M4 |
| Key Vault with CMK | Built; key is HSM-backed RSA (3072), auto-rotation policy |
| ADLS Gen2 bronze/silver/gold (+mlflow, feast containers) | Built; ZRS, CMK, private endpoints (blob, dfs) |
| Log Analytics | Built; ingestion/query not private yet: gap D-4 (needs Azure Monitor Private Link Scope) |
| Entra groups/roles, OIDC | Built (identity module): 4 groups, 4 app roles, plan and apply federated identities |
| State backend | `bootstrap/` built, not applied |
| AKS, ACR, Event Hubs, Databricks, Azure ML, Redis, Cosmos, APIM, Front Door, budgets | Not in M0 (T-032, T-045 and later) |
| Budgets and cost alerts (NFR-12, "M0" in plan section 13) | NOT built: gap D-5 |
| Guardrails at infra level | No role touches CRM/billing/campaigns; no GPU SKUs; no client secrets; tested in qe |

## 2. Files
`.github/workflows/churn-ci.yml` (PR gate; image job skips until `uv.lock` exists; it now exists, so the job will build), `.github/workflows/churn-terraform.yml` (fmt/validate/Trivy on PR; plan if variables exist; manual apply in environment `dev`), `deploy/customer-churn-prediction/terraform/**`, `deploy/customer-churn-prediction/README.md`.

## 3. Validation (what was actually run)
| Check | Result |
| :-- | :-- |
| `terraform fmt -recursive -check` | RAN: clean |
| `terraform init -backend=false` + `validate` in `envs/dev` and `bootstrap` (Terraform 1.9.8, azurerm 4.x, azuread 3.x) | RAN: Success |
| `terraform providers lock` for linux_amd64, windows_amd64, darwin_arm64 | RAN: lock files written |
| `terraform plan` | NOT RUN (no credentials, no subscription) |
| Checkov 3.x over the folder | RAN: 123 passed, 18 failed; triage below |
| Trivy config, tflint, actionlint | NOT RUN (not installed) |
| Workflows | READ only; YAML parses; never executed |
| `docker build` | NOT RUN (no Docker) |

Checkov findings after fixes (CKV IDs): accepted, not fixed here.
- CKV_AZURE_59, CKV2_AZURE_33, CKV2_AZURE_1 on the state account: deviation D-1 (no customer data; CI reachability).
- CKV_AZURE_33 (queue logging) and CKV2_AZURE_21 (blob read logging): need diagnostic settings to Log Analytics; deferred to T-045 with the rest of monitoring.
- CKV_AZURE_206 (use GRS): ZRS chosen per OD-13; cross-region copy belongs to the DR design (M5).
- CKV_AZURE_40 (key expiry date): a rotation policy with `expire_after` is set instead; a fixed `expiration_date` would break at that date.
- CKV_AZURE_249 (OIDC trust): the plan identity trusts the `pull_request` subject with Reader only. Fork PRs get no OIDC token. Apply is bound to the `dev` environment. Review before widening roles.
Fixed after the first run: key type to RSA-HSM, `local_user_enabled = false` on the lake.

## 4. Pipelines
`churn-ci` runs the same Gradle commands the developer and tester documented. Actions are pinned by SHA, copied from the reference mono-repo's workflows (their versions were not re-checked). Concurrency cancels superseded PR runs; all jobs have timeouts. `churn-ci-ok` is the single check to require in branch protection.

## 5. Release and rollback
Terraform changes: revert the commit and re-run plan/apply. There is no app deployment in M0. Model, KServe and ArgoCD flows start in M3 (ADR-7); rehearsal status: NOT REHEARSED.

## 6. What a human must do to go live (agent never does these)
1. Apply `bootstrap/` with approval (needs your egress IP in `allowed_ip_ranges`).
2. Create `dev.tfvars` from the example; first `envs/dev` apply from inside the VNet or with the bootstrap switch (then revert it).
3. Set repository variables named in `churn-terraform.yml`; create environment `dev` with a required reviewer; set `AZURE_CLIENT_ID_APPLY` there.
4. Make `churn-ci-ok` a required status check; note CODEOWNERS names only `@ersansingh`.
5. Decide OD-3 (residency) before any production personal data and OD-13 (zones) before the AKS work.

## 7. Cost
Dev foundation estimate not computed (no pricing tool run). Items that bill while idle: Key Vault Premium/HSM key, Log Analytics ingestion, private endpoints (5), storage. CI: one Linux job per PR, about 5-10 minutes.

## 8. Known limits of the delivered pipeline (from review)
- **H-1:** `plan` on a hosted runner cannot read the Key Vault key (private data plane) and will fail on refresh once the vault exists. Needs a self-hosted runner in the spoke VNet or a plan that skips the key.
- **H-2:** the apply identity has Contributor on the resource group only. It cannot create `azurerm_role_assignment` or Entra groups/applications (needs RBAC admin on the scope and Graph application permissions). `modules/identity` and the role assignments in `modules/data-lake` therefore have to be applied by a human until a constrained grant is agreed.
