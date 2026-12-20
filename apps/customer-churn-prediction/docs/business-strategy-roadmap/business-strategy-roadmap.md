# Enterprise AI Strategy, Feasibility & Risk-Adjusted Business Roadmap: Telecom Customer Churn Prediction

> **Industry / Domain**: Telecommunications
> **Initiative**: Daily 90-day churn scoring for 18M customers, explained and served to the CRM
> **Target Audience**: Chief AI Officer, CFO, Investment Committee, Executive Sponsor
> **Inputs**: `../customer-churn-prediction-requirements.md`, `../algorithm-recommendation.md`, `requirements-financial-parameters.md`
> **Model**: `financial-model-input.json` → `financial-model-output.md` (regenerate with `scripts/financial_model.py` in the `ai-business-strategy-roadmap` skill)
> **Date**: 2026-12-19 | **Currency**: USD

> ### ⚠ Indicative, not for funding approval
> The cost side is well grounded in the requirements. The **benefit side rests on five ASSUMED business parameters** (ARPU, margin, attribution, offer cost, save rate), so it is not decision-grade. The headline return is very large, and **it flips to a loss if any of three of those assumptions is moderately wrong** (see 3D). Confirm them at Gate 0 before releasing more capital.

---

## STEP 0: Requirements Readiness & Parameter Intake

**Readiness status**: Indicative, not for funding approval. ASSUMED P0/P1 parameters: data-residency (LOC-04), ARPU, margin, attribution, offer cost, save rate, compute sizing.
**Requirements document updated**: parameters written to `requirements-financial-parameters.md`. The requirements document itself is unchanged, as you chose.

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| LOC-01 | Cloud provider | Azure | GIVEN | Requirements §10 | High |
| LOC-02 | Region (primary / DR) | Central India / South India | GIVEN | User answer | High |
| LOC-03 | LLM provider & model | None (LightGBM + SHAP); LLM price fields set to 0 intentionally | DERIVED | Algorithm report | High |
| LOC-04 | Data residency | Not stated; Q-1 open; GDPR applies | ASSUMED | Requirements Q-1 | Low |
| LOC-05 | Engineering location | India, 100% offshore | GIVEN | User answer | High |
| NFR-01 | Volume | 18M customers scored monthly, +5%/yr, peak 5,000 req/s | GIVEN / ASSUMED growth | Requirements NFR-02/09 | Medium |
| NFR-03/04 | Data | ~900M records/month (~175 GB), 10 TB history | GIVEN / DERIVED | Requirements §7.2 | Medium |
| NFR-07 | Retention | 60 months | GIVEN | Requirements §7.1 | Medium |
| NFR-08/09 | Latency / SLA / DR | p95 < 500 ms, 99.95%, prod + staging | GIVEN | Requirements NFR-01/04 | High |
| INF-01 | Compute base | USD 6,000/month before multipliers | ASSUMED | Sizing estimate | Low |
| BIZ-02 | Churn baseline / target | 18% → < 14% of 18M | GIVEN | Requirements G-1 | High |
| BIZ-05 | ARPU | USD 45/month | ASSUMED | User chose default | **Low** |
| BIZ-05 | Contribution margin | 35% | ASSUMED | My default | **Low** |
| BIZ-05 | Attribution to this model | 25% of churn reduction | ASSUMED | My default | **Low** |
| BIZ-04 | Offer cost | USD 30/offer | ASSUMED | User chose default | **Low** |
| BIZ-03 | Offer save rate | 25% | ASSUMED | User chose default | **Low** |
| BIZ-07 | Budget ceiling | USD 600K/yr | GIVEN | Requirements NFR-12 | High |
| BIZ-07 | Hurdle rate | 10% | ASSUMED | Rate card | Medium |

---

## STEP 1: Executive Stakeholder Decision Card & Business Alignment

### Executive Decision Card

| Metric / Decision Point | Value / Recommendation | Strategic Rationale |
| :--- | :--- | :--- |
| **Funding Recommendation** | **APPROVE GATE 0 ONLY ($69,666).** Release Gate 1 only after offer economics are confirmed | Cost is small, but the return depends on retention-offer economics that are unconfirmed |
| **Total 12-Month Investment (TCO)** | `$696,664` | Capex $478,935 + Year-1 opex $217,729 |
| **Expected 12-Month Benefits** | `$2,587,500` | Net retained margin after offer cost, ramping from month 8 |
| **Unadjusted ROI (12 months)** | `271%` | (Benefits − TCO) / TCO |
| **Probability of Success ($P_s$)** | `73%` | Weighted feasibility 7.3 / 10 |
| **Risk-Adjusted ROI (r-ROI, 12 months)** | **`171%`** | (Benefits × $P_s$ − TCO) / TCO |
| **Expected Monetary Value (EMV, 12 months)** | **`$1,250,998`** | $P_s$ × net benefit − (1 − $P_s$) × Capex |
| **Payback Period** | `Month 10` | Cumulative-cash break-even |
| **Time-to-First-Value** | `Month 8` | Go-live assumption; pilot cohort earlier |
| **36-month NPV @ 10%** | `$21.5M` | Use as relative guidance only (see warning above) |

> **Budget check:** Year-1 TCO of **$696,664 exceeds the USD 600,000 annual AI budget (NFR-12) by $96,664 (16%)**, because Year 1 includes the one-time build. Years 2 and 3 run at about **$406K/year**, within budget. Decide whether the cap applies to run cost only, or phase part of the build into a later period.

### Strategic Alignment
1. **Customer centricity**: replaces after-the-fact intervention with early, explained risk scores at every customer touchpoint (CRM sidebar).
2. **Operational excellence**: targets scarce retention spend at the customers most likely to leave, so offers are not wasted on stable customers.
3. **Revenue protection**: advances the board goal of churn below 14%, which means about 720,000 fewer lost customers a year at full effect.

### Current vs. Desired Future State
* **Current**: manual SQL reports and rules ("no login for 30 days"). They produce many false positives, miss hidden patterns, and act after the decision to leave.
* **Desired**: nightly explained scores for 18M customers, real-time scores in the CRM in under 500 ms, ranked daily target lists for Marketing, weekly retraining and drift monitoring.

---

## STEP 2: Opportunity & Multi-Factor Feasibility Scoring

### Why Now & Why This?
* **High operational friction**: 18% annual churn (about 3.2M customers a year) against late, rule-based detection.
* **Market dynamics**: telecom markets are saturated, so retention is cheaper than acquisition (acquisition cost target −15%).
* **Readiness**: five years of labelled outcomes, 240 features, and a proven algorithm family (GBDT + SHAP) that runs on CPU.

### Multi-Factor Feasibility Assessment

| Feasibility Pillar | Score (1–10) | Evaluation & Key Drivers |
| :--- | :---: | :--- |
| **Technical Feasibility** (30%) | `8 / 10` | Standard tabular ML on proven tooling. Stretch points are p95 < 500 ms at 5,000 req/s and precision ≥ 85% with recall ≥ 80% |
| **Data Feasibility** (30%) | `7 / 10` | Deep history and labels, but six source systems, ~8% missing, duplicates, and leakage risk need a pipeline |
| **Operational Feasibility** (20%) | `7 / 10` | CRM sidebar fits existing workflow. Marketing must own offers and thresholds |
| **Regulatory & Compliance** (20%) | `7 / 10` | Standard GDPR/ISO/SOC 2 managed risk. Residency (Q-1) and transcript use (Q-5) open |
| **Weighted Overall Feasibility** | **`7.3 / 10`** | **Probability of Success ($P_s$): `73%`** |

### Value vs. Feasibility Matrix Positioning
* **Categorization**: **High Value / Medium-High Feasibility (Priority 1, conditional)**.
* **Rationale**: low cost relative to the revenue at stake, with mature technology. The condition is the economics of the retention offer, which the AI does not control.

---

## STEP 3: Financial Scoping, Risk-Adjusted Metrics & Funding Gates

### Operational Boundaries
* **In-Scope**:
  1. Daily batch scoring of all active customers with a 90-day churn probability.
  2. Real-time score and top-5 SHAP drivers to the CRM (< 500 ms).
  3. Daily ranked high-risk list to the marketing platform.
  4. Feature store, registry, drift and performance monitoring, weekly retraining.
* **Out-of-Scope (Phase 1)**:
  1. Design and execution of retention offers (Marketing-owned; their cost is netted from benefits, not in TCO).
  2. Call-transcript speech-to-text and multi-country rollout.

### Detailed 12-Month Financial Model & Risk-Adjusted Return

```
Baseline ROI:           (Benefits - TCO) / TCO
Risk-adjusted benefits: Benefits x Ps
r-ROI:                  (Benefits x Ps - TCO) / TCO
EMV:                    Ps x (Benefits - TCO) - (1 - Ps) x Capex
```

| Financial Category | Baseline | Risk-Adjusted | Notes |
| :--- | :---: | :---: | :--- |
| **Capex** | `$478,935` | `$478,935` | Build team, contingency, GDPR uplift, change management |
| **Year-1 Opex** | `$217,729` | `$217,729` | Run costs begin during build at a reduced rate |
| **12-Month TCO** | **`$696,664`** | **`$696,664`** | Capex + Year-1 opex |
| **12-Month Benefits** | `$2,587,500` | `$1,888,875` | Base × $P_s$ (73%) |
| **Net Value** | `$1,890,836` | `$1,192,211` | Benefits − TCO |
| **ROI / r-ROI** | **`271%`** | **`171%`** | |
| **EMV** | n/a | **`$1,250,998`** | |
| **Payback** | `Month 10` | n/a | Cumulative cash |

### 3A. Capex Build-Up (location-sensitive)

Engineering location: India (100%) · Contingency 15% · GDPR uplift 5% · Source: planning rate card, **ASSUMED**.

| Role | FTE | Months | Monthly Rate | Cost |
| :--- | :---: | :---: | :---: | :---: |
| Architect | 0.5 | 7 | $7,425 | $25,988 |
| ML engineer | 2 | 7 | $6,325 | $88,550 |
| Data engineer | 3 | 7 | $5,500 | $115,500 |
| Backend engineer | 1 | 7 | $5,225 | $36,575 |
| DevOps engineer | 1 | 7 | $5,500 | $38,500 |
| QA engineer | 1 | 6 | $4,125 | $24,750 |
| Product manager | 0.5 | 7 | $5,500 | $19,250 |
| Subtotal | | | | $349,113 |
| Contingency + GDPR uplift (20%) | | | | $69,822 |
| Change management & training | | | | $60,000 |
| **Total Capex** | | | | **$478,935** |

### 3B. Opex Build-Up

Cloud: Azure Central India (DR South India) · No LLM · SLA multiplier 1.8 (99.95%) · Environments: prod + staging (1.35).

| Cost Line | Driver | Year 1 | Year 2 | Year 3 |
| :--- | :--- | :---: | :---: | :---: |
| LLM inference | None | $0 | $0 | $0 |
| Storage (ADLS, relational) | ~20 TB at full retention | $3,769 | $4,444 | $5,208 |
| Feature store (online) | ~36 GB Redis-class | $59 | $70 | $82 |
| App compute (AKS, batch, training) | $6,000 base × 1.8 × 1.35; 20% before go-live | $93,312 | $174,960 | $174,960 |
| Network egress / DR replication | 500 GB/month | $302 | $567 | $567 |
| Observability, security, support | 23% of infra | $22,412 | $41,409 | $41,588 |
| Run team (MLOps / support) | 2.25 FTE × $5,500, from go-live | $61,875 | $148,500 | $148,500 |
| Licences & tools | | $36,000 | $36,000 | $36,000 |
| **Total Opex** | | **$217,729** | **$405,950** | **$406,904** |

### 3C. Benefits Build-Up

Benefit is **net retained margin after offer cost**. No labor-saving or error-reduction benefit is claimed. Soft benefits (−15% acquisition cost, +10% CLV, better CSAT) are excluded from the totals.

| Step | Calculation | Value |
| :--- | :--- | :---: |
| Fewer churners at target | 18M × (18% − 14%) | 720,000 / yr |
| Attributable to this model (ASSUMED) | × 25% | 180,000 retained / yr |
| Gross retained margin (ASSUMED) | 180,000 × $45 × 12 × 35% | $34,020,000 |
| Retention offers required (ASSUMED) | 180,000 ÷ 25% save rate = 720,000 offers × $30 | −$21,600,000 |
| **Net benefit at full ramp** | | **$12,420,000 / yr** |

| Year | Benefit (ramp from month 8, 6 months to full) |
| :--- | :---: |
| Year 1 | $2,587,500 |
| Year 2 | $12,420,000 |
| Year 3 | $12,420,000 |

### 3D. Returns by Window, Unit Economics & Scenarios

| Window | TCO | Benefits | Net | ROI | r-ROI | EMV |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 12 months | $696,664 | $2,587,500 | $1,890,836 | 271% | 171% | $1,250,998 |
| 24 months | $1,102,614 | $15,007,500 | $13,904,886 | 1,261% | 894% | $10,021,254 |
| 36 months | $1,509,518 | $27,427,500 | $25,917,982 | 1,717% | 1,226% | $18,790,814 |

* **Cumulative-cash payback**: month 10 · **NPV @ 10%**: $21.5M · **IRR**: 1,363% (not meaningful at this scale; use payback and NPV).
* **Unit economics**:
  * AI run cost per customer scored: **$0.0017**. Annual run cost per retained customer at steady state: about **$2.26** ($406K ÷ 180K).
  * Offer economics dominate: cost per saved customer **$120** ($30 ÷ 25%) against margin per saved customer **$189** → **$69 net per save**.
  * There is no manual cost per transaction to compare, because this initiative does not automate a task.
* **Break-evens (all else at base)**: save rate **15.9%** ($30 ÷ $189) · ARPU **$28.57** · offer cost **$47.25**. Below these the offer program loses money, regardless of AI cost.

| Scenario | $P_s$ | Benefits | Cost | 36M NPV | Payback |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Conservative | 58% | −20% | +15% | $16.7M | Month 10 |
| Base | 73% | | | $21.5M | Month 10 |
| Aggressive | 83% | +20% | | $26.1M | Month 9 |

**Sensitivity, one driver at a time (36-month NPV, base $21.5M).** The first rows are the model's ±20% tests. The rest are the ASSUMED business parameters.

| Driver | Case | NPV |
| :--- | :--- | :---: |
| Volume | −20% / +20% | $21.5M / $21.5M (no effect: no volume-priced cost or benefit) |
| Costs | +20% / −20% | $21.2M / $21.8M |
| Benefits | −20% / +20% | $16.9M / $26.1M |
| App compute base | $12,000 / $3,000 | $21.0M / $21.7M |
| Attribution to this model | 10% / 5% | $7.8M / $3.2M |
| ARPU | $70 / **$25** | $56.3M / **−$6.3M** |
| Contribution margin | **20%** | **−$5.3M** |
| Save rate | **15%** | **−$5.0M** |
| Offer cost | **$60** | **−$18.2M** |

> **Reading the table:** AI cost barely moves the answer. A 20% cost change shifts NPV by about $0.3M, while a plausible miss on ARPU, margin, save rate or offer cost makes the program lose money. The investment case is really a **retention-offer unit-economics case**. Benefits can fall about **92%** before 36-month r-ROI reaches zero, which is why the AI cost itself is low risk even though the offer program is not.

### 3E. Location Sensitivity

| Variant | Capex | 36M Opex | 36M NPV |
| :--- | :---: | :---: | :---: |
| **Base**: engineering India, Azure Central India | $478,935 | $1,030,583 | $21.50M |
| Engineering India, Azure West Europe (residency option) | $478,935 | $1,031,466 | $21.50M |
| Engineering 70% India / 30% US, Central India | $753,147 | $1,265,483 | $21.03M |
| Engineering EU, Azure West Europe | $1,126,380 | $1,586,091 | $20.39M |
| Engineering US, Azure East US | $1,392,975 | $1,812,701 | $19.93M |
| Compute base $12,000 (heavier sizing) | $478,935 | $1,575,759 | $21.04M |
| Compute base $3,000 (lighter sizing) | $478,935 | $757,996 | $21.73M |
| LLM API vs self-hosted | n/a (no LLM in design) | | |

Engineering location changes the 12-month investment from $0.7M (India) to $1.7M (US). It matters for the **USD 600K budget** but not for the investment decision. Hosting in West Europe instead of India adds almost nothing under this rate card.

### Stage-Gate Capital Release Schedule (of 12-month TCO, $696,664)

| Gate | Phase | % | Amount | Milestone & Kill-Switch |
| :--- | :--- | :---: | :---: | :--- |
| **Gate 0** | **Discovery & Data Audit** | 10% | **$69,666** | **Milestone**: label definition and leakage review signed off; six-source data audit; **offer cost, save rate, ARPU and margin confirmed with Marketing and Finance (Q-2)**; budget cap interpretation agreed.<br>**Kill switch**: save rate × margin per customer < offer cost (break-even save rate 15.9%), or data quality score < 70%. |
| **Gate 1** | **Seed / POC** | 20% | $139,333 | **Milestone**: baseline and LightGBM on a temporal holdout, ROC-AUC ≥ 0.85 with a calibrated, explainable score.<br>**Kill switch**: ROC-AUC < 0.80 after two tuning sprints. |
| **Gate 2** | **Pilot & Integration** | 40% | $278,666 | **Milestone**: CRM sidebar live for a pilot team, A/B test shows significant conversion uplift, p95 < 500 ms.<br>**Kill switch**: no statistically significant uplift, or rep adoption < 50%. |
| **Gate 3** | **Scale** | 30% | $208,999 | **Milestone**: full 18M daily scoring in under 4 h, weekly retraining, monitoring live, precision/recall gates met at the campaign threshold.<br>**Kill switch**: cost overrun > 30%. |

---

## STEP 4: Comprehensive AI Risk Profile & Mitigation Plan

| Risk Category | Risk Event | Impact | Probability | Mitigation | Residual |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Financial / Business** | Offer economics fail (low save rate, high offer cost, low margin) | High | **Medium** | Confirm at Gate 0, cost-based threshold, offer A/B tests, tier offers by customer value | Medium |
| **Technical & Model** | Concept or data drift; precision ≥ 85% and recall ≥ 80% not jointly reachable | High | Medium | Drift monitoring, weekly retraining, early baseline, agree adjusted targets | Medium |
| **Data & Governance** | Feature leakage inflates test metrics | High | Medium | Point-in-time features, temporal splits, leakage tests, pre-promotion review | Low |
| **Compliance** | GDPR / residency breach; transcripts used without approval | High | Low | Masking, RBAC, audit logs, deletion in 30 days, DPO decisions on Q-1 and Q-5 | Low |
| **Operational & Adoption** | Reps ignore scores; Marketing does not act on lists | Medium | Medium | Business-language drivers, training, KPI ownership in Marketing | Low |
| **Operational** | Late source feeds or API latency spikes at peak | Medium | Medium | Freshness alerts, stale-score fallback, autoscaling, load tests at 5,000 req/s | Low |
| **Financial** | Year-1 spend exceeds the USD 600K cap | Medium | **High** | Clarify cap scope, phase the build, CPU-first design, cost monitoring | Medium |
| **Ethics** | Biased treatment across customer segments | Medium | Low | Fairness audit by segment, model card | Low |

---

## STEP 5: End-to-End Phased AI Project Roadmap

| Workstream | Phase 1: Foundation (0–3M) | Phase 2: Pilot (3–6M) | Phase 3: Scale (6–12M) | Phase 4: Transform (12+M) |
| :--- | :--- | :--- | :--- | :--- |
| **Data & Infrastructure** | Gate 0 data audit, six-source ingestion, label build | Feast offline/online stores, point-in-time features | Daily 18M batch within 4 h, DR in South India | Multi-country data, transcript features |
| **Model Development** | Logistic Regression baseline, leakage tests | LightGBM + XGBoost, SHAP, calibration, temporal CV | Weekly retraining, promotion gates, rollback | Survival models, uplift modelling, new products |
| **Integration & STP** | CRM and marketing API contracts | KServe API, CRM sidebar for pilot team | Real-time scoring for all reps, daily target lists | Closed-loop campaign feedback |
| **Change Management** | Sponsor alignment, KPI baselines | Pilot team training, A/B test design | Enterprise rollout, enablement | Retention-culture and AI literacy |
| **Value Realization** | Gate 0 audit incl. offer economics | Gate 1/2 audit, uplift measured | Gate 3, benefits vs. model | Annual r-ROI audit |

---

## STEP 6: Govern, Measure & Adapt

### KPIs

| Area | KPI | Target |
| :--- | :--- | :--- |
| **Financial / Business** | Annual churn rate | 18% → < 14% |
| | Campaign conversion | +25% |
| | Net margin per retained customer after offers | > $0 and tracked monthly |
| | Cost per saved customer | ≤ $120 (base) |
| | Annual AI spend | ≤ USD 600K (see budget check) |
| **Operational** | Daily batch completion | 18M scored within 4 h |
| | Scores shown with drivers | 100% |
| **AI Performance** | Precision / recall / ROC-AUC | ≥ 85% / ≥ 80% / ≥ 0.90 at campaign threshold |
| | p95 latency | < 500 ms at 5,000 req/s |
| | Degradation between retrains | < 3% |
| **Adoption** | Rep daily use of the CRM sidebar | ≥ 85% of target reps within 60 days of pilot |

### Governance
1. **Executive Steering Committee** (monthly): CAO, CFO, Marketing, Customer Success. Reviews r-ROI and approves gate releases.
2. **Cross-functional squad** (weekly): product owner, ML and data engineers, Marketing analyst, DPO delegate.
3. **Model risk and compliance review** (bi-weekly during pilot, then monthly): drift, fairness, access logs, promotion approvals (Q-4).

### Kill-Switch Triggers
* Save rate × margin per customer below offer cost for two consecutive months.
* ROC-AUC < 0.80 after two tuning sprints at Gate 1.
* No statistically significant campaign uplift at Gate 2.
* Cumulative cost overrun above 30% of the released tranche.
* Realized precision or recall down 3% or more between retrain cycles with no recovery after one retrain.
* Unresolved GDPR finding on residency or transcript use.

---

## Assumptions & Caveats

* The rate card is a **planning default**, not a quote. Replace it with your HR and Azure figures.
* Compute sizing, build team size and duration are my estimates (see `requirements-financial-parameters.md`).
* The model treats one customer scored per month as one "transaction". It has no volume-priced cost, so volume sensitivity is zero by construction.
* Benefit counts only the first 12 months of margin per retained customer and excludes lifetime value, so it is conservative on that axis. It is generous on attribution and ARPU assumptions, which is why the report is marked Indicative.
* Offer spend is netted from benefits. It is not part of the AI TCO or the USD 600K AI budget.
