# Project Instructions for AI Agents

This file provides instructions and context for AI coding agents working on this project.

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:1105d646 -->
## Beads Issue Tracker

This project uses **bd (beads)** for issue tracking. Run `bd prime` to see full workflow context and commands.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work
bd close <id>         # Complete work
```

### Rules

- Use `bd` for ALL task tracking — do NOT use TodoWrite, TaskCreate, or markdown TODO lists
- Run `bd prime` for detailed command reference and session close protocol
- Use `bd remember` for persistent knowledge — do NOT use MEMORY.md files

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/core-concepts/sync-concepts.md for details and anti-patterns.

## Agent Context Profiles

The managed Beads block is task-tracking guidance, not permission to override repository, user, or orchestrator instructions.

- **Conservative (default)**: Use `bd` for task tracking. Do not run git commits, git pushes, or Dolt remote sync unless explicitly asked. At handoff, report changed files, validation, and suggested next commands.
- **Minimal**: Keep tool instruction files as pointers to `bd prime`; use the same conservative git policy unless active instructions say otherwise.
- **Team-maintainer**: Only when the repository explicitly opts in, agents may close beads, run quality gates, commit, and push as part of session close. A current "do not commit" or "do not push" instruction still wins.

## Session Completion

This protocol applies when ending a Beads implementation workflow. It is subordinate to explicit user, repository, and orchestrator instructions.

1. **File issues for remaining work** - Create beads for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **Handle git/sync by active profile**:
   ```bash
   # Conservative/minimal/default: report status and proposed commands; wait for approval.
   git status

   # Team-maintainer opt-in only, unless current instructions forbid it:
   git pull --rebase
   git push
   git status
   ```
5. **Hand off** - Summarize changes, validation, issue status, and any blocked sync/commit/push step

**Critical rules:**
- Explicit user or orchestrator instructions override this Beads block.
- Do not commit or push without clear authority from the active profile or the current user request.
- If a required sync or push is blocked, stop and report the exact command and error.
<!-- END BEADS INTEGRATION -->

## Repository Overview

An enterprise AI solution-architecture framework organised as a **mono-repo** (layout modelled on `claude-code-training`). Each AI use case is one folder under `apps/`; it moves through algorithm selection -> system design -> business strategy -> engineering plan -> implementation, and every artifact for that use case lives in its own folder. The agent skills in `.agents/skills/` produce those artifacts.

**Current state:** 18 of the 19 apps are documentation only (`apps/<use-case>/docs/`). `customer-churn-prediction` has the M0 build slice (scaffold, config/logging/guardrails, Terraform foundation in `deploy/`, IaC guardrail tests in `qe/itest/`, workflows `churn-ci.yml` and `churn-terraform.yml`); its status and hand-offs are in `apps/customer-churn-prediction/handoff/`. Nothing is applied to any cloud account. The earlier churn implementation (Azure `src/`/`serving/` and `aws-sagemaker/`) was removed.

## Layout

```text
apps/<use-case>/                 one folder per use case (kebab-case)
  docs/
    <use-case>-requirements.md   requirements (PRD/SRS); every app has one
    algorithm-recommendation.md  stage 1  (ai-algorithm-model-selector)
    design/                      stage 2  system-design.md + architecture.drawio (ai-system-design-architect)
    business-strategy-roadmap/   stage 3  (ai-business-strategy-roadmap, ai-strategy-transformation-governance)
    engineering-implementation-plan.md   stage 4 (ai-engineering-implementation-planner)
  src/<use_case_package>/, tests/unit/, Dockerfile, build.gradle.kts, pyproject.toml   stage 5, when implemented
libs/common-<concern>/           shared Python libraries (package common_<concern>); empty today
qe/{itest,e2e,nft,ab-testing}/<use-case>/   test suites per use case; qe/waivers/<use-case>.yaml; empty today
deploy/<use-case>/               that app's deployment assets (Terraform, Helm/k8s, compose, state machines); README placeholders today
deploy/{terraform/modules,charts,argocd,local,<env>}/   shared cross-app delivery assets, added when a second app needs them
docs/training/, docs/requirement-samples/   course material and source PDFs (not per use case)
build-logic/, settings.gradle.kts, build.gradle.kts, gradlew   Gradle build
pyproject.toml, ruff.toml, mypy.ini, .python-version            uv workspace + shared Python tooling
.github/                         setup-toolchain action, CODEOWNERS, PR template, churn-ci and churn-terraform workflows
.agents/skills/                  agent skills (see below)
```

Which apps have which stages today: only `customer-churn-prediction` has stages 1-4. `invoice-po-reconciliation` and `ai-observability` have an engineering plan (the latter also has an implementation guide). The rest have requirements only. Check `ls apps/<use-case>/docs` rather than assuming.

## Build & Test

Gradle drives the build and uv resolves Python 3.12. You need Java (for the wrapper, which downloads Gradle) and `uv` on PATH (or `-Puv=<path>` / `UV` env var).

```bash
./gradlew projects     # discovered projects: every apps/*, libs/*, qe/*/* folder with a build.gradle.kts
./gradlew check        # ruff + ruff format check + mypy + unit tests (coverage >= 80%) for every project
./gradlew :apps:<use-case>:check     # one project
./gradlew uvLock       # re-resolve uv.lock after any dependency change; commit uv.lock
```

- Projects are auto-discovered; adding one never needs an edit to `settings.gradle.kts`.
- Convention plugins (`build-logic/src/main/kotlin/`): `monorepo.python-app` (apps: lint, typecheck, unitTest, dockerBuild with the repo root as context), `monorepo.python-lib` (libs), `monorepo.python-qe` (suites: `itest`, `e2eTest`, `nftTest`, `abTest`, not part of `check`).
- Root `pyproject.toml` is a virtual uv workspace (members: each implemented app listed by name, `libs/*`, `qe/*/*`; `uv lock` fails on an `apps/*` glob that matches docs-only folders, so add a line when an app gets a `pyproject.toml`) holding the dev dependency group and the shared pytest config (`--import-mode=importlib --strict-markers`, `covers`, `live`, `needs_task`, `docker` markers).
- `ruff.toml`: line length 120, rules `E,F,W,I,B,UP,S,N,SIM,RUF`. `mypy.ini`: strict for `src/`.
- Root `package.json` only wraps the Draw.io MCP server (`npm install`, `npm run mcp:drawio`); `npm test` is a placeholder.

### Adding an implementation to a use case

Follow the reference conventions (`claude-code-training/.claude/skills/ai-developer/references/monorepo-conventions.md`):

- `apps/<use-case>/pyproject.toml`: distribution name = folder name, package = snake_case of it, `requires-python = ">=3.12"`, hatchling, shared libs as `{ workspace = true }` sources.
- `apps/<use-case>/build.gradle.kts`: `plugins { id("monorepo.python-app") }`.
- Code under `src/<package>/`, unit tests under `tests/unit/`, Dockerfile in the app folder (built from the repo root).
- Deployment files go in `deploy/<use-case>/`, never in `apps/`. Dockerfiles stay with the code.
- Integration, e2e and non-functional tests go in `qe/<suite>/<use-case>/`, not in the app.
- Runtime contract: port 8000, `GET /health`, config from env vars only, JSON logs to stdout, non-root, image tagged with the git SHA.
- Traceability: module docstrings end with `Implements: T-012, FR-...`; tests use `@pytest.mark.covers("FR-...")`.

## Agent skills (`.agents/skills/`)

Written for Claude, Gemini CLI, Antigravity IDE and Cursor. They chain, and each writes into `apps/<use-case>/`:

- `ai-algorithm-model-selector` -> `docs/algorithm-recommendation.md`.
- `ai-data-strategy` -> `docs/data-strategy/` (data platform and lakehouse pattern, ingestion, medallion layers, table formats, feature store, vector/graph stores, data governance; knowledge from `docs/training/session6 - Data Strategy, Engineering & Governance/`).
- `ai-system-design-architect` -> `docs/design/` (10 enterprise views + multi-page `.drawio`).
- `ai-business-strategy-roadmap`, `ai-strategy-transformation-governance` -> `docs/business-strategy-roadmap/` (r-ROI/EMV financial model, TOM/ACMA/MRM).
- `ai-ml-observability-architect` -> observability designs (OTel, Prometheus, Grafana, remediation).
- `enterprise-multicloud-infra-architect` -> multi-cloud Infrastructure View, design document and 8-page `.drawio` (`scripts/infra_drawio.py`).
- `ai-engineering-implementation-planner` -> `docs/engineering-implementation-plan.md` from requirements + algorithm + design (`scripts/drawio_inventory.py` reads the `.drawio`).
- `ai-engineering-implementation` -> orchestrates four roles in strict order: `ai-implementation-developer` (API specs, code, unit tests) -> `ai-implementation-tester` (integration/E2E/AI-eval tests from requirements, never from code) -> `ai-implementation-devops` (CI/CD, IaC, runbooks; validates and plans only, never applies or deploys without approval) -> `ai-implementation-reviewer` (verdict only, never fixes). `scripts/plan_extract.py` turns the plan into work orders and checks requirement/test ID traceability.

Area ownership mirrors the reference mono-repo: developer writes `apps/` and `libs/`, tester writes `qe/`, devops writes `deploy/` and `.github/`. A role does not edit another role's area.

## MCP integration

Root `mcp.json` and `.claude/mcp.json` configure **drawio** (`@drawio/mcp`), **github**, **atlassian** and **google-search**. Secrets come only from `${env:VAR}` expansion; never hardcode tokens. The two files have drifted (google-search package and env vars); treat root `mcp.json` as current.

## Conventions & Patterns

- Match use cases by folder name under `apps/`; the same name is used in `deploy/<use-case>/` and `qe/<suite>/<use-case>/`.
- Diagrams are multi-page Draw.io XML (`mxGraphModel`), not images. Edit them via the drawio MCP server or the skills' scripts, not by blind XML edits.
- Requirements and design in `docs/` are the source of truth for an implementation. If code and design disagree, flag it instead of silently following either.
- The old `lab-ai-*` and `lab-engineering-implementation/` folders no longer exist; references to them in older docs are stale. Prefer the actual directory listing over `README.MD` when they disagree.
