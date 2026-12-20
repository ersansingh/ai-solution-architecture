# Engineering Implementation Plan: Telecom Customer Churn Prediction Platform (Azure)

> **Problem statement:** [`customer-churn-prediction-requirements.md`](customer-churn-prediction-requirements.md) (v0.1, 2026-12-19)
> **Algorithm / model recommendation:** [`algorithm-recommendation.md`](algorithm-recommendation.md) (2026-12-19)
> **System design:** [`design/system-design.md`](design/system-design.md) (v0.1) · **Diagram:** [`design/architecture.drawio`](design/architecture.drawio) (12 pages) · inventory: [`design/diagram-inventory.md`](design/diagram-inventory.md)
> **Strategy / funding roadmap:** [`business-strategy-roadmap/business-strategy-roadmap.md`](business-strategy-roadmap/business-strategy-roadmap.md) (Gates 0-3)
> **Plan date / version:** 2026-12-20 · v1 (draft for review)
> **Status labels used:** **VERIFIED** (I ran or parsed it) · **INFERRED** (read from the documents) · **ASSUMPTION** (needs confirmation)

---

## 1. Purpose and Scope

This plan turns the approved requirements, the LightGBM + SHAP recommendation and the Azure system design into a build plan for the `customer-churn-prediction` app in this mono-repo. It covers the work from the Gate 0 data audit to a controlled production go-live of the MVP. That means a nightly churn score for every active customer and a real-time explained score in the CRM. It also covers a daily ranked list for Marketing, weekly retraining with promotion gates, and drift and performance monitoring. The repository holds no code, IaC or pipeline for this app today (**VERIFIED**: `apps/customer-churn-prediction/` contains only `docs/`; `deploy/customer-churn-prediction/` contains only a README; `.github/workflows/` does not exist).

**In scope** (requirements §3.1 and §3.3 MVP)
- 90-day churn probability for every active customer, daily (FR-SCORE-01), and a real-time REST score for the CRM (FR-SCORE-02/03).
- Top-5 business-language drivers with every score, stored for audit (FR-EXPL-01..04).
- Ingestion from six sources, cleaning, point-in-time features in Feast (FR-DATA-01..05).
- Weekly retraining, MLflow registry, promotion gates, rollback (FR-MLOP-01..05).
- Drift, realised-performance and API monitoring with alerts (FR-MON-01..04); explainability dashboard (FR-RPT-02).
- Security, privacy and GDPR controls (FR-SEC-01..03, NFR-07/08).

**Out of scope / guardrails** (each one is enforced and tested, TC-39)
- **No retention-offer execution.** The platform publishes a ranked list only. No identity of the platform has write access to campaign execution in the marketing platform (§3.2).
- **No changes to CRM or billing.** Source-system identities are read-only; the only CRM-facing surface is the scoring API (§3.2).
- **No speech-to-text, and no transcript features** until the DPO approves Q-5. A feature allowlist check fails the build if a transcript-derived feature is registered (§3.2, Q-5).
- **Single country.** Infrastructure is parameterised by region, but only one country's data is onboarded (§3.2, Q-1).
- **No direct mobile API.** Offer eligibility reaches the mobile app only through the CRM (INT-07).
- **No GPUs.** All node pools and AML clusters are CPU-only (constraint §10, algorithm §11).

**Team and constraints:** the strategy document's build team is an **ASSUMPTION** carried into this plan: 0.5 architect, 2 ML engineers, 3 data engineers, 1 backend engineer, 1 DevOps engineer, 1 QA engineer and 0.5 product manager, for 7 months, engineering in India. Stack constraints come from requirements §10. They are Azure ML, ADLS Gen2, Event Hubs, AKS with KServe, Feast, MLflow, Prometheus/Grafana/Azure Monitor and GitHub Actions. Budget: USD 600K/year (NFR-12), which the Year-1 TCO exceeds (G-09).

---

## 2. Inputs and Inventory

| Input | Path | Version/date | Notes |
| :--- | :--- | :--- | :--- |
| Requirements (PRD/SRS) | `customer-churn-prediction-requirements.md` | 0.1, 2026-12-19 | 41 FRs, 13 NFRs, 4 BRs, 7 assumptions, 5 open questions. IDs used as-is. |
| Algorithm report | `algorithm-recommendation.md` | 2026-12-19 | LightGBM (primary), XGBoost (alternative), L1/L2 Logistic Regression (baseline), TreeSHAP, Optuna, temporal CV. Confidence Medium-High. |
| System design | `design/system-design.md` | 0.1, 2026-12-19 | Predictive ML pattern on Azure, Central India primary / South India DR. IaC and CI/CD explicitly not generated (§10-11). |
| Diagram | `design/architecture.drawio` | 12 pages | Parsed with the skill script (below). |
| Strategy | `business-strategy-roadmap/business-strategy-roadmap.md` (+ `requirements-financial-parameters.md`, `financial-model-*.{json,md}`) | 2026-12-19 | Indicative, not for funding approval. Gates 0-3 with kill switches; Year-1 TCO USD 696,664. |
| IaC / pipelines | none | n/a | **VERIFIED** absent. |
| Engineering profile | none | n/a | Mono-repo conventions in `CLAUDE.md` and the reference `monorepo-conventions.md` apply. |

**Diagram inventory summary** (from `scripts/drawio_inventory.py`, VERIFIED)

| Page | View | Components | Edges | Script issues |
| :--- | :--- | :-: | :-: | :--- |
| 1 | Logical Architecture | 49 | 15 | 28 components with no connection |
| 2 | Infrastructure (Azure overview) | 35 | 6 | 24 with no connection |
| 3 | Infrastructure (region detail) | 36 | 8 | 23 with no connection; 13 duplicate labels (expected: mirrored zones) |
| 4 | Data Architecture | 31 | 5 | 29 with no connection |
| 5 | MLOps CI/CD | 35 | 6 | 35 with no connection |
| 6 | Model Serving | 20 | 8 | 10 with no connection; 2 edges with an empty endpoint |
| 7 | Security & Governance | 28 | 6 | 20 with no connection |
| 8 | Monitoring & Operations | 24 | 4 | 22 with no connection |
| 9 | Data Governance & Privacy | 20 | 10 | 9 with no connection |
| 10 | Model Governance & HITL | 21 | 6 | 18 with no connection |
| 11 | Resilience & Fallback | 25 | 6 | 18 with no connection |
| 12 | FinOps & Cost Optimization | 23 | 4 | 18 with no connection |

Limits: the script reads structure, not visual layout. Many "no connection" items are catalogue cards inside containers (for example the control lists on pages 7, 8 and 12) and are not missing flows. The design itself says no visual preview was done (§8). **No human visual check was done for this plan.**

---

## 3. Requirement-to-Design Traceability

Diagram pages: p1 logical · p2/p3 infra · p4 data · p5 MLOps · p6 serving · p7 security · p8 monitoring · p9 privacy · p10 governance · p11 resilience · p12 FinOps. Task IDs (`T-0xx`) are in section 10; test IDs (`TC-xx`) in section 11.

| Req ID | Requirement (short) | Source § | Design component(s) | Page | Model / rule | Milestone | Test ID(s) | Coverage |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FR-SCORE-01 | Daily score for every active customer | 5.1 | Batch Scoring Job (Spark), Score Store | p1, p4 | LightGBM + calibrator | M3 (1M), M5 (18M) | TC-17 | Full |
| FR-SCORE-02 | REST API: score, band, timestamp | 5.1 | APIM, KServe transformer, Threshold Config | p1, p6 | Band rule (A-7) | M3 | TC-13 | Full |
| FR-SCORE-03 | Current score ≤ 500 ms; 404 on unknown ID | 5.1 | Transformer, Feast online, predictor | p6 | LightGBM | M2 spike, M4 | TC-14, TC-15 | Full |
| FR-SCORE-04 | Daily ranked list above configurable threshold | 5.1 | Campaign List Publisher, Threshold Config | p1, p4 | Threshold rule | M3 | TC-18 | Partial: marketing interface TBD (OD-11) |
| FR-SCORE-05 | Stale batch score if live inference down | 5.1 | Circuit breaker, Score Store, fallback chain | p6, p11 | Fallback rules | M3 | TC-16 | Full |
| FR-SCORE-06 / BR-01 | Churn = terminated or inactive > 90 days | 5.1, 9 | Label builder | p4 | Label rule | M1 | TC-01 | Full |
| FR-EXPL-01 / BR-03 | Top-5 drivers with direction and contribution | 5.2 | Explainer (TreeSHAP) | p1, p6, p10 | TreeSHAP | M2, M3 | TC-10, TC-11 | Partial: AC conflict G-01 |
| FR-EXPL-02 | Business-language drivers | 5.2 | Driver Translator | p1, p6 | Translation catalogue | M2 | TC-12 | Full |
| FR-EXPL-03 | Global importance per model version | 5.2 | MLflow artifacts, explainability dashboard | p5, p8 | Mean abs SHAP | M5 | TC-20 | Full |
| FR-EXPL-04 | Store explanation with each score | 5.2 | Score Store (latest), score history | p4, p7 | n/a | M3 | TC-19 | Partial: history store missing (G-03) |
| FR-DATA-01 | Daily ingest from six sources | 5.3 | Data Factory, Event Hubs, CDC/file drop, Bronze | p4 | Data contracts | M1 | TC-05 | Full |
| FR-DATA-02 | De-duplicate, standardise addresses | 5.3 | Silver dedupe + address standardisation | p4 | Match rules | M1 | TC-02 | Full |
| FR-DATA-03 | Missing, outlier, imbalance rules, versioned | 5.3 | Outlier cap + missing rules; training class weights | p4, p5 | 6σ cap, `scale_pos_weight` | M1, M2 | TC-03, TC-07 | Full |
| FR-DATA-04 | Same features for training, batch, online | 5.3 | Feast offline/online, shared definitions | p1, p4 | Feast | M1, M3 | TC-04, TC-06 | Full |
| FR-DATA-05 | Late feed > 4 h: alert, score on last good data | 5.3 | Feed freshness monitor | p4, p8 | Freshness rule | M5 | TC-28 | Full |
| FR-MLOP-01 | Weekly automatic retrain | 5.4 | Azure ML pipeline (weekly + drift) | p5 | Pipeline schedule | M5 | TC-21 | Full |
| FR-MLOP-02 | Register model with metrics, data version, params | 5.4 | MLflow registry | p5 | n/a | M2, M5 | TC-22 | Full |
| FR-MLOP-03 / BR-02 | Promote only if P ≥ 85%, R ≥ 80%, AUC ≥ 0.90 | 5.4 | Metric gate, approval gate | p5, p10 | Gate rule | M5 | TC-07, TC-08 | Full (feasibility risk G-14) |
| FR-MLOP-04 | Rollback within 15 min | 5.4 | Canary/rollback, registry stages | p5, p10 | n/a | M5 | TC-23 | Full |
| FR-MLOP-05 | Daily feature refresh | 5.4 | Feast materialize | p1, p5 | n/a | M3 | TC-24 | Full |
| FR-MON-01 | Daily input and score drift, alert | 5.5 | Evidently (PSI/KS), alerting | p1, p8 | PSI > 0.2 (p8) | M5 | TC-25 | Full |
| FR-MON-02 | Monthly realised precision and recall | 5.5 | Monthly outcome review | p5, p10 | n/a | M5 | TC-26 | Partial: 90-day label lag (G-02) |
| FR-MON-03 / NFR-06 | Alert on ≥ 3% degradation | 5.5 | Drift + degradation alerts | p8, p10 | ≥ 3% rule | M5 | TC-26 | Full |
| FR-MON-04 | Latency, error rate, throughput metrics | 5.5 | Prometheus, OTel | p6, p8 | n/a | M4 | TC-27 | Full |
| FR-RPT-01 | Executive KPI dashboard | 5.6 | Synapse KPI marts, exec dashboard | p4, p8 | n/a | Backlog (Phase 2) | TC-41 | **Gap**: data sources (G-05) |
| FR-RPT-02 | Explainability dashboard by segment | 5.6 | Explainability dashboard | p8 | n/a | M5 | TC-41 | Full |
| FR-SEC-01 / BR-04 | Mask sensitive fields for non-privileged users | 5.7 | Field masking, Purview | p7, p9 | Masking policy | M5 | TC-30 | Full |
| FR-SEC-02 | RBAC; log every score request and data access | 5.7 | Entra ID, APIM, audit log | p6, p7 | n/a | M3, M4 | TC-29 | Full (cost risk G-04) |
| FR-SEC-03 | GDPR deletion within 30 days | 5.7 | GDPR erasure workflow | p7, p9 | n/a | M5 | TC-31 | Full |
| NFR-01 | p95 < 500 ms | 6 | Serving path, autoscaler | p6 | n/a | M2, M4 | TC-15 | Full |
| NFR-02 | 5,000 predictions/s | 6 | KServe HPA/KEDA, CPU pool | p6 | n/a | M4 | TC-15 | Full |
| NFR-03 | 18M scored within 4 h | 6 | Batch job on spot pool | p1, p12 | n/a | M5 | TC-17 | Full |
| NFR-04 | 99.95% availability | 6 | Multi-zone AKS, DR region, fallback chain | p2, p11 | n/a | M5 | TC-34 | Full |
| NFR-05 | P/R/AUC targets | 6 | Evaluation + gates | p5, p10 | n/a | M2, M5 | TC-07 | Full |
| NFR-07 | TLS 1.2+, AES-256 | 6 | Front Door, mTLS, CMK | p7 | n/a | M4 | TC-32 | Full |
| NFR-08 | GDPR/ISO/SOC 2; audit log 1 year | 6 | Audit log, retention rules, Purview | p7, p9 | n/a | M5 | TC-33 | Full |
| NFR-09 | 2× customers without redesign | 6 | Spark + Redis sizing | p3 | n/a | M5 | TC-35 | Full |
| NFR-10 | Threshold change live < 15 min, no redeploy | 6 | Threshold Config | p1 | n/a | M3 | TC-18 | Partial: no store designed (G-06) |
| NFR-11 | Alerts within 5 min | 6 | Alerting | p1, p8 | n/a | M5 | TC-25, TC-26 | Full |
| NFR-12 | ≤ USD 600K/year | 6 | FinOps controls | p12 | n/a | M0, M5 | TC-36 | Partial: Year-1 over cap (G-09) |
| NFR-13 | Rep reads score in ≤ 10 s | 6 | CRM sidebar (CRM team) | p1 | n/a | M4 | TC-37 | Partial: CRM-owned UI |

**Diagram components with no requirement**

| Component | Page | Verdict |
| :--- | :--- | :--- |
| Mobile App (offer eligibility) | p1 | Out of build scope: INT-07 says "via CRM". No component is built; guardrail TC-39. |
| Synapse (KPI marts) | p2, p4 | Justified by FR-RPT-01, deferred to Phase 2 with it. |
| ExpressRoute gateway, Corporate DNS | p2 | Justified only if source systems are on-premises (**ASSUMPTION** A-P3). |
| Bastion, NAT Gateway, Azure Firewall, UDRs | p3 | Operational and security necessity (NFR-07/08). |
| Sentinel, annual pen test | design §5, p7 | Justified by NFR-08 (SOC 2 / ISO 27001). |
| Cost Mgmt, reserved instances, spot pools | p12 | Justified by NFR-12. |

---

## 4. Gaps, Conflicts and Corrections to the Inputs

### 4.1 Requirements ↔ design

| ID | Sev | Source | Finding (both sides) | Resolution / who approves | Milestone |
| :--- | :-: | :--- | :--- | :--- | :--- |
| G-01 | H | Req §5.2 AC; design §5 | Req: "5 drivers whose contributions sum with the base value to the score within 1% tolerance". Design: "LightGBM predictor, probability calibrator, TreeSHAP explainer". TreeSHAP values add up to the **raw log-odds margin**, not the calibrated probability. A top-5 subset of 240 features cannot sum to the full score. | ADR-10: report contributions in raw-margin space with an "all other factors" residual, so 5 drivers + residual + base = margin (exact). Show the calibrated probability as the score. Head of Data Science + product owner approve the AC rewording (OD-8). | M2 |
| G-02 | H | Req FR-MON-02/03, FR-MLOP-03; design §12 | Req: "track realised precision and recall ... monthly" and promote on "a holdout set". The prediction horizon is 90 days, so outcomes for a score are only known ≥ 90 days later. Design: "realized precision and recall monthly against outcomes", with no lag stated. | Monthly job evaluates the cohort scored ≥ 90 days earlier. Weekly retrain uses the most recent fully-labelled window as holdout. Head of Data Science approves; requirement note added. | M1 |
| G-03 | M | Req FR-EXPL-04, §7.1; design §3 | Req: store the explanation "with each score", churn scores retained "2 years". Design: "Cosmos DB for the latest score and its explanation". No store for score history. | Append-only `scores` table in ADLS Gold (partitioned by score date, 2-year lifecycle). Cosmos keeps the latest score only. Architect approves (design edit). | M3 |
| G-04 | M | Req FR-SEC-02; strategy 3B | Req: "log every score request" at up to 5,000 req/s. Strategy: observability is 23% of infra cost, with no audit-volume line. | Structured audit event per request to Log Analytics (Basic logs) with export to ADLS archive for 1 year. Measure the cost at the load test (T-065). FinOps owner signs off. | M4 |
| G-05 | M | Req FR-RPT-01, INT-06; design §5 | Req: dashboard of "churn rate, campaign conversion, CLV and acquisition cost". No interface supplies CLV or acquisition cost; design names "Synapse KPI marts" with no source. | Deferred to Phase 2 (requirements §3.3 already phases the executive dashboard there). Finance data source is an open item. | Backlog |
| G-06 | M | Req NFR-10; design §5; p1 | Req: threshold "changeable without redeploy, live in < 15 min". Design: "threshold configuration service". On p1 "Threshold Config (risk bands)" has no connection and no store. | ADR-5: Azure App Configuration, with transformer and publisher refresh ≤ 60 s and every change audited. Architect approves. | M3 |
| G-07 | L | Req FR-SCORE-01 AC; algorithm §9 | Req: "scored using imputation and flagged 'low data quality'". Algorithm: "LightGBM's native NaN handling". | Native missing handling satisfies the intent; flag is computed from the missing-feature ratio. Product owner confirms wording. | M3 |
| G-08 | H | Req Q-1, §10; strategy LOC-02/04 | Region "Central India / South India" is GIVEN, but data residency is "Not stated; Q-1 open; GDPR applies". | No production personal data lands until OD-3 is decided. Dev and staging use masked or synthetic extracts. DPO owns. | M0 |
| G-09 | M | Req NFR-12; strategy budget check | Req: "≤ USD 600,000" per year. Strategy: "Year-1 TCO of $696,664 exceeds ... by $96,664 (16%)". | OD-6 (does the cap cover the one-time build?). Sponsor and CFO own. | M0 |
| G-10 | M | Req FR-EXPL-02 vs FR-SEC-01/BR-04 | Drivers in business language shown to every rep may reveal sensitive attributes (for example demographics) that FR-SEC-01 masks. | Driver allowlist: protected and sensitive features never appear as displayed drivers. Whether they are model inputs at all is decided with the fairness audit (OD-9). DPO approves. | M2 |

### 4.2 Model report ↔ design

| ID | Sev | Source | Finding (both sides) | Resolution / who approves | Milestone |
| :--- | :-: | :--- | :--- | :--- | :--- |
| G-11 | M | Algorithm §11; design §6 | Algorithm: "Real-time REST (KServe) reads the stored score and features". Design: transformer fetches features, then "the predictor returns a calibrated probability; the explainer returns TreeSHAP top-5" on every request. | Design wins (ADR-2): live scoring per request, with batch score as fallback. Latency spike T-037 measures it; if p95 fails, switch to precomputed-first (OD-12). Architect approves. | M2 |
| G-12 | L | Algorithm §7 Rank 3; design | Logistic Regression baseline is not in the design or diagram. | Benchmark only (T-024), not a serving component. Rule-based fallback (p11 step 4) is separate and not a model. | M1 |
| G-13 | L | Strategy Gate 1; Req FR-MLOP-03 | Gate 1: "ROC-AUC ≥ 0.85"; production gate: "ROC-AUC ≥ 0.90". | Not a conflict: 0.85 is the POC exit (M2), 0.90 is the production promotion gate (M5). Both appear in the plan. | M2, M5 |
| G-14 | H | Algorithm §10, §15 | "Precision ≥ 85% together with recall ≥ 80% at an 18% base rate is an ambitious operating point... may show that the two targets cannot both be met." | Threshold study T-034 at M2. If infeasible, sponsors agree a target pair tied to offer economics (OD-7) before M5. | M2 |

### 4.3 Design ↔ diagram

| ID | Sev | Source | Finding (both sides) | Resolution / who approves | Milestone |
| :--- | :-: | :--- | :--- | :--- | :--- |
| G-15 | M | Design §3; p6 | Design: "served by KServe (transformer / predictor / explainer)". p6: "Predictor LightGBM + calibrator (ONNX)" and a separate "Explainer TreeSHAP" with no connection. TreeSHAP needs the native tree model, which ONNX export does not keep, and a separate explainer hop costs latency. | ADR-3: one custom predictor serving the native LightGBM booster, the calibrator and TreeSHAP (`pred_contrib`). Required diagram/design edit; architect approves. | M2 |
| G-16 | M | Design §9; p3; p11 | Design: "Central India across 2 availability zones"; p3 draws 2 zones. p11: "AKS (3 zones)". | OD-13. Default 3 zones for AKS, Redis and Event Hubs (99.95% target), keeping the p3 subnet plan per zone. Architect approves. | M0 |
| G-17 | M | Design §6; p1 | Design §6 describes real-time steps 2-5 and batch steps 2-3. On p1 the predictor, calibrator, explainer, translator, threshold config, campaign publisher inputs and 5 of 6 source systems have no connection (28 components). | The plan traces from the design text. Architect adds the missing edges to p1. | M0 |
| G-18 | L | Design §12; p5 | Design: "model artifacts and datasets versioned". p5: "Training dataset version (DVC tag)". DVC is in no other document. | ADR-6: MLflow dataset logging + immutable ADLS snapshot paths, no DVC. Diagram edit. | M1 |
| G-19 | L | p6 | Two p6 edges have an empty endpoint ("AKS Ingress + LB mTLS -> [Route]", "-> [Metrics + logs]"). | Diagram fix only. | M0 |

### 4.4 Design ↔ IaC / pipeline

| ID | Sev | Source | Finding (both sides) | Resolution / who approves | Milestone |
| :--- | :-: | :--- | :--- | :--- | :--- |
| G-20 | H | Design §9-11; repo | Design: "Terraform for all infrastructure, GitHub Actions CI, ArgoCD GitOps". Repo: no Terraform, no workflow, no manifests (**VERIFIED**). Every infra component is "not yet in IaC". | Built incrementally: T-008 (foundation), T-040 (dev AKS), T-060 (staging), T-079 (prod + DR). | M0-M5 |
| G-21 | M | Design §9; `CLAUDE.md` | Design: "dev → staging → prod". Mono-repo convention: `local`, `dev`, `test`, `pre-prod`, `prod`. Strategy costs "prod + staging" only. | OD-10. Default: `local`, `dev`, `staging`, `prod` (+ DR), matching the funded cost model; folder names follow `deploy/<env>/`. Platform lead approves. | M0 |
| G-22 | L | Design §10-11 | IaC and CI/CD "not generated here"; promotion rules and approvals undefined. | Defined in section 12 of this plan. | M0 |

**Required edits to input documents** (the plan does not edit them)
- `system-design.md` + `architecture.drawio`: merge explainer into the predictor and drop ONNX (G-15); zone count (G-16); p1 flows (G-17); dataset versioning (G-18); p6 broken edges (G-19); score history store (G-03); threshold store (G-06). Owner: architect.
- `customer-churn-prediction-requirements.md`: FR-EXPL-01 AC wording (G-01); FR-MON-02 label-lag note (G-02); record answers to Q-1..Q-5. Owner: product owner, with Head of Data Science and DPO.
- `business-strategy-roadmap.md`: budget-cap interpretation (G-09); replace ASSUMED offer economics after Gate 0. Owner: sponsor and Finance.

---

## 5. Decisions

### 5.1 Architecture decisions (ADR)

| ID | Decision | Options considered | Why | Consequence |
| :--- | :--- | :--- | :--- | :--- |
| ADR-1 | One mono-repo app `apps/customer-churn-prediction` (package `customer_churn_prediction`) with subpackages for features, training, scoring, serving, batch, publishing and monitoring. One serving image; the same wheel runs on Databricks and Azure ML. | One app per runtime; separate repos | Mono-repo convention "one deployable service per use case"; FR-DATA-04 is easiest when one package owns the feature code. | Several entry points in one package; deployment assets in `deploy/customer-churn-prediction/`; QE suites in `qe/<suite>/customer-churn-prediction/`. |
| ADR-2 | Real-time path scores live (Feast online → predictor + TreeSHAP), with the 5-step fallback chain of p11. | Precomputed-first lookup (algorithm §11) | The design outranks the algorithm report on architecture; "current score" in FR-SCORE-03. | Latency is the top technical risk, so it is measured in M2 (T-037). Reversible to precomputed-first (OD-12) without changing the API. |
| ADR-3 | Custom KServe predictor serving the native LightGBM booster, isotonic calibrator and TreeSHAP via `pred_contrib`. Transformer handles validation, features, translation, bands and fallback. | ONNX predictor + separate explainer (p6); MLServer + KServe explainer | TreeSHAP needs the tree model; one hop fewer inside the 500 ms budget. | Design/diagram edit (G-15). One model artifact contract (section 8). |
| ADR-4 | Batch scoring is a Databricks Spark job using the same package, the Feast offline store and the MLflow model. It writes the latest score to Cosmos DB and appends history to ADLS Gold `scores`. | AML batch endpoint; KServe batch | Design names Spark for the 18M job; reuses the data platform and spot pool. | Spark-compatible model loading (pandas UDF); history table added (G-03). |
| ADR-5 | Risk thresholds and bands live in Azure App Configuration; transformer and publisher refresh ≤ 60 s; changes audited. | ConfigMap (needs redeploy); Cosmos document | NFR-10 "no redeploy, < 15 min". | Marketing gets a change procedure (Entra role), not raw portal access. |
| ADR-6 | Dataset versions are MLflow dataset logs pointing at immutable ADLS snapshot paths. No DVC. | DVC (p5) | MLflow is already mandated (§10); one fewer tool. | Diagram edit (G-18). GDPR erasure must also cover snapshots (T-077). |
| ADR-7 | GitOps: ArgoCD syncs KServe/Helm manifests from `deploy/customer-churn-prediction/`; CI builds, tests and opens promotion PRs but holds no cluster credentials. | CI runs `kubectl` / `helm upgrade` | Design §9 names ArgoCD; mono-repo convention forbids CI cluster access. | Promotion is a Git change; rollback is a revert or a registry alias switch (T-073). |
| ADR-8 | KServe containers follow KServe's port and probe defaults instead of the mono-repo "port 8000 + `GET /health`" contract. | Wrap KServe to listen on 8000 | KServe owns the server and probes. | Documented deviation in the app README; non-root, read-only filesystem, JSON logs and SHA tags still apply. |
| ADR-9 | Local and integration testing use Docker Compose / Testcontainers with Redis, Azurite, the Cosmos DB emulator, a local MLflow server and the Event Hubs emulator. | Shared dev subscription only | Fast feedback without cloud cost; mono-repo `deploy/local` pattern. | Emulator gaps (for example Cosmos consistency) are covered by staging tests. |
| ADR-10 | Explanations use raw-margin TreeSHAP values with an "all other factors" residual; the displayed score is the calibrated probability. | SHAP on calibrated probability (approximate); KernelSHAP | Exact additivity; satisfies the intent of FR-EXPL-01 AC1. | Needs AC rewording (G-01, OD-8). |

### 5.2 Open decisions (OD)

| ID | Decision needed | Owner | Default if no answer | Needed by | Blocks |
| :--- | :--- | :--- | :--- | :--- | :--- |
| OD-1 | Unit of prediction for multi-line accounts (Q-3) | Product owner | Customer-level | M0 | T-018, T-019 |
| OD-2 | Who approves model promotion (Q-4) | Head of Data Science | Data scientist approves; risk informed | M2 | T-072 |
| OD-3 | First-release countries and residency (Q-1) | DPO | One country; Central India region; no prod personal data until decided | M0 | T-008 prod apply, T-079 |
| OD-4 | Transcripts as model input (Q-5) | DPO | Excluded (Phase 2) | Phase 2 | Backlog |
| OD-5 | Offer cost, save rate, ARPU, margin (Q-2); Gate 0 kill check | Marketing + Finance | Strategy's ASSUMED values ($30, 25%, $45, 35%) | M0 | Gate 0, T-034 |
| OD-6 | Does the USD 600K cap include the one-time build? | Sponsor + CFO | Cap applies to run cost only | M0 | Gate 0 |
| OD-7 | Agreed precision/recall pair if both targets are not jointly reachable | Sponsors + Head of Data Science | Keep 85% / 80%, report at campaign threshold | M2 | T-072 |
| OD-8 | FR-EXPL-01 AC: explanation space and residual term | Head of Data Science + product owner | ADR-10 | M2 | TC-10 |
| OD-9 | Protected attributes, fairness metrics and thresholds; displayed-driver allowlist | DPO | Disparate impact ≥ 0.80 per segment; demographics never shown as drivers | M2 | T-033, T-035 |
| OD-10 | Environment set | Platform lead | `local`, `dev`, `staging`, `prod` + DR | M0 | T-008 |
| OD-11 | Marketing platform and CRM interface details (protocol, auth, push or pull, file format) | Marketing IT, CRM owner | REST push for the ranked list; CRM calls APIM with OAuth2 client credentials | M3 | T-050, T-062 |
| OD-12 | Keep live scoring or switch to precomputed-first | Architect | Live (ADR-2) if T-037 shows p95 < 350 ms at the scaled test load | M2 | T-043 |
| OD-13 | 2 or 3 availability zones | Architect | 3 zones | M0 | T-008, T-040 |
| OD-14 | Calibration acceptance thresholds (ECE, Brier vs champion) | Head of Data Science | ECE ≤ 0.02; Brier not worse than champion | M2 | TC-09 |

---

## 6. Component Build Specs

| Component | Purpose | Tech / service | Inputs → outputs | Data stores | Key behaviours & edge cases | Owner role | Size | Acceptance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| Batch ingestion (p4) | Daily pull of CRM, billing, support, marketing | Data Factory, CDC/file drop | Source extracts → Bronze | ADLS Bronze | Idempotent by load date; contract check before landing; late-feed detection | data | M | TC-05, TC-28 |
| Stream ingestion (p1, p4) | Usage and digital events | Event Hubs + Capture | Events → Bronze | Event Hubs, ADLS | Partition by customer; replay from capture; schema drift alert | data | S | TC-05 |
| Silver cleaning (p4) | Master customer record, address standardisation, outliers, missing rules | Databricks Spark | Bronze → Silver | ADLS Silver | Merge log for every dedupe (FR-DATA-02 AC1); 6σ cap flagged (AC2); rules versioned | data | L | TC-02, TC-03 |
| Label builder (p4) | BR-01 labels | Spark | Silver → labels | ADLS Gold | Exactly-90-days boundary; label as-of date; unit per OD-1 | data / AI | S | TC-01 |
| Feature pipelines (p4) | Point-in-time Gold features (up to 240) | Spark | Silver → Gold | ADLS Gold | Every feature has an event timestamp; no data after as-of date | data | L | TC-04 |
| Feature store (p1, p4) | One definition for training, batch and online | Feast (ADLS offline, Redis online) | Gold → offline / online | ADLS, Redis | Daily materialisation; transcript features blocked by allowlist | AI | M | TC-06, TC-24, TC-39 |
| Training pipeline (p5) | Weekly retrain and drift-triggered retrain | Azure ML pipeline, Optuna, MLflow | PIT dataset → registered model | MLflow, ADLS snapshots | Temporal CV grouped by customer; class weights; calibration; evaluation report | AI | L | TC-21, TC-22 |
| Promotion gates (p5, p10) | Block unfit models | Python gate step in pipeline + GitHub environment approval | Evaluation report → pass/fail | MLflow tags | Missing metric fails; explainer-present check; fairness; approver per OD-2 | AI / devops | M | TC-07, TC-08, TC-11, TC-40 |
| Predictor (p6) | Calibrated probability + TreeSHAP | Custom KServe model (LightGBM booster) | Feature vector → probability, contributions | MLflow artifact | Model version in response; CPU only; warm start | developer / AI | M | TC-10, TC-15 |
| Scoring transformer (p6) | Validate ID, fetch features, call predictor, translate drivers, assign band, fallback | KServe transformer (Python) | Request → response | Redis, Cosmos (fallback), App Config | 404 on unknown ID; 300 ms predictor timeout → stale score; low-data-quality flag; audit event | developer | L | TC-13, TC-14, TC-16 |
| Driver translator (p1, p6) | Feature → business text, direction | Versioned catalogue in package | Contributions → drivers | Package resource | Every displayable feature has text; sensitive features excluded (G-10) | AI + business | S | TC-12 |
| Threshold config (p1) | Bands and campaign threshold | Azure App Configuration | Marketing change → live in ≤ 60 s | App Config | Audited changes; validated ranges | developer | S | TC-18 |
| Batch scoring job (p1) | Score all active customers nightly | Databricks Spark (spot) | Feast offline + model → scores + drivers | Cosmos DB, ADLS Gold `scores` | Exceptions report; idempotent per score date; < 4 h at 18M | data / AI | M | TC-17, TC-19 |
| Campaign list publisher (p1) | Daily ranked list above threshold | Python job | Scores + threshold → list | ADLS (sent lists) | Interface per OD-11; no campaign-execution permission | developer | S | TC-18, TC-39 |
| API edge (p1, p6) | Auth, rate limit, WAF | Front Door + WAF, APIM, AKS ingress (mTLS) | CRM request → transformer | n/a | OAuth2 via Entra; role check (FR-SEC-02 AC); per-request audit | devops | M | TC-29, TC-32 |
| Drift monitoring (p8) | Daily input and score drift | Evidently job | Gold features + scores → PSI/KS report, alerts | ADLS, Azure Monitor | PSI > 0.2 alert; drift-triggered retrain | AI | M | TC-25 |
| Realised performance (p10) | Monthly realised P/R against outcomes | Python job | Scores ≥ 90 days old + labels → metrics | ADLS | "Insufficient data" when no outcomes; ≥ 3% drop alert | AI | S | TC-26 |
| Feed freshness monitor (p4, p8) | Late feeds | Data Factory / Azure Monitor alert | Load metadata → alert | n/a | > 4 h alert; last-good-data flag on scores | data | S | TC-28 |
| GDPR erasure workflow (p9) | Delete a customer on verified request | Logic App or Databricks job | Request → deletions + receipt | All stores | Covers lake, Feast offline/online, Cosmos, history, snapshots; models retrained next cycle | data / developer | M | TC-31 |
| Governance (p7, p9) | Masking, lineage, retention | Purview, Databricks/Synapse masking, lifecycle rules | Policies → enforced access | ADLS, Log Analytics | Masked by default (BR-04); 1-year audit retention | data / devops | M | TC-30, TC-33 |
| Dashboards (p8) | Model monitoring, drift, explainability by segment, global importance | Grafana, Azure Monitor workbooks | Metrics + reports → views | n/a | Per model version; no personal data on dashboards | AI | M | TC-20, TC-41 |
| Platform IaC (p2, p3) | Network, AKS, data and security services, DR | Terraform | Code → Azure resources | Remote state (Storage) | Private endpoints only; CMK; tags; 3-zone default | devops | L | TC-32, TC-34 |

---

## 7. Data and Model Plan

- **Data sources and access:** CRM, billing, usage analytics, support, digital channels, marketing (INT-01..06). Each needs a read-only identity and a 3-month sample extract in M0 (T-001), then 5 years of history for training (M1). Gate 0 confirms access and a data-quality score ≥ 70%.
- **Data contracts:** one JSON contract per source (schema, required fields, null policy, freshness SLA), checked at landing. Missing values are explicit nulls, never sentinel values. Contracts are versioned in `apps/customer-churn-prediction/src/customer_churn_prediction/contracts/`.
- **Evaluation set:** the most recent fully-labelled window (≥ 90 days after its scoring date, G-02) is the promotion holdout. It is split by time and grouped by customer, frozen per training run, and logged as an MLflow dataset (ADR-6). No hand labelling is needed: labels come from BR-01.
- **Models and rules:** LightGBM primary; XGBoost challenger; L1/L2 Logistic Regression baseline (benchmark only). The rule-based indicator is fallback step 4 (contract end, no login) and is not a model. Tuned thresholds (decision threshold, bands) belong to the business (A-7, OD-5) and live in App Configuration.
- **Training and promotion:** Azure ML pipeline, weekly plus drift-triggered. Optuna on PR-AUC, class weights, isotonic calibration. Registry stages run Candidate → shadow → canary → Production. Rollback is a registry alias switch plus ArgoCD revert.
- **Metrics and targets**

| Metric | Target | Measured on | Gate |
| :--- | :--- | :--- | :--- |
| ROC-AUC | ≥ 0.85 (POC), ≥ 0.90 (production) | Temporal holdout | Gate 1 (M2); promotion (M5) |
| Precision / recall at campaign threshold | ≥ 85% / ≥ 80% (or OD-7 pair) | Temporal holdout | Promotion (M5) |
| PR-AUC | Tuning objective; not worse than champion | Validation folds | Promotion |
| Calibration | ECE ≤ 0.02, Brier not worse (OD-14) | Holdout | Promotion |
| Lift at top decile | Reported | Holdout | Informational |
| Fairness | Per OD-9 | Holdout by segment | Promotion |
| Realised P/R drift | < 3% drop between cycles | Cohort ≥ 90 days old | Alert (FR-MON-03) |
| Explanation additivity | Exact (residual included) | Every response | TC-10 |

---

## 8. Interfaces and Contracts

| Interface | Producer → consumer | Protocol / schema | Versioning & compatibility | Error semantics | Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Scoring API | Platform → CRM (INT-01) | `GET /churn/v1/customers/{customerId}/score` via APIM; JSON: `score` (0-1), `band`, `drivers[5]` {text, direction, contribution}, `other_factors`, `model_version`, `score_ts`, `freshness` (live / stale / last_good_data), `data_quality` | URI major version; additive fields only within v1; OpenAPI in the app | 404 unknown ID (error code, no score); 403 no role (logged); 200 with `freshness=stale` on fallback; 503 never shown to reps (fallback step 5) | TC-13, TC-14, TC-16, TC-29 |
| Ranked risk list | Publisher → marketing platform (INT-06) | Daily file or REST push per OD-11: customer ID, score, band, top drivers, rank | Schema version field | Retry with idempotency key per score date; delivery receipt stored | TC-18 |
| Source contracts | Sources → Bronze (INT-02..05) | Contract JSON per source | Contract version; breaking change needs approval | Reject batch to quarantine; alert | TC-05 |
| Model artifact | Training → predictor, batch | MLflow model: booster, calibrator, feature list and order, translator catalogue version, metrics | Registry version + alias `champion` | Predictor refuses to start on feature-list mismatch | TC-06, TC-22 |
| Score store | Batch → transformer (fallback) | Cosmos item per customer: latest score, drivers, model version, score date | Item schema version | Missing item → fallback step 3 | TC-16, TC-19 |
| Threshold config | Marketing → transformer, publisher | App Configuration keys `bands.*`, `campaign.threshold` | Labelled snapshots | Invalid range rejected | TC-18 |
| Audit event | Transformer, APIM → Log Analytics | JSON: caller, role, customer ID (pseudonymised), decision, latency | Schema version | Never contains features or personal attributes | TC-29, TC-33 |
| GDPR erasure | DPO tooling → platform | Verified request ID + customer ID | n/a | Receipt per store; failures retried and reported | TC-31 |

---

## 9. Repository Layout and Engineering Standards

```text
apps/customer-churn-prediction/
  docs/                                  requirements, algorithm, design, strategy, this plan
  pyproject.toml                         name = customer-churn-prediction, requires-python >= 3.12
  build.gradle.kts                       plugins { id("monorepo.python-app") }
  Dockerfile                             serving image (transformer + predictor entry points)
  README.md, TRACEABILITY.md (generated)
  src/customer_churn_prediction/
    contracts/   ingestion/   features/  labels/   training/   evaluation/
    serving/     batch/       publishing/   monitoring/   privacy/   translator/
  tests/unit/
qe/itest/customer-churn-prediction/      Testcontainers: Redis, Azurite, Cosmos emulator, MLflow
qe/e2e/customer-churn-prediction/        against dev/staging (BASE_URL)
qe/nft/customer-churn-prediction/        load (5,000 req/s), fault injection, security
qe/ab-testing/customer-churn-prediction/ pilot uplift analysis
qe/waivers/customer-churn-prediction.yaml
deploy/customer-churn-prediction/
  terraform/   (modules + envs: dev, staging, prod, dr)
  k8s/ or helm/   (KServe InferenceService, transformer, HPA/KEDA, PDB, network policies)
  argocd/      local/ (compose)    aml/ (pipeline YAML)    databricks/ (job definitions)
.github/workflows/                       ci, image, terraform, promote, qe-nightly
```

- **Language and tooling:** Python 3.12; `./gradlew :apps:customer-churn-prediction:check` runs ruff, ruff format, mypy (strict on `src/`) and unit tests with ≥ 80% coverage. `./gradlew uvLock` after any dependency change.
- **Traceability:** module docstrings end with `Implements: T-0xx, FR-...`; tests carry `@pytest.mark.covers("FR-...")`; `needs_task("T-0xx")` lets the tester write ahead of the code.
- **Branching and review:** trunk-based, PRs only, CODEOWNERS review. Thresholds, the translator catalogue and gate values need a second (domain) approver.
- **Secrets:** Key Vault and managed or workload identity only; GitHub OIDC for CI; no keys in code, images or tfvars.
- **Engineering profile:** to be created from the mono-repo conventions (T-006).

---

## 10. Milestone Plan

Estimates are effort ranges in person-days (pd), based on similar tabular-ML platform builds. They are not measurements. Tasks that depend on unseen data or unsigned decisions carry a 1.3× uncertainty factor already included in the range.

**M0 - Foundations & decisions** · Goal: access, decisions and a working skeleton · Gate 0 ($69,666) · 45-70 pd · Depends on: none

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-001 | Read-only access and 3-month sample extracts for six sources | data | none | 8-15 | FR-DATA-01 | Samples land in a masked dev zone |
| T-002 | Six-source data audit and quality score | data | T-001 | 8-12 | §7.2, Gate 0 | Report with duplicates, missing %, freshness; score computed |
| T-003 | Label definition, horizon and lag sign-off; unit of prediction | business + AI | T-002 | 3-5 | BR-01, OD-1, G-02 | Signed decision record |
| T-004 | Offer economics and budget-cap decision | business | none | 2-4 | OD-5, OD-6 | Gate 0 kill check computed with confirmed values |
| T-005 | DPO decisions: residency, masking roles, protected attributes | business | none | 3-5 | OD-3, OD-9 | Decision record |
| T-006 | App scaffold: `pyproject.toml`, `build.gradle.kts`, package skeleton, README, uv lock | developer | none | 2-3 | ADR-1 | `./gradlew :apps:customer-churn-prediction:check` passes |
| T-007 | CI workflow: lint, typecheck, unit, leakage tests, image build, Trivy scan | devops | T-006 | 3-5 | p5 | Required checks block a failing PR |
| T-008 | Terraform foundation: state backend, dev network (hub/spoke, private DNS), Key Vault, ADLS, Log Analytics | devops | OD-10, OD-13 | 8-12 | p2, p3 | `terraform plan` clean; dev applied with approval |
| T-009 | Entra groups/roles (CS rep, marketing, DS, privileged) and GitHub OIDC | devops | T-008 | 3-5 | FR-SEC-02 | Role matrix applied in dev |
| T-010 | Decision log and gap-table owners | business | none | 1-2 | Section 4 | Every H gap has an owner and date |

**Exit criteria:** data-quality score ≥ 70%; save rate × margin per customer ≥ offer cost; OD-1, OD-3, OD-5, OD-6, OD-10 and OD-13 decided; CI green on the scaffold.
**Continue / stop rule:** stop if the Gate 0 kill switch fires (break-even save rate 15.9% not met, or data quality < 70%).

**M1 - Data & evaluation harness** · Goal: labelled point-in-time training data and a baseline · Gate 1 (first half) · 80-125 pd · Depends on: M0

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-011 | Batch ingestion to Bronze (CRM, billing, support, marketing) | data | T-001 | 12-20 | FR-DATA-01, p4 | Daily loads idempotent; history backfilled |
| T-012 | Event Hubs capture for usage and digital events | data | T-008 | 5-8 | INT-03/05, p1 | Events in Bronze with replay tested |
| T-013 | Source data contracts and landing checks | data | T-011 | 6-10 | FR-DATA-01 | TC-05 passes per source |
| T-014 | Silver: master customer record, address standardisation, merge log | data | T-011 | 10-15 | FR-DATA-02 | TC-02 passes |
| T-015 | Outlier and missing-value rules, versioned | data | T-014 | 4-6 | FR-DATA-03 | TC-03 passes |
| T-016 | Label builder | data / AI | T-003, T-014 | 5-8 | BR-01, FR-SCORE-06 | TC-01 passes on history |
| T-017 | Point-in-time Gold features, first 60-80 high-value features (algorithm §9) | data | T-014 | 15-25 | FR-DATA-04, p4 | Features carry event timestamps |
| T-018 | Feast definitions, offline store, PIT dataset retrieval | AI | T-017 | 6-10 | FR-DATA-04 | Training set reproducible from a dataset version |
| T-019 | Leakage test suite | AI / tester | T-018 | 4-6 | R-2, §7.2 | TC-04 in CI |
| T-020 | Temporal split, frozen holdout, MLflow dataset logging | AI | T-018 | 3-5 | ADR-6, G-02 | Holdout version logged |
| T-021 | Evaluation harness (PR-AUC, ROC-AUC, P/R at threshold, lift, Brier, ECE) | AI | T-020 | 5-8 | NFR-05 | Report JSON produced in CI on a fixture |
| T-022 | Logistic Regression baseline tracked in MLflow | AI | T-021 | 3-5 | Algorithm §7 | Baseline metrics recorded |

**Exit criteria:** baseline metrics on the frozen holdout; leakage suite green; one feature definition serves training retrieval.
**Continue / stop rule:** if the baseline ROC-AUC < 0.70, the feature set is reworked before M2 (algorithm §7: "the feature set needs work before model complexity").

**M2 - Model POC and latency spike** · Goal: prove model quality and the serving latency, the two riskiest technical assumptions · Gate 1 ($139,333) · 45-70 pd · Depends on: M1

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-023 | LightGBM with class weights and Optuna on PR-AUC | AI | T-021 | 6-10 | Algorithm §7, §10 | Best run registered |
| T-024 | XGBoost challenger | AI | T-021 | 3-5 | Algorithm §7 | Comparison report |
| T-025 | Calibration and reliability check | AI | T-023 | 3-5 | OD-14 | TC-09 passes |
| T-026 | TreeSHAP with residual, translator catalogue, driver allowlist | AI + business | T-023, T-005 | 6-10 | ADR-10, FR-EXPL-01/02, G-10 | TC-10, TC-12 pass |
| T-027 | Threshold study against offer economics; P/R feasibility report | AI + business | T-025, T-004 | 3-5 | G-14, OD-7 | Sponsors decide OD-7 |
| T-028 | Fairness audit and model card template | AI | T-023, T-005 | 4-6 | OD-9 | TC-40 report |
| T-029 | Feature expansion toward 240 and SHAP pruning | data / AI | T-017 | 10-15 | §7.2 | Feature set frozen for M3 |
| T-030 | Latency spike: predictor + transformer + Redis on dev AKS; load at 10% of peak, extrapolated | developer / devops | T-023, T-008 | 6-10 | ADR-2, ADR-3, NFR-01 | p95 measured; OD-12 decided |
| T-031 | Gate 1 review pack | business | all M2 | 1-2 | Gate 1 | Decision recorded |

**Exit criteria:** ROC-AUC ≥ 0.85 on the temporal holdout with calibrated scores and additive explanations; OD-7, OD-8, OD-9 and OD-12 decided; spike p95 < 350 ms at the test load (headroom for 500 ms).
**Continue / stop rule:** stop or pivot if ROC-AUC < 0.80 after two tuning sprints (Gate 1 kill switch). If spike p95 ≥ 350 ms, switch to precomputed-first (OD-12) before M3.

**M3 - Walking skeleton (serving, batch, publisher)** · Goal: every path end-to-end in dev · Gate 2 (first half) · 65-105 pd · Depends on: M2

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-032 | Dev AKS with KServe, ingress mTLS, on-demand and spot pools (Terraform) | devops | T-008 | 8-12 | p3, p6 | Cluster reproducible from code |
| T-033 | Redis + daily Feast materialisation | AI / data | T-018, T-032 | 5-8 | FR-MLOP-05 | TC-24 passes |
| T-034 | Scoring API OpenAPI contract agreed with the CRM team | developer | OD-11 | 3-5 | FR-SCORE-02, section 8 | Contract signed off |
| T-035 | Transformer: validation, features, bands, translation, audit event | developer | T-034, T-033 | 8-12 | p6 | TC-13, TC-14 pass |
| T-036 | Predictor (ADR-3) | developer / AI | T-026 | 5-8 | ADR-3 | TC-10 passes in the container |
| T-037 | Fallback chain steps 2-5, circuit breaker, timeouts | developer | T-035 | 5-8 | FR-SCORE-05, p11 | TC-16 passes |
| T-038 | Score store (Cosmos latest) + ADLS `scores` history | data / developer | T-008 | 4-6 | FR-EXPL-04, G-03 | TC-19 passes |
| T-039 | Threshold config in App Configuration | developer | T-008 | 3-5 | ADR-5, NFR-10 | Change visible ≤ 60 s |
| T-040 | APIM: OAuth2, rate limit, role check, audit policy | devops | T-009 | 5-8 | FR-SEC-02 | TC-29 passes in dev |
| T-041 | Batch scoring job at 1M customers | data / AI | T-033, T-038 | 6-10 | ADR-4, FR-SCORE-01 | Scores + exceptions report written |
| T-042 | Campaign list publisher | developer | T-039, T-041 | 5-8 | FR-SCORE-04 | TC-18 passes against a stub |
| T-043 | Local stack in `deploy/customer-churn-prediction/local` | devops | T-035 | 3-5 | ADR-9 | `docker compose up` runs the API locally |
| T-044 | Integration suite in `qe/itest/customer-churn-prediction` | tester | T-043 | 6-10 | Section 11 | Suite green in CI (nightly) |

**Exit criteria:** a CRM-shaped request returns a score with drivers in dev; the fallback returns a stale score when the predictor is down; batch writes 1M scores and the publisher delivers a list.
**Continue / stop rule:** if the CRM contract (T-034) is not agreed by mid-M3, run the pilot through an internal web view rather than the CRM, and escalate to the sponsor.

**M4 - Pilot** · Goal: real users, measured uplift, latency at peak · Gate 2 ($278,666) · 40-65 pd · Depends on: M3

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-045 | Staging environment: Front Door + WAF, private endpoints, App Gateway/APIM (Terraform) | devops | T-032 | 8-12 | p2, p3, NFR-07 | TC-32 passes |
| T-046 | KServe manifests, ArgoCD apps for dev and staging | devops | T-045 | 5-8 | ADR-7 | Sync from Git only |
| T-047 | CRM sidebar for the pilot team | business (CRM team) | T-034 | 5-10 | FR-SCORE-03, NFR-13 | Pilot reps see scores |
| T-048 | Shadow deployment and agreement measurement | devops / AI | T-046 | 3-5 | p5, p10 | TC-38 shadow report |
| T-049 | A/B pilot design and cohort | business | T-047 | 3-5 | Gate 2 | Cohorts and success metric fixed |
| T-050 | Load test 5,000 req/s, p95 < 500 ms | tester | T-046 | 5-8 | NFR-01/02 | TC-15 passes |
| T-051 | Security tests: role denial logged, no personal data in logs, TLS | tester | T-040 | 5-8 | FR-SEC-02, NFR-07 | TC-29, TC-32 pass |
| T-052 | Metrics, traces, SLO dashboard and alerts (p95, error rate) | devops | T-046 | 5-8 | FR-MON-04, p8 | TC-27 passes |
| T-053 | Usability session with pilot reps | business + tester | T-047 | 1-2 | NFR-13 | TC-37 result |
| T-054 | Gate 2 review (uplift significance, adoption) | business | all M4 | 2-3 | Gate 2 | Decision recorded |

**Exit criteria:** statistically significant conversion uplift in the pilot; rep adoption ≥ 50%; p95 < 500 ms at 5,000 req/s in staging; no high security findings.
**Continue / stop rule:** stop scale-up if there is no significant uplift or adoption < 50% (Gate 2 kill switch).

**M5 - Scale & hardening** · Goal: full volume, automated retraining, monitoring, DR, privacy · Gate 3 ($208,999) · 80-125 pd · Depends on: M4

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-055 | Batch at 18M on the spot pool, idempotent retries | data | T-041 | 6-10 | NFR-03 | TC-17 at full volume |
| T-056 | Weekly + drift-triggered Azure ML training pipeline | AI | T-023 | 8-12 | FR-MLOP-01/02 | TC-21, TC-22 pass |
| T-057 | Promotion gates and approval in the pipeline | AI / devops | T-056, OD-2 | 5-8 | FR-MLOP-03, BR-02 | TC-07, TC-08, TC-11 pass |
| T-058 | Canary rollout and rollback < 15 min, rehearsed | devops | T-046 | 5-8 | FR-MLOP-04 | TC-23 passes |
| T-059 | Drift monitoring (Evidently) and alerts | AI | T-055 | 5-8 | FR-MON-01 | TC-25 passes |
| T-060 | Realised-performance job with label lag | AI | T-055 | 4-6 | FR-MON-02/03, G-02 | TC-26 passes |
| T-061 | Feed freshness monitor and last-good-data flag | data | T-011 | 3-5 | FR-DATA-05 | TC-28 passes |
| T-062 | GDPR erasure workflow with receipts | data / developer | T-038 | 8-12 | FR-SEC-03 | TC-31 passes |
| T-063 | Purview lineage, masking policies, retention lifecycle rules | data / devops | T-008 | 5-8 | FR-SEC-01, NFR-08 | TC-30, TC-33 pass |
| T-064 | Prod + DR (South India): Cosmos multi-region, ADLS GRS, ACR geo-replica, Front Door failover | devops | T-045, OD-3 | 10-15 | NFR-04, p2, p11 | Prod applied with approval |
| T-065 | DR drill (RPO < 15 min, RTO < 1 h) | devops / tester | T-064 | 3-5 | NFR-04 | TC-34 report |
| T-066 | Dashboards: model monitoring, explainability by segment, global importance | AI / data | T-059 | 6-10 | FR-EXPL-03, FR-RPT-02 | TC-20, TC-41 pass |
| T-067 | Runbooks, on-call, alert routing | devops | T-052 | 3-5 | NFR-11 | Runbooks reviewed |
| T-068 | Fault-injection suite | tester | T-037 | 4-6 | p11 | TC-16 variants pass |
| T-069 | FinOps: budgets, tags, staging scale-to-zero, cost per 1,000 scores | devops | T-064 | 3-5 | NFR-12, p12 | TC-36 report |

**Exit criteria:** 18M scored in < 4 h; weekly retrain and gates run unattended; drift and degradation alerts proven by injection; DR drill passed; precision/recall gates met at the campaign threshold.
**Continue / stop rule:** stop if the cumulative cost overrun exceeds 30% of the released tranche (Gate 3 kill switch).

**M6 - Controlled go-live** · Goal: all reps, with rollback ready · 15-25 pd · Depends on: M5

| Task ID | Task | Owner role | Depends on | Estimate | Req / ADR / page | Done when |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-070 | Rollout by rep cohort with a kill switch to the stale-score mode | devops + business | M5 | 3-5 | ADR-2 | All target reps enabled |
| T-071 | Acceptance run of requirements §14 criteria | tester | M5 | 3-5 | §14 | Sign-off pack complete |
| T-072 | Hypercare (2 weeks) | all | T-070 | 8-15 | NFR-04, NFR-11 | No open Sev-1 |

**Exit criteria:** sign-off by the six owners in requirements §14.
**Continue / stop rule:** roll back to stale-score mode if error budget burn exceeds 50% in the first week.

**Summary**

| Milestone | Effort (pd) | Indicative calendar (ASSUMED team) | Gate |
| :--- | :-: | :-: | :--- |
| M0 Foundations & decisions | 45-70 | 3-4 weeks | Gate 0 |
| M1 Data & evaluation harness | 80-125 | 5-7 weeks | Gate 1 |
| M2 Model POC & latency spike | 45-70 | 3-4 weeks | Gate 1 |
| M3 Walking skeleton | 65-105 | 4-6 weeks | Gate 2 |
| M4 Pilot | 40-65 | 4-6 weeks (A/B duration bound) | Gate 2 |
| M5 Scale & hardening | 80-125 | 5-7 weeks | Gate 3 |
| M6 Controlled go-live | 15-25 | 2-3 weeks | n/a |
| **Total** | **370-585 task pd** (≈ 520-820 pd with 40% for reviews, coordination and rework) | **26-37 weeks** | |

Calendar basis: the strategy's 9-FTE team (**ASSUMPTION**), about 8 engineering FTE at a 0.65 focus factor ≈ 26 pd/week, with M1/M2 and M3/M4 partly overlapping. This is consistent with the strategy's 7-month build. **Critical path:** T-001 → T-011 → T-014 → T-017 → T-018 → T-023 → T-030 → T-035 → T-047 → T-050 → T-055/T-056 → T-070. The CRM team's work (T-034, T-047) is the main external dependency.

---

## 11. Test and Verification Strategy

| Test ID | Level | What it proves | Req IDs | Data / environment | Pass threshold | Gate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | Unit | Label rule incl. day-90 boundary | FR-SCORE-06, BR-01 | Fixtures | All cases | CI |
| TC-02 | Unit/property | One master record per identity; merge logged | FR-DATA-02 | Fixtures | All cases | CI |
| TC-03 | Unit | 6σ cap flagged; rule version recorded | FR-DATA-03 | Fixtures | All cases | CI |
| TC-04 | Leakage | No feature after as-of date; no single feature AUC ≥ 0.95 | FR-DATA-04, R-2 | Gold sample | Zero violations | CI + promotion |
| TC-05 | Contract | Each source batch matches its contract | FR-DATA-01 | Landing zone | Bad batch quarantined | CI + daily |
| TC-06 | Integration | Training, batch and online return the same vector for a customer/as-of | FR-DATA-04 | itest | Identical values | Nightly |
| TC-07 | Model eval | P/R at threshold and ROC-AUC on holdout | FR-MLOP-03, NFR-05, BR-02 | Holdout | 85% / 80% / 0.90 (or OD-7) | Promotion |
| TC-08 | Unit | Candidate with AUC 0.88 rejected; champion stays | FR-MLOP-03 AC1 | Report fixture | Rejected | CI |
| TC-09 | Model eval | Calibration | OD-14 | Holdout | ECE ≤ 0.02; Brier not worse | Promotion |
| TC-10 | Unit/property | 5 drivers + residual + base = margin | FR-EXPL-01 AC1 | Model fixture | Exact (1e-6) | CI |
| TC-11 | Unit | Promotion blocked without explainer | FR-EXPL-01 AC2 | Registry fixture | Blocked | CI |
| TC-12 | Unit | Every displayable driver has text; sensitive features never shown | FR-EXPL-02, G-10 | Catalogue | 100% coverage; zero sensitive | CI |
| TC-13 | Contract | Response schema and value ranges | FR-SCORE-02 | itest | OpenAPI valid | CI |
| TC-14 | Integration | 404 with error code and no score | FR-SCORE-03 AC2 | itest | Exact | Nightly |
| TC-15 | Performance | Latency at peak | FR-SCORE-03, NFR-01/02 | Staging, synthetic IDs | p95 < 500 ms at 5,000 req/s | Gate 2 |
| TC-16 | Fault injection | Predictor timeout, Redis down, Cosmos miss → chain steps 2-5 | FR-SCORE-05 | itest + staging | Never a hard error | Nightly + M5 |
| TC-17 | Batch | Full scoring or exceptions; > 40% missing flagged | FR-SCORE-01, NFR-03 | Staging (18M synthetic) | < 4 h; 100% accounted | Gate 3 |
| TC-18 | Integration | Ranked list above threshold; threshold change live ≤ 15 min, no redeploy | FR-SCORE-04, NFR-10 | itest + staging | Exact | Nightly |
| TC-19 | Integration | Explanation stored with each score (latest + history) | FR-EXPL-04 | itest | 100% | Nightly |
| TC-20 | Integration | Global importance artifact per model version | FR-EXPL-03 | MLflow | Present | Promotion |
| TC-21 | E2E | Weekly scheduled retrain completes | FR-MLOP-01 | Staging | Completes | M5 |
| TC-22 | Integration | Registry entry has metrics, data version, params | FR-MLOP-02 | MLflow | All present | Promotion |
| TC-23 | E2E | Rollback < 15 min with zero failed requests during switch | FR-MLOP-04, FR-MLOP-03 AC2 | Staging | < 15 min; 0 errors | M5 |
| TC-24 | Integration | Daily feature freshness in Redis | FR-MLOP-05 | Staging | Updated daily | Daily |
| TC-25 | E2E | Injected drift (PSI > 0.2) alerts within 5 min | FR-MON-01, NFR-11 | Staging | ≤ 5 min | M5 |
| TC-26 | Unit + E2E | Recall 0.82 → 0.78 alerts; no outcomes → "insufficient data" | FR-MON-02/03, NFR-06 | Fixtures + staging | Exact | M5 |
| TC-27 | Integration | Latency, error, QPS metrics exposed | FR-MON-04 | Staging | Present | M4 |
| TC-28 | E2E | Feed late > 4 h alerts; scores flagged last-good-data | FR-DATA-05 | Staging | Exact | M5 |
| TC-29 | Security | Non-CS role denied and logged; every request audited | FR-SEC-02 | Staging | 100% | Gate 2 |
| TC-30 | Security | Masking for non-privileged roles | FR-SEC-01, BR-04 | Staging | Masked | M5 |
| TC-31 | E2E | GDPR erasure across all stores within 30 days, with receipts | FR-SEC-03 | Staging | All stores | M5 |
| TC-32 | Security | TLS 1.2+, private endpoints only, CMK (policy + Checkov) | NFR-07 | IaC + staging | Zero high findings | CI + M4 |
| TC-33 | Compliance | Audit retention 1 year; data lifecycle rules per §7.1 | NFR-08 | Policies | Configured | M5 |
| TC-34 | Resilience | DR drill | NFR-04 | Prod/DR | RPO < 15 min, RTO < 1 h | M5 |
| TC-35 | Performance | 2× customers batch | NFR-09 | Staging (36M synthetic) | Within window with scale-out | M5 |
| TC-36 | Cost | Cost per 1,000 scores; run cost vs budget | NFR-12 | Cost export | Within OD-6 cap | M5 |
| TC-37 | Usability | Rep reads score and drivers in ≤ 10 s | NFR-13 | Pilot | ≥ 80% of reps | Gate 2 |
| TC-38 | Shadow / A-B | Shadow agreement; pilot conversion uplift | G-2 (goal), Gate 2 | Pilot | Significant uplift (p < 0.05) | Gate 2 |
| TC-39 | Guardrail | No write permission to CRM, billing or campaign execution; no transcript features; no direct mobile API | §3.2, INT-07 | IaC + Feast registry | Zero violations | CI |
| TC-40 | Fairness | Segment metrics | OD-9 | Holdout | Per OD-9 | Promotion |
| TC-41 | Dashboard | Explainability by segment (MVP); exec churn rate within 0.1 pp (Phase 2) | FR-RPT-02, FR-RPT-01 | Staging | Matches source | M5 / Phase 2 |

**Cadence:** unit, contract, leakage and guardrail tests run on every PR. Integration (`qe/itest`) runs nightly in CI with Docker. Performance, fault injection, DR and e2e run in staging before each gate and before each production promotion. Model evaluation and fairness run inside every training pipeline.

---

## 12. Environments, IaC, CI/CD and Release

- **Environments** (OD-10 default)

| Env | Purpose | Data | Scale | Deployed by | Approval |
| :--- | :--- | :--- | :--- | :--- | :--- |
| local | Developer loop | Synthetic | Compose | `docker compose up` | none |
| dev | Integration | Masked samples | Minimal, spot | ArgoCD auto-sync | none |
| staging | Pilot, load, DR rehearsal | Masked or pilot data per OD-3 | Prod-like, scale-to-zero out of hours | ArgoCD auto-sync | PR review |
| prod | Production | Real | Full, 3 zones | ArgoCD manual sync | CODEOWNERS + data-science approval |
| DR (South India) | Warm standby | Replicated | Scaled down | ArgoCD | Failover runbook |

- **IaC status:** nothing exists (**VERIFIED**). Needed per the infra pages: hub/spoke VNet and subnets (p3), Firewall, Bastion, NAT, private DNS and private endpoints, AKS with pools, ACR, Key Vault (CMK), ADLS, Event Hubs, Data Factory, Databricks, Azure ML, Redis, Cosmos DB, App Configuration, APIM, App Gateway/Front Door + WAF, Log Analytics/Monitor/Prometheus/Grafana, Purview, budgets. State lives in a locked Storage account per environment, with a drift check in the nightly Terraform plan.
- **CI/CD:** to create in `.github/workflows/` using the existing `setup-toolchain` action. `ci.yml` runs `./gradlew check`, leakage and guardrail tests on every PR. `image.yml` builds and scans the serving image (SHA tag). `terraform.yml` runs plan on PRs and apply on approval. `promote.yml` opens image-tag and model-alias PRs. `qe-nightly.yml` runs itest. Training runs in Azure ML, not in Actions. Actions only trigger and gate it.
- **Release and rollback:** a model release goes shadow → canary 10% → 100% (p5), with the registry alias `champion` and a KServe canary. Rollback means reverting the alias and the ArgoCD commit (rehearsed, TC-23). The serving kill switch forces stale-score mode via App Configuration. Data reprocessing reruns per load date, and every pipeline is idempotent per date.
- **Run readiness:** SLO dashboards (p95, error rate, availability error budget 21.6 min/month), the p8 alerts (p95 > 500 ms, error rate > 1%, PSI > 0.2, recall drop ≥ 3%, feed late > 4 h, batch > 4 h) routed to on-call, runbooks for rollback, failover, late feed and erasure, and a quarterly DR drill.

---

## 13. Non-Functional Plan

| NFR | Target (source) | How it is built | How it is measured | Milestone |
| :--- | :--- | :--- | :--- | :--- |
| Latency / throughput | p95 < 500 ms at 5,000 req/s (NFR-01/02) | Live path with 300 ms predictor timeout, Redis online store, HPA/KEDA, min 3 replicas, CPU pool | TC-15, Prometheus | M2 spike, M4 |
| Batch | 18M in < 4 h (NFR-03) | Spark on spot pool, partitioned by customer | TC-17 | M5 |
| Availability and DR | 99.95%, RPO < 15 min, RTO < 1 h (NFR-04, design §12) | 3 zones, PDBs, fallback chain, active-passive DR | SLO burn, TC-34 | M5 |
| Security and access | RBAC, every request logged (FR-SEC-02) | Entra roles, APIM policy, audit events | TC-29 | M3-M4 |
| Privacy | Masking, erasure in 30 days (FR-SEC-01/03) | Masking policies, erasure workflow, pseudonymised IDs in logs | TC-30, TC-31 | M5 |
| Encryption | TLS 1.2+, AES-256 (NFR-07) | Front Door/APIM TLS policy, mTLS in mesh, CMK | TC-32 | M4 |
| Audit and retention | Audit 1 year; §7.1 retention (NFR-08) | Log Analytics + archive, lifecycle rules | TC-33 | M5 |
| Observability | Alerts within 5 min (NFR-11) | Azure Monitor alerts on metrics and job outputs | TC-25, TC-26 | M5 |
| Scalability | 2× customers (NFR-09) | Spark scale-out; Redis shard plan | TC-35 | M5 |
| Maintainability | Threshold live < 15 min (NFR-10) | App Configuration (ADR-5) | TC-18 | M3 |
| Cost | ≤ USD 600K/year (NFR-12, OD-6) | Spot, scale-to-zero staging, reserved capacity after go-live, budgets | TC-36, Cost Management | M0, M5 |
| Idempotency and retries | Every external call and job | Idempotency key per score date; exponential backoff with jitter; quarantine for bad batches | TC-16, TC-05 | M3 |
| Compliance mapping | GDPR, ISO 27001, SOC 2 (NFR-08) | Control matrix mapping each control to a test ID | Audit pack | M6 |

---

## 14. Risks and Kill-Switches

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Owner | Retired at |
| :--- | :--- | :-: | :-: | :--- | :--- | :--- | :--- |
| RK-1 | Offer economics fail (save rate, offer cost, margin) | Med | High | Gate 0 values below break-even | Confirm at Gate 0; cost-based threshold | Marketing + Finance | M0 / M4 |
| RK-2 | P/R targets not jointly reachable | Med | High | Threshold study (T-027) | OD-7 agreed pair | Head of Data Science | M2 |
| RK-3 | Live scoring misses p95 < 500 ms at 5,000 req/s | Med | High | Spike p95 ≥ 350 ms | Precomputed-first fallback (OD-12) | Architect | M2 / M4 |
| RK-4 | Feature leakage inflates metrics | Med | High | Single-feature AUC ≥ 0.95; holdout gap | Leakage suite, temporal split | ML lead | M1 |
| RK-5 | Residency decision blocks production data | Med | High | OD-3 not decided by end of M0 | Masked data in dev/staging; region parameterised | DPO | M0 / M5 |
| RK-6 | Source access or quality slips | Med | High | T-001 late; quality < 70% | Start access in week 1; sample-first audit | Data lead | M0 |
| RK-7 | CRM team capacity for sidebar | Med | Med | Contract not agreed mid-M3 | Internal web view for pilot | Product owner | M4 |
| RK-8 | Drift lowers accuracy after go-live | High | High | PSI > 0.2; realised drop ≥ 3% | Weekly + drift retraining | ML lead | M5+ |
| RK-9 | Audit logging cost at peak | Med | Med | Load-test log volume | Basic logs + archive tier | FinOps | M4 |
| RK-10 | Year-1 spend over cap | High | Med | OD-6 says cap includes build | Phase build; spot; staging scale-to-zero | Sponsor | M0 |

**Kill / pivot rules (from the strategy gates)**
- **RK-1:** if save rate × margin per customer < offer cost (break-even save rate 15.9%) at Gate 0, or for two consecutive months after go-live, stop. Evidence: Finance-confirmed values. Owner: steering committee. Fallback: keep rules-based targeting.
- **RK-2 / model quality:** if ROC-AUC < 0.80 after two tuning sprints (Gate 1), stop. Owner: Head of Data Science. Fallback: improve features or narrow scope to a segment.
- **RK-3:** if p95 ≥ 500 ms at 5,000 req/s in staging after the precomputed-first switch, stop the CRM rollout. Owner: architect. Fallback: CRM shows the nightly score with timestamp only.
- **Adoption (Gate 2):** if there is no significant uplift or rep adoption < 50%, do not scale. Owner: steering committee.
- **Cost (Gate 3):** if the cumulative overrun exceeds 30% of the released tranche, stop and re-plan.

---

## 15. Definition of Done and Hand-off

**Definition of done (task):** code reviewed; unit tests passing in CI; `Implements:` and `covers` markers present; telemetry with no personal data or secrets; docs or runbook updated; traceability row updated; verified by a run.
**Definition of done (milestone):** exit criteria measured and recorded; gate decision logged by its owner; open gaps re-dated.

| Role | Starts with | Reads first | Deliverable | Done when |
| :--- | :--- | :--- | :--- | :--- |
| developer | T-006 scaffold, then T-034/T-035 | This plan §5, §8, §9; design §6; diagram p6, p11 | `apps/customer-churn-prediction` package, serving image, OpenAPI | `./gradlew :apps:customer-churn-prediction:check` green; TC-10/13/14/16 pass |
| tester | Test skeletons for TC-01..TC-14 with `needs_task` | Requirements §5-6 (ACs); this plan §11 | `qe/itest`, `qe/e2e`, `qe/nft` suites for the app | Every Must FR has a passing test; waivers file lists the rest with owners |
| devops-engineer | T-007 CI, T-008 Terraform foundation | Design §9, §12; diagram p2, p3, p5, p11, p12; this plan §12 | `.github/workflows`, `deploy/customer-churn-prediction/` (Terraform, KServe, ArgoCD, local) | `terraform plan` clean per env; ArgoCD syncs; DR drill passed |
| data / AI | T-001/T-002, then T-011..T-023 | Algorithm report §5, §7, §9-11; requirements §7 | Pipelines, features, models, evaluation reports, model card | Gate 1 met; holdout and dataset versions logged |
| business owners | T-003, T-004, T-005, OD list | Strategy Gates 0-3; this plan §4-5 | Decisions OD-1..OD-14, pilot design, sign-off | Each OD decided by its milestone |

---

## 16. Backlog

| Item | Reason deferred | Trigger to revisit |
| :--- | :--- | :--- |
| Executive KPI dashboard + Synapse marts (FR-RPT-01) | Phase 2 in requirements §3.3; CLV and acquisition-cost sources missing (G-05) | Finance data source agreed |
| Campaign-effectiveness feedback loop | Phase 2 | After the M4 pilot |
| Call-transcript features | Phase 2; DPO approval needed (Q-5) | OD-4 approved |
| Multi-country rollout | Phase 3 | OD-3 extended to more countries |
| Survival / uplift models | Algorithm §6 add-on | After 6 months in production |
| Offer optimisation | Algorithm §3 "later" | Offer economics stable |

---

## Appendix A. Diagram Inventory (full)

Saved script output: [`design/diagram-inventory.md`](design/diagram-inventory.md) (generated 2026-12-20 with `scripts/drawio_inventory.py`, **VERIFIED**).

## Appendix B. Assumptions Register

| ID | Assumption | Source | Impact if wrong | Confirm by |
| :--- | :--- | :--- | :--- | :--- |
| A-1..A-7 | As listed in requirements §11 | Requirements | See requirements | Product owner, M0 |
| A-P1 | Build team = strategy's 9-FTE mix for 7 months | Strategy 3A | Calendar estimates change | Sponsor, M0 |
| A-P2 | Central India supports 3 availability zones for AKS, Redis and Event Hubs | Plan default (OD-13) | Zone plan changes | Architect, M0 |
| A-P3 | Some source systems are on-premises (hence ExpressRoute on p2) | Design §9 | ExpressRoute not needed | Infra owner, M0 |
| A-P4 | CRM team can build the sidebar in the pilot window | Requirements A-2 | Pilot delayed (RK-7) | CRM owner, M3 |
| A-P5 | Synthetic data at 18M/36M customers is representative enough for batch and load tests | Plan | Late performance surprises | Data lead, M5 |
| A-P6 | KServe supports the custom predictor and transformer on the chosen AKS version | ADR-3 | Serving redesign | DevOps, M2 spike |

---

## Plan quality checklist (tick before reporting)

- [x] Every requirement has a row in section 3 and at least one test ID
- [x] Every diagram component is traced to a requirement or flagged
- [x] Gap table quotes both sides of each conflict, with severity and owner
- [x] Out-of-scope rules appear as enforceable guardrails and have tests (TC-39)
- [x] Each milestone has measurable exit criteria and a continue/stop rule
- [x] Riskiest assumptions are tested in the earliest milestones (data access and economics in M0; model quality and latency in M2)
- [x] Estimates are ranges with a basis; calendar figures are tied to the ASSUMED strategy team
- [x] Placeholders and unknown numbers are marked ASSUMPTION/TBD with an owner
- [x] Verified vs inferred vs assumed statements are labelled honestly
- [x] Hand-off table is complete; no commits, pushes or issue creation without being asked
