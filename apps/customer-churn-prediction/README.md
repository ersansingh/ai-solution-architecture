# customer-churn-prediction

90-day churn scoring for the telecom base: nightly scores for every active customer, a real-time explained score
for the CRM, a daily ranked list for marketing, weekly retraining and monitoring.

- Requirements, algorithm, design, strategy and the build plan: [`docs/`](docs/) (start with
  [`docs/engineering-implementation-plan.md`](docs/engineering-implementation-plan.md)).
- Deployment assets: [`deploy/customer-churn-prediction/`](../../deploy/customer-churn-prediction/).
- Integration/guardrail suites: [`qe/itest/customer-churn-prediction/`](../../qe/itest/customer-churn-prediction/).
- Build status and hand-offs: [`handoff/`](handoff/).

## Status

Milestone **M0, tasks T-006 to T-009** only (scaffold, CI, Terraform foundation, identity). There is no model,
feature, serving or batch code yet; those start in M1. The package currently holds typed config, JSON logging
and the plan section 1 guardrails.

## Run it

Needs Java (Gradle wrapper) and `uv` on PATH; Python 3.12.

```bash
./gradlew :apps:customer-churn-prediction:check     # ruff, ruff format, mypy (strict), unit tests, coverage >= 80%
./gradlew uvLock                                    # after any dependency change; commit uv.lock
uv run --package customer-churn-prediction customer-churn-prediction --check-config
```

| Variable | Purpose | Default | Secret |
| :-- | :-- | :-- | :-: |
| `CHURN_ENVIRONMENT` | `local`, `dev`, `staging`, `prod` | `local` | no |
| `CHURN_LOG_LEVEL` | `DEBUG`..`ERROR` | `INFO` | no |
| `CHURN_REGION` | Azure region name | `centralindia` | no |

## Conventions

- Module docstrings end with `Implements: T-0xx, FR-...`; tests use `@pytest.mark.covers("TC-..")`.
- Logs are JSON on stdout and never carry personal data or feature values.
- Deviation ADR-8: the KServe serving containers use KServe's port and probe defaults instead of port 8000 + `/health`.
- `uv.lock` is not generated yet (the authoring machine had no `uv`); the Docker build needs it.
