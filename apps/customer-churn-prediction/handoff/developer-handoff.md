# Developer Hand-off: customer-churn-prediction - slice M0 (T-006)

Plan: `../docs/engineering-implementation-plan.md` · Slice: M0, T-006 · Author role: developer · Date: 2026-12-20
Status vocabulary: **RAN** · **READ** · **ASSUMED**

## 1. What was built
| Component | Path | Requirement / task | Contract | Status |
| :-- | :-- | :-- | :-- | :-: |
| Package + metadata | `pyproject.toml`, `src/customer_churn_prediction/__init__.py` | T-006, ADR-1 | none | RAN |
| Typed env config | `src/customer_churn_prediction/config.py` | T-006, OD-10 | env vars below | RAN |
| JSON logging with redaction | `src/customer_churn_prediction/logging_setup.py` | T-006, NFR-08, FR-SEC-02 | one JSON object per line | RAN |
| Guardrails (transcript features, forbidden permissions) | `src/customer_churn_prediction/guardrails.py` | TC-39, plan section 1 | `FORBIDDEN_PERMISSIONS`, `assert_*` | RAN |
| CLI placeholder | `src/customer_churn_prediction/__main__.py` | T-006 | `--version`, `--check-config` | RAN |
| Gradle project, Dockerfile, README | `build.gradle.kts`, `Dockerfile`, `README.md` | T-006 | monorepo.python-app | Gradle RAN; Dockerfile READ |

## 2. Contracts
None in this slice. The scoring API OpenAPI (T-034) and the data contracts (T-013) belong to M1/M3 and are blocked on OD-11.

## 3. Stubbed or not built
| Item | Why | Stub | Replaced by |
| :-- | :-- | :-- | :-: |
| Subpackages `features/ labels/ training/ serving/ ...` | No M0 task needs them | not created | M1-M3 |
| Dockerfile entry point | No server yet | prints version | T-035/T-036 |
| `engineering-profile.md` | plan T-006 mentions it | not written; README holds the conventions | follow-up |
| Image build | no Docker on this machine | not run | CI |

## 4. How to run
| Purpose | Command | Result |
| :-- | :-- | :-- |
| Lock | `uv lock` (uv 0.14.0) | RAN: resolved 26 packages; `uv.lock` created at the repo root |
| Everything | `./gradlew uvSync :apps:customer-churn-prediction:check` | RAN: BUILD SUCCESSFUL (ruff, format, mypy strict, tests) |
| Unit tests | included above | RAN: 36 passed, coverage 98.8% (gate 80%), Python 3.12.16 |
| Also on Python 3.14 | `pytest` in a scratch venv | RAN: 36 passed |
| Docker build | `./gradlew :apps:customer-churn-prediction:dockerBuild` | NOT RUN (no Docker) |

## 5. Configuration
| Variable | Purpose | Default | Secret |
| :-- | :-- | :-- | :-: |
| `CHURN_ENVIRONMENT` | local/dev/staging/prod | local | no |
| `CHURN_LOG_LEVEL` | log level | INFO | no |
| `CHURN_REGION` | Azure region | centralindia | no |

## 7. Guardrails and where they are enforced
| Guardrail | Enforcement | Unit test |
| :-- | :-- | :-- |
| No transcript features | `guardrails.assert_no_transcript_features` (Feast registry must call it, T-018) | `test_transcript_feature_is_rejected` |
| No write to CRM, billing, campaigns | `guardrails.FORBIDDEN_PERMISSIONS`, `assert_permissions_allowed`; IaC tests in qe | `test_forbidden_permission_is_rejected` |
| No personal data in logs | `logging_setup.FORBIDDEN_KEYS` | `test_personal_and_secret_keys_are_dropped` |

Not enforced yet (no code exists): single country, no direct mobile API, no GPUs in AKS/AML (GPU SKUs are tested in IaC).

## 8. Edge cases
Handled: blank, mixed-case and unknown env values; non-alphanumeric region; exception text in logs.
Not handled: transcript marker matching is by name substring, so a benign name containing "speech" is rejected (fail closed).

## 9. Deviations
D-2 (explicit workspace member) and D-3 (no empty subpackages); see `implementation-status.md`.
Other repo-level fact found: the pre-existing root `pyproject.toml` glob `apps/*` made `uv lock` fail for the whole repo.
