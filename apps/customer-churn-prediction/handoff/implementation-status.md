# Implementation status: customer-churn-prediction - slice M0 (build tasks)
Plan: apps/customer-churn-prediction/docs/engineering-implementation-plan.md · Date: 2026-12-20 · Profile: mono-repo conventions (no engineering-profile.md; plan T-006 says create it from conventions, not done)

## Slice
Tasks: T-006, T-007, T-008, T-009 · Requirements: FR-SEC-02, NFR-07, NFR-08, FR-DATA-01 (storage) · Tests: TC-32, TC-39 · Components: app scaffold, Platform IaC (network, observability, key vault, data lake, identity), CI.
External dependencies / stubs:

| Item | Stub used | Replaced by |
| :-- | :-- | :-- |
| T-001 data access and sample extracts | none needed in M0 build | business/data, before M1 |
| T-002 data audit and quality score | none | data team (Gate 0 exit) |
| T-003 label/unit decision (OD-1) | none (no label code yet) | business + AI |
| T-004 offer economics, USD 600K cap (OD-5, OD-6) | plan defaults noted, not used by code | business |
| T-005 DPO decisions (OD-3, OD-9) | residency default Central India, prod data not allowed | DPO |
| T-010 decision log | none | business |
| Dockerfile entry point (version print) | `customer-churn-prediction --version` | T-035/T-036 |

## Phase status
| Phase | Status | Evidence (command -> result) | Hand-off file |
| :-- | :-- | :-- | :-- |
| developer | done | `./gradlew :apps:customer-churn-prediction:check` -> BUILD SUCCESSFUL; 36 passed, coverage 98.8% (Python 3.12.16) | developer-handoff.md |
| tester | done | `./gradlew :qe:itest:customer-churn-prediction:itest` -> 17 passed, 0 failed | test-report.md |
| devops | partial | `terraform validate` OK (envs/dev, bootstrap); checkov 123 passed / 18 failed (triaged); workflows READ only | devops-handoff.md |
| reviewer | done, not independent | see review-report.md | review-report.md |

## Deviations from the plan
| ID | Plan says | Built instead | Why | Approver needed |
| :-- | :-- | :-- | :-- | :-- |
| D-1 | Private endpoints only (TC-32) | Terraform state account is public-network, default-deny with IP allow-list, Entra-only | CI runners must reach state; no customer data in state | Platform lead / security |
| D-2 | Root workspace `apps/*` (mono-repo convention) | Explicit `apps/customer-churn-prediction` member | `uv lock` fails when a glob matches a folder without `pyproject.toml`; 18 apps are docs-only | Repo owner |
| D-3 | Package skeleton with all subpackages (plan section 9) | Only config, logging, guardrails | Empty packages are dead code; each milestone adds its own | none |
| D-4 | `terraform.yml` plan on PR, apply on approval | `churn-terraform.yml` with manual, environment-gated apply | Plan section 12 names `terraform.yml`; renamed to avoid clashing with future shared workflows | none |

## Open defects
| ID | Sev | Found by | Description | Owner | Status |
| :-- | :-- | :-- | :-- | :-- | :-- |
| DEF-1 | Medium | tester | Terraform state account lacked an explicit public-network setting (guardrail test failed) | devops | fixed, deviation D-1 recorded |
| DEF-2 | Medium | developer (uv) | Workspace glob broke `uv lock` | developer | fixed (D-2) |
| OPEN-1 | Low | devops | Checkov: 18 findings accepted or deferred (list in devops-handoff section 3) | devops | open |

## Assumptions made
| ID | Assumption | Source/default | Impact if wrong |
| :-- | :-- | :-- | :-- |
| AS-1 | Environments `local, dev, staging, prod` + DR | OD-10 default | Rename in config, Terraform and workflows |
| AS-2 | 3 availability zones (ZRS storage) | OD-13 default | Storage SKU and AKS zone settings change |
| AS-3 | Region Central India, parameterised | OD-3 default; plan section 1 | Variable change only; residency answer may force another region |
| AS-4 | GitHub repository name comes from `github.repository` / a variable, not hard-coded | repo name unknown | none |
| AS-5 | Key Vault CMK created with Terraform | plan section 12 | Needs network path or bootstrap switch (documented) |
