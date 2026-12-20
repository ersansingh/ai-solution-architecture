# globalbank-sovereign-aml-ai-platform

GlobalBank sovereign multi-region AI platform: a region-pinned AI gateway, a compliance and wealth RAG assistant, and
AML investigation agents with a human in the loop. Source of truth: `docs/globalbank-sovereign-aml-ai-platform-requirements.md`,
`docs/engineering-implementation-plan.md` (v0.1), `docs/design/system-design.md`.

**Status: M0 build slice + gateway routing policy only.** Everything else in the plan (redaction, vault, RAG, agents,
UI) is not built. See `handoff/implementation-status.md` for exactly what exists, what ran, and what did not.

## What exists

| Path | What |
| :-- | :-- |
| `src/globalbank_sovereign_aml_ai_platform/common/` | env config (`AML_*`), JSON logging that drops PII-bearing keys |
| `src/.../app.py`, `__main__.py` | `GET /health` on port 8000; `--version`, `--check-config`, `--serve` |
| `src/.../gateway/policy.py` | region and zero-retention routing policy (fail-closed), FR-SOV-03/04, BR-01 |
| `src/.../gateway/endpoints.py` | endpoint registry: registered disabled, enabled only with a current attestation |
| `policy/gateway/` | OPA/Rego mirror of `policy.py` plus `opa test` cases (ADR-7) |
| `tests/unit/` | unit tests (coverage gate 80%) |
| `Dockerfile` | single image for all services (ADR-1); not built on the authoring machine |
| `../../qe/itest/globalbank-sovereign-aml-ai-platform/` | T-03 OPA/Python parity, T-51 IaC guardrails |
| `../../deploy/globalbank-sovereign-aml-ai-platform/terraform/` | NA pilot cell, dev: VPC, endpoints, KMS, egress firewall, EKS skeleton |
| `../../.github/workflows/aml-ci.yml`, `aml-terraform.yml` | PR gates; no apply anywhere |

## Run the checks

```bash
./gradlew :apps:globalbank-sovereign-aml-ai-platform:check :qe:itest:globalbank-sovereign-aml-ai-platform:check
OPA_BIN=$(which opa) ./gradlew :qe:itest:globalbank-sovereign-aml-ai-platform:itest   # T-03 parity needs the opa binary
opa test apps/globalbank-sovereign-aml-ai-platform/policy
terraform -chdir=deploy/globalbank-sovereign-aml-ai-platform/terraform/envs/na/dev init -backend=false && terraform -chdir=... validate
```

Without Java, use the underlying tools directly (as done during authoring): `uv run ruff check`, `uv run mypy --config-file mypy.ini`,
`uv run pytest tests/unit --cov=globalbank_sovereign_aml_ai_platform`.

## Configuration (environment only)

| Variable | Values | Default |
| :-- | :-- | :-- |
| `AML_ENVIRONMENT` | local, dev, staging, prod | local |
| `AML_CELL` | na, eu, apac (never PRC) | na |
| `AML_SERVICE` | gateway | gateway |
| `AML_LOG_LEVEL` | DEBUG, INFO, WARNING, ERROR | INFO |

Secrets are never read from the environment in this slice; there are none.
