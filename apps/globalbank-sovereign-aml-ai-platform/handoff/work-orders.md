# Work orders from `apps\globalbank-sovereign-aml-ai-platform\docs\engineering-implementation-plan.md`

Tasks: 84 · Requirements: 23 · Tests: 52 · ADRs: 10 · Open decisions: 15 · Components: 25 · Interfaces: 17

## developer (25 tasks)

| Task | Milestone | Task text | Owner (as written) | Depends | Ref | Done when |
| :-: | :-: | :--- | :-: | :-: | :-: | :--- |
| M0-07 | M0 | App scaffold: `pyproject.toml`, `build.gradle.kts`, package tree, `/health`, workspace member, uv lock, engineering profile | developer | none | ADR-1 | `./gradlew :apps:globalbank-sovereign-aml-ai-platform:check` passes |
| M1-03 | M1 | Redaction service with regional detectors and validators | developer | M0-04 | FR-SOV-01, BR-02 | T-01 recall ≥ DPO threshold per entity type (TBD DPO) |
| M1-04 | M1 | Token vault service and re-identification API | developer | M1-03 | FR-SOV-02 | T-02 passes |
| M1-05 | M1 | Gateway core: OIDC, quotas, OPA region policy, endpoint registry with attestation, request log | developer | M0-08, M0-03 | FR-GW-03, FR-GW-04, FR-SOV-03, FR-SOV-04 | T-03, T-20, T-21 pass |
| M1-07 | M1 | Guardrails: injection classifier, output content-safety and PII-leak scan | developer + AI | M1-05 | FR-GW-05 | T-22 baseline recorded |
| M2-01 | M2 | Policy ingestion: SharePoint connector, parse, chunk, tag, redact, embed, index, supersede | data + developer | M1-03 | FR-ING-01, FR-ING-02, FR-ING-04 | T-08, T-09 pass |
| M2-02 | M2 | `Retriever` interface + OpenSearch adapter, RLS in query, RRF, reranker deadline | developer | M2-01 | FR-RAG-01, FR-RAG-02, ADR-4 | T-11 passes; retrieval recall baseline logged |
| M2-03 | M2 | RAG service: streaming SSE, citations, abstention, jurisdiction notice, suitability refusal | developer + AI | M2-02 | FR-RAG-03-FR-RAG-07 | T-12, T-13, T-14 pass |
| M2-05 | M2 | Entitlement-scoped semantic cache | developer | M1-05 | FR-GW-06 | T-16 passes |
| M2-06 | M2 | Assistant UI (streaming, citations, AI label, accessibility basics) | developer | OD-14 | FR-RAG-03, NFR-12 | Usable in staging; axe scan clean |
| M3-02 | M3 | Azure AI Search adapter + retrieval conformance suite on both engines | developer | M2-02 | ADR-4, AD-05 | Same suite passes on both |
| M3-05 | M3 | Supervisor graph with budgets and hand-over | developer | M1-05 | FR-AGT-01, FR-AGT-11 | T-24 passes |
| M3-07 | M3 | Alert intake and case assembly with read-only connectors | developer + data | M0-04 | FR-AGT-03, INT-01-INT-05 | T-26 passes on synthetic + masked data |
| M3-08 | M3 | SWIFT MT/MX parser with quarantine | developer | M0-04 | FR-ING-03 | T-07 passes |
| M3-09 | M3 | Case store schema, Case API, Workbench skeleton with trace view | developer | M3-05 | FR-AGT-10, NFR-13 | Case visible ≤ 2 clicks from alert |
| M3-11 | M3 | INT-04 and INT-06 interface agreements | business + developer | OD-15 | GAP-11 | Signed contracts |
| M4-01 | M4 | Sanctions agent with INT-04 integration and baseline disposition | developer | M3-06, M3-11 | FR-AGT-04 | T-27 passes |
| M4-03 | M4 | Tracing agent: graph, typology rules, cited LLM summary | developer + AI | M3-07 | FR-AGT-06, FR-AGT-07 | T-29, T-30 pass |
| M4-04 | M4 | SAR pipeline: claim ledger, section drafting, verifier, unsupported removal, entity match, template-slot fallback | developer + AI | OD-7 | FR-AGT-08, FR-AGT-09, NFR-02 | T-31 baseline; T-32 0 escapes; T-33 < 30 s p95 |
| M4-06 | M4 | HITL: disposition queue, Officer Console, four-eyes, diff + rationale, AI label, export gate | developer | M3-09, M3-11 | FR-HITL-01-FR-HITL-05, BR-03 | T-35 passes |
| M4-09 | M4 | Auditor export package | developer | M1-08 | FR-AUD-03 | T-37 passes |
| M5-06 | M5 | EU AI Act technical documentation generator v1 | developer + AI | M4-07 | FR-GOV-04, NFR-08 | T-41 passes |
| M6-01 | M6 | Cascade router, prompt caching, cost dashboards | developer | M2-05 | FR-GW-07, NFR-10 | T-17, T-18 pass |
| M6-02 | M6 | Budget guard | developer | OD-3 | FR-GW-08, BR-07 | T-19 passes |
| M6-06 | M6 | AML agents in remaining regions with regional SAR templates and gold sets | developer + business | OD-7 | FR-AGT-08 | T-31, T-32 pass per regulator |

## tester (10 tasks)

| Task | Milestone | Task text | Owner (as written) | Depends | Ref | Done when |
| :-: | :-: | :--- | :-: | :-: | :-: | :--- |
| M0-14 | M0 | Raise `plan_extract.py` regex fix with the skill maintainer | tester | none | GAP-23 | Issue raised; interim grep check documented |
| M1-12 | M1 | Integration rig + synthetic data generators (SWIFT, KYC, alerts) | tester | M0-07 | ADR-6 | itest suite runs nightly against testcontainers |
| M2-08 | M2 | Residency red-team round 1 (logs, cache, embeddings, backups, telemetry) | tester | M1-09 | NFR-05, G-2 | T-05: 0 transfers |
| M2-09 | M2 | Load test in the pilot region at its share of 500 RPS | tester | M2-03 | NFR-01, NFR-03 | T-15: TTFT p95 < 1.2 s |
| M3-10 | M3 | Walking skeleton e2e: alert → case → stub agents → trace → review UI → WORM | tester | M3-09 | FR-AGT-10, FR-AUD-01 | T-34 smoke passes in staging |
| M4-10 | M4 | Injection red-team on case documents and SWIFT free text; full evaluation-suite run | tester | M4-04 | FR-GW-05, FR-GOV-03, R-6 | T-22 and T-40 pass |
| M5-01 | M5 | Shadow run beside the manual process (agents do not show output to analysts) | tester + business | M4 | G-1, ADR-9 | T-49 shadow report: agreement, unsafe outcomes |
| M6-05 | M6 | Load and fault injection in all regions at 500 RPS | tester | M6-01 | NFR-01, NFR-03 | T-15 < 1.0 s p95; T-04 per region |
| M6-07 | M6 | Residency red-team round 2 (all regions) + external penetration test | tester | M6-04 | NFR-05 | T-05: 0 transfers |
| M6-09 | M6 | Accessibility audit | tester | M2-06 | NFR-12 | T-46: WCAG 2.1 AA |

## devops (22 tasks)

| Task | Milestone | Task text | Owner (as written) | Depends | Ref | Done when |
| :-: | :-: | :--- | :-: | :-: | :-: | :--- |
| M0-08 | M0 | CI: lint, type, unit, `opa test`, image build, SBOM, signing, Trivy/IaC scans | devops | M0-07 | FR-GOV-02, p5 | Required checks block a failing PR |
| M0-09 | M0 | Terraform foundation, pilot region dev: state backend, VPC, subnets, endpoints, KMS, EKS skeleton, firewall | devops | OD-8 | p3, NFR-07 | `terraform plan` clean; policy checks (T-51) pass; no apply without approval |
| M0-10 | M0 | Platform bill of materials; financial model re-run with 99.99% sizing | devops + business | M0-09 | GAP-25, NFR-10 | Updated `financial-model-output.md` from the strategy skill |
| M0-12 | M0 | Threat model and DPIA for all data flows (pages 9, 7) | devops + business | none | NFR-05, NFR-08 | DPIA approved by DPOs; threat model reviewed by CISO |
| M1-06 | M1 | Circuit breakers and failover chain incl. vLLM SLM endpoint | developer + devops | M1-05 | FR-GW-02, BR-01 | T-04 passes with fault injection |
| M1-08 | M1 | Audit logger and WORM store (Object Lock compliance) | developer + devops | M0-09 | FR-AUD-01, FR-AUD-02, NFR-09 | T-36 passes |
| M1-09 | M1 | Egress proxy, firewall allow-lists, synthetic PII canary to SOC | devops | M0-09 | FR-SOV-05, NFR-05 | T-06 alert < 5 min |
| M1-10 | M1 | Observability baseline: OTel, Mimir, Loki, Tempo, Grafana, Langfuse in-region | devops | M0-09 | NFR-14 | Traces from gateway visible; no PII in telemetry check |
| M1-11 | M1 | IaC policy tests (region allow-list, no public data endpoints, Object Lock, CMK) | devops | M0-09 | NFR-05, NFR-07 | T-51 in CI |
| M3-01 | M3 | Terraform for EU (Azure) and APAC cells; staging and prod | devops | M0-09, M0-13 | p2, p3, C-1 | Plans clean; applied with approval; T-51 passes |
| M3-04 | M3 | RAG rollout per region behind flags; home-region routing | devops + developer | M3-01 | FR-GW-01, ADR-9 | T-23 passes; flags in `assist` per region |
| M3-06 | M3 | Tool registry and read-only credentials (DB grants, IAM) | developer + devops | M3-05 | FR-AGT-02, BR-04 | T-25 passes |
| M4-07 | M4 | AI asset inventory and release gate in CI (evaluation + signed MRM approval) | devops + developer | M1-01 | FR-GOV-01, FR-GOV-02, BR-06 | T-38, T-39 pass |
| M4-08 | M4 | Kill switch per asset across regions | developer + devops | M4-07 | FR-GOV-06, ADR-9 | T-43 < 15 min (target ≤ 1 min) |
| M5-03 | M5 | Drift and quality monitors live | AI + devops | M1-10 | FR-GOV-05, R-7 | T-42 passes |
| M6-03 | M6 | SLM-only mode per region | AI + devops | M2-10 | NFR-15 | T-50 passes for defined core workloads |
| M6-04 | M6 | DR: warm standby NA (us-west-2), EU (North Europe), APAC per OD-2; restore tests | devops | OD-1, OD-2, OD-12 | NFR-04, AD-10 | T-44 meets RPO/RTO per region |
| M6-08 | M6 | Runbooks, on-call, SLO burn-rate alerts | devops | M1-10 | NFR-14 | T-48 passes; runbooks reviewed |
| M6-10 | M6 | Encryption and mTLS verification | devops | M3-01 | NFR-07 | T-45 passes |
| M7-01 | M7 | Region-by-region go-live: flags `assist`, canary by user cohort | devops | M6 | ADR-9 | Each region live; owners approve |
| M7-02 | M7 | Rollback rehearsal per region | devops + tester | M7-01 | FR-GOV-06 | Rehearsal record |
| M7-06 | M7 | Hand-over to the 14-FTE run team | devops | M6-08 | OTH-01 | Run team on call; runbooks accepted |

## data/ai (19 tasks)

| Task | Milestone | Task text | Owner (as written) | Depends | Ref | Done when |
| :-: | :-: | :--- | :-: | :-: | :-: | :--- |
| M0-02 | M0 | Time-and-motion baseline (≥ 60 cases per region) and volume/headcount reconciliation | business + data | none | G-1, OD-5, GAP-05 | Median and distribution of case time; reconciled volume; Gate 0 kill check computed |
| M0-04 | M0 | Read-only access and masked 3-month samples from INT-01, 02, 03, 05, 07 in the pilot region | data | M0-01 | FR-ING-01, ADR-6 | Grants signed; samples profiled (volume, completeness, formats) |
| M0-05 | M0 | Sanctions disposition label inspection | data + AI | M0-04 | FR-AGT-05, OD-10, GAP-13 | Report: volume per region, label quality, legal basis for in-region training |
| M0-06 | M0 | RAG gold set plan and first 200 questions for the pilot jurisdiction | business + AI | OD-11 | G-6, FR-GOV-03 | Questions with expected passages, owners named |
| M0-11 | M0 | MRM validation plan and evaluation categories agreed | business + AI | none | FR-GOV-02, FR-GOV-03 | Signed validation plan |
| M0-13 | M0 | Diagram fix-up: visual check, re-route, confirm Azure icons, EU detail page | AI (architect) | none | GAP-20, GAP-21 | Pages reviewed in draw.io; inventory re-run clean |
| M1-01 | M1 | Evaluation harness (RAGAS, promptfoo-class suites, MLflow logging, in-region runner) | AI | M0-07 | FR-GOV-03, ADR-5 | Harness runs a sample suite in CI and logs results |
| M1-02 | M1 | Pilot jurisdiction RAG gold set v1 frozen with held-out split | business + AI | M0-06 | G-6 | Frozen, hashed manifest; MRM reviewed |
| M1-13 | M1 | Sanctions feature list and fairness approach approved | business + AI | M0-05 | OD-10, GAP-15 | Signed feature list |
| M2-04 | M2 | Verifier selection (Haiku vs NLI) by accuracy and latency | AI | M1-01 | GAP-17 | Decision record with scores |
| M2-07 | M2 | Model benchmark: embeddings, rerankers, 3 SLM candidates, managed tiers | AI | M1-02 | O-2, R-4, OD-6 | Benchmark report; SLM chosen and approved |
| M2-10 | M2 | Define "core workloads" and degraded modes | business + AI | none | OD-9, NFR-15 | Signed definition |
| M2-11 | M2 | Gate 1 evidence pack and MRM review | AI + business | all M2 | FR-GOV-02 | Pack submitted; MRM agrees validation plan |
| M3-03 | M3 | Gold sets v1 for remaining jurisdictions (MiFID II, MAS, HKMA, SEC/FINRA) | business + AI | M1-02 | G-6 | Frozen per jurisdiction |
| M4-02 | M4 | LightGBM ranker: in-region training, calibration, SHAP, fairness tests | AI + data | M1-13, OD-10 | FR-AGT-05 | T-28: recall ≥ engine baseline; or baseline-only decision recorded |
| M4-05 | M4 | SAR gold set and seeded-hallucination set (pilot regulator) | business + AI | OD-7 | G-7, R-1 | Frozen sets |
| M5-05 | M5 | MRM validation of RAG, ranker, SAR agent | business + AI | M5-02 | FR-GOV-02 | Signed validation reports |
| M5-07 | M5 | Gate 2 evidence pack | AI + business | all M5 | Gate 2 | Submitted to Steering Committee |
| M7-04 | M7 | Ranker retraining schedule; gold-set refresh process | AI | M5-03 | FR-GOV-05 | Retraining job and refresh calendar live |

## other (business / PM / unassigned) (8 tasks)

| Task | Milestone | Task text | Owner (as written) | Depends | Ref | Done when |
| :-: | :-: | :--- | :-: | :-: | :-: | :--- |
| M0-01 | M0 | Decision workshops; record OD-1 to OD-8, OD-11, OD-13, OD-14 | business | none | OD-1-OD-14 | Signed decision log in `docs/` |
| M0-03 | M0 | Zero-retention contract check and attestation record per endpoint and region | business | OD-6 | FR-SOV-04, GAP-08 | Attestation per endpoint, or a recorded "none approved" (kill switch) |
| M4-11 | M4 | Analyst and officer training; pilot cohort selected | business | none | R-7 | Cohort trained; seeded-error QA explained |
| M5-02 | M5 | Assisted pilot with cohort; time-and-motion vs M0-02 baseline | business | M5-01 | G-1, G-7 | Measured median time and acceptance over ≥ 2 months |
| M5-04 | M5 | Officer-rated SAR quality reviews | business | M5-02 | G-7 | Ratings for every pilot SAR |
| M6-11 | M6 | Compliance mapping per regime | business | M5-06 | NFR-08 | T-52 signed |
| M7-03 | M7 | Benefit tracking and r-ROI audit | business | M7-01 | G-1, strategy step 6 | Monthly benefit report |
| M7-05 | M7 | Quarterly EU AI Act documentation and annual MRM validation cadence | business | M5-06 | FR-GOV-04 | Calendar and owners set |

