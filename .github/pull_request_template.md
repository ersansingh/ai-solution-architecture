## What and why

<!-- One or two sentences. Link the plan task(s): T-0xx. -->

Implements:

## How it was verified

- [ ] `./gradlew check` (or the affected projects) passes locally
- [ ] Tests added or updated for the change (unit; itest/e2e/nft where behaviour crosses a boundary)
- [ ] For deploy/ or .github/ changes: `helm template`, `terraform validate` and `check_devops.py` pass

## Risk

- [ ] No secrets, real customer documents or personal data in code, tests, fixtures or logs (SC-09, SC-10, SC-30)
- [ ] Config, prompt or finance-rule change has a second approver (SC-25)
- [ ] Promotion PRs only: the tag has passed the previous environment's post-deployment tests
