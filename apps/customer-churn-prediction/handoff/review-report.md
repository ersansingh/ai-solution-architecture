# Review Report: customer-churn-prediction - slice M0

Plan: `../docs/engineering-implementation-plan.md` · Slice: M0 (T-006..T-009) · Reviewer: same agent as the developer, tester and devops phases · Date: 2026-12-20

**Independence caveat:** the skill asks for a fresh agent with no memory of writing the code. No sub-agent was started, so this review was done by the author. Treat it as a self-review; a human or a fresh agent should repeat it before merge.

## Verdict: APPROVE WITH CONDITIONS
The slice does what M0's build tasks ask and its checks pass. It is not deployable end to end yet because of H-1 and H-2, and nothing has run in a cloud account or in GitHub Actions.

## Guardrails (checked first)
| Guardrail (plan section 1) | Enforced | Tested |
| :-- | :-- | :-- |
| No retention-offer execution / no write to CRM, billing | no such identity or role exists; deny-list in code | TC-39 IaC + unit: PASS |
| No transcript features | `assert_no_transcript_features` exists; nothing calls it yet (Feast arrives in T-018) | unit PASS; registry check NOT YET |
| Single country | region is a variable; no multi-country code | not tested (no data code) |
| No direct mobile API | nothing exposes one | not tested |
| No GPUs | no GPU SKUs in Terraform | PASS |

## Findings
| ID | Sev | Finding | Owner | Status |
| :-- | :-- | :-- | :-- | :-- |
| H-1 | High | Hosted-runner `plan`/`apply` cannot reach the private Key Vault data plane | devops | open, documented in workflow header and devops hand-off |
| H-2 | High | Apply identity cannot create role assignments or Entra objects; `modules/identity` cannot be applied by CI | devops | open, needs decision on a constrained RBAC-admin grant |
| M-1 | Medium | State account is public-network (deviation D-1); IP allow-list must include CI runner egress, which for hosted runners is a wide, changing range | devops / security | open: use a self-hosted runner or a private state account |
| M-2 | Medium | The IaC tests parse text with regex; a rename of an attribute can pass silently | tester | open; run Checkov/Trivy in CI as the second line |
| M-3 | Medium | `terraform.yml`-style plan job uses `vars.*` values the repo does not have yet; the job is skipped, so no check proves the plan path | devops | open |
| L-1 | Low | Action SHAs copied from another repo, not re-verified | devops | open |
| L-2 | Low | `engineering-profile.md` (plan T-006) not written | developer | open |
| L-3 | Low | CODEOWNERS lists one owner for everything | repo owner | open |

## Checked and fine
- Secrets: none in code, workflows, tfvars example or tests (guid scan test).
- Config has no secret defaults; logs drop personal keys.
- `terraform validate` passes for both roots; formatting clean; lock files cover three platforms.
- Gradle `check` and `itest` pass on Python 3.12.

## Not verified
Real Azure behaviour (plan/apply), Entra and OIDC, the two workflows, the Docker image, Trivy and tflint results, cost.
