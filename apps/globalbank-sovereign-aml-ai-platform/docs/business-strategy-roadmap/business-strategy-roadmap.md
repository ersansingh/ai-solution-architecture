# Enterprise AI Strategy, Feasibility & Risk-Adjusted Business Roadmap: GlobalBank Sovereign Multi-Region AI Platform

> **Industry / Domain**: Financial Services (retail and wealth banking; AML/KYC and regulatory compliance)
> **Problem Statement Ref**: GlobalBank Sovereign Multi-Region AI Platform (AML investigation agents, compliance and wealth RAG, resilient regional AI gateway). Requirements: `apps/globalbank-sovereign-aml-ai-platform/docs/globalbank-sovereign-aml-ai-platform-requirements.md` v0.1. Algorithm choice: `apps/globalbank-sovereign-aml-ai-platform/docs/algorithm-recommendation.md`.
> **Target Audience**: CTO, Head of Global Compliance, CFO, Model Risk Management, Investment Committee
> **Date**: 2026-12-20 · **Currency**: USD · **Horizon**: 36 months · **Discount rate**: 10%
> **Companion files** (same folder): `financial-model-input.json` (every figure regenerates from it), `financial-model-output.md` (script output), `requirements-financial-parameters.md` (parameter register).

> **STATUS: INDICATIVE. NOT FOR FUNDING APPROVAL.** Several cost drivers are ASSUMED (RAG usage, run team, platform footprint, document volumes, the share of engineering onshore). The benefit case rests on one unproven target (a 65% time reduction per case). Section 3H quantifies this, and section 0 lists what would make the report decision-grade.

---

## STEP 0: Requirements Readiness & Parameter Intake

> **Readiness status**: **Indicative.** Location and provider parameters (LOC-01 to LOC-07) and the AML baseline (BIZ-01/02) are GIVEN. The RAG workload (NFR-01b to NFR-06), platform footprint, run team and delivery plan are ASSUMED. The gap scan found 2 blocking and 2 important gaps; the user answered the blocking ones and chose "use rate-card defaults, mark ASSUMED" for the rest.
> **Requirements document updated**: not yet. The parameters are in `apps/globalbank-sovereign-aml-ai-platform/docs/business-strategy-roadmap/requirements-financial-parameters.md`, beside the requirements. I will append them to the requirements document only if you agree.

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| LOC-01 | Cloud provider | AWS (NA, APAC) + Azure (EU) | GIVEN | Requirements C-1 | High |
| LOC-02 | Cloud region (primary / DR) | us-east-1 / us-west-2; Azure Frankfurt / Ireland; ap-southeast-1; Hong Kong open (Q-3) | GIVEN | C-1 | Medium |
| LOC-03 | LLM provider and model | Claude via Bedrock (NA/APAC) + Azure-hosted (EU); Haiku 5.5 / Sonnet 5.5 / Opus 5.5 tiers; self-hosted 7-8B SLM floor | GIVEN (user) | User answer | Medium |
| LOC-03a | Token prices | $0.10/$0.50, $2/$10, $4/$20 per MTok; first-party list cached 2026-11-03; +10% partner/regional premium ASSUMED | GIVEN / ASSUMED | claude-api skill | Medium |
| LOC-04 | Data residency | Zero cross-border PII | GIVEN | G-2 | High |
| LOC-05 | Engineering location | 70% India offshore + 30% UK onshore | GIVEN (user) | User answer | Medium |
| LOC-06 | Analyst location and rate | Global blend; $95k/year loaded = $56.5/h | GIVEN (user-selected scale) | User answer | Medium |
| NFR-01 | AML cases per month | 12,000, growth 8%/year (ASSUMED), peak 3x (ASSUMED) | GIVEN / ASSUMED | User answer | Medium |
| NFR-01b | RAG queries per month | 3.78M (about 5 RPS average; 500 RPS peak is a design figure) | ASSUMED | Derived | **Low** |
| NFR-03/04 | Documents per month; corpus | 300,000 x 5 pages x 0.8 MB; 500 GB | ASSUMED | None | Low |
| NFR-05/06 | Tokens; calls | AML: 40 calls, 280k in / 21.8k out per case. RAG: 4,500 / 450 per query | DERIVED / ASSUMED | Algorithm report | Medium |
| NFR-07 | Retention | 60 months (WORM) | GIVEN | A-7 | High |
| NFR-08/09 | Latency, SLA, DR | TTFT < 1 s p95; 99.99%; RTO 30 min; 3 active-active regions | GIVEN | NFR-01, NFR-04 | High |
| BIZ-01/02 | Handling time; analysts | 6.8 h per case; about 450 FTE | GIVEN | G-1; user | High / Medium |
| BIZ-03 | Time reduction | 65% | GIVEN | G-1 | Medium |
| BIZ-04/05 | Error cost; loss at stake | Not booked | n/a | None | n/a |
| BIZ-06 | Realisation | Redeploy capacity, 50% | GIVEN (user) | User answer | Medium |

**What would make this decision-grade:** (1) real case volume and analyst headcount that reconcile (see below); (2) average RAG usage; (3) HR rates for the build team and the analysts; (4) the bank's own Bedrock/Azure price quotes; (5) a platform bill of materials from the system-design stage.

**Input inconsistencies found:**
1. 12,000 cases x 6.8 h = 81,600 h/month exceeds the capacity of 450 analysts (63,000 h/month). At analyst capacity (about 9,300 cases per month) the 36-month NPV is $6.1M, not $12.4M.
2. G-1 says both "-65%" (2.4 h) and "< 2 h" (-71%). The model uses -65%.
3. The G-4 cap of US$120k/month is read as AI inference spend. Whole-platform run cost is about $318k/month at month 24 (section 3D).

---

## STEP 1: Executive Stakeholder Decision Card & Business Alignment

### Executive Decision Card

| Metric / Decision Point | Value / Recommendation | Strategic Rationale |
| :--- | :--- | :--- |
| **Funding Recommendation** | **APPROVE GATE 0 (Discovery and Data Audit) = $0.94M. HOLD GATE 1 ($1.88M) until the four conditions below are met.** Do not approve the full programme on this report. | Peak cash exposure is $8.5M before benefits arrive. The return depends on gold sets, disposition labels and a human-time saving that nobody has measured yet. Gate 0 buys the evidence |
| **Total 12-Month Investment (TCO)** | `$9.39M` (Capex $7.36M + Opex $2.03M) | 36-month TCO is $16.99M (Capex $7.36M + Opex $9.63M) |
| **Expected Benefits** | 12M `$0.89M`; 24M `$12.71M`; 36M `$34.34M`. Year-3 run-rate `$21.6M` | Analyst time redeployed (50% realisation) from a 65% cut in time per case. No RAG, penalty-avoidance or SAR-quality benefit is booked |
| **Unadjusted ROI** | 12M `-91%`; 24M `-3%`; 36M `+102%` | Build-heavy: benefits start at month 9 and ramp over 18 months |
| **Probability of Success ($P_s$)** | `55%` | Feasibility 5.5/10 (technical 6, data 5, operational 6, regulatory 5) |
| **Risk-Adjusted ROI (r-ROI)** | 12M `-95%`; 24M `-47%`; **36M `+11%`** | $r\text{-ROI} = (B \times 0.55 - TCO)/TCO$ |
| **Expected Monetary Value (EMV)** | 12M `-$7.99M`; 24M `-$3.55M`; **36M `+$6.24M`** | $EMV = P_s \times NB - (1-P_s) \times Capex$ |
| **NPV @ 10% / IRR** | `$12.4M` / `67%` (36 months, unadjusted) | NPV is positive in every single-driver test but turns negative in a combined downside (section 3H) |
| **Payback Period** | Cumulative cash **month 25** (conservative scenario: month 29) | Peak cumulative cash exposure: -$8.55M |
| **Time-to-First-Value** | RAG assistant about month 6; AML pilot (one region) month 9 | Phases 2 and 3 of the requirements |

**Conditions to release Gate 1:** (a) per-jurisdiction RAG gold sets exist; (b) analyst-confirmed sanctions dispositions are inspected and usable in-region; (c) a measured time-and-motion baseline for the 6.8 h per case, with case volume and headcount reconciled; (d) the approved model list per region with zero-retention contracts (Q-2) is confirmed.

### Strategic Alignment
1. **Regulatory resilience and accountable AI**: every SAR is human-approved (G-5, four-eyes), agents are read-only, and the platform is built to the EU AI Act high-risk obligations and SR 11-7 from day one. The AI becomes defensible to regulators, not a new exposure.
2. **Operational excellence in financial-crime operations**: cut analyst time per case from 6.8 h to about 2.4 h (G-1) so a fixed analyst base can absorb growing alert volumes without proportional hiring.
3. **Sovereign, resilient digital platform**: zero cross-border PII (G-2), 99.99% availability across three regions and independence from any single LLM provider (G-3), with inference cost controlled through caching and cascading (G-4).

### Current vs. Desired Future State
* **Current State**: AML analysts spend 6.8 h per case gathering cross-border transactions, matching sanctions lists and writing SAR narratives by hand, siloed by region. Advisors cannot easily find the policy that applies to their client's jurisdiction. One LLM provider would be an outage risk.
* **Desired AI-Enabled Future State**: a supervisor agent assembles the case deterministically, screens and traces automatically, and drafts an evidence-cited narrative with unsupported statements removed. An officer approves under four-eyes. A jurisdiction-aware RAG assistant answers with citations. A region-pinned gateway redacts PII, fails over in-region and enforces budgets.

---

## STEP 2: Opportunity & Multi-Factor Feasibility Scoring

### Why Now & Why This?
* **High operational friction**: investigation effort (6.8 h per case) and policy search are dominated by unstructured data gathering and writing, which is the work language models do well.
* **Market and competitive dynamics**: regulators are raising expectations on AML effectiveness while AI-assisted investigation is becoming standard in tier-1 banks. The source launch target (Q4 2026) has passed (Q-6), so the delay itself has a cost.
* **Technological and data readiness**: Claude-class models, hybrid retrieval and self-hostable small models are production-mature. The weak point is data readiness: no gold sets, unknown disposition labels, three residency regimes.

### Multi-Factor Feasibility Assessment

| Feasibility Pillar | Score (1–10) | Evaluation & Key Drivers |
| :--- | :---: | :--- |
| **Technical Feasibility** | `6 / 10` | Multi-agent orchestration, hybrid search with row-level security, three-region active-active, TTFT < 1 s with almost no latency headroom (algorithm report, section 8.1). All components are mature, but integration is complex |
| **Data Feasibility** | `5 / 10` | Siloed, regional, unstructured and PII-heavy. No gold sets. Sanctions-disposition labels are unverified. Residency prevents pooling data across regions |
| **Operational Feasibility** | `6 / 10` | Changes the core analyst workflow. Needs retraining and four-eyes approval. Automation bias (R-7) is a real risk. Regulator scepticism (R-3) |
| **Regulatory & Compliance** | `5 / 10` | EU AI Act high-risk, SR 11-7, SEC 17a-4, MiFID II, MAS/HKMA, PIPL. Heavy audit burden, but a human approves every output and agents cannot act |
| **Weighted Overall Feasibility** | **`5.5 / 10`** | **Probability of Success ($P_s$): `55%`** |

$0.3 \times 6 + 0.3 \times 5 + 0.2 \times 6 + 0.2 \times 5 = 5.5$

### Value vs. Feasibility Matrix Positioning
* **Categorisation**: **High Value / Medium Feasibility (Priority 1 "Strategic Bet", staged).** Value is high if the time saving is real, but feasibility is held back by data readiness and regulatory burden.
* **Strategic Rationale**: build in stages and let evidence release capital. The cheap, low-risk parts (gateway, redaction, audit, RAG with citations) come first and are valuable even if the AML agents are delayed.

---

## STEP 3: Financial Scoping, Risk-Adjusted Metrics & Funding Gates

### Operational Boundaries
* **In-Scope**:
  1. AML case assembly, sanctions disposition support (the existing screening engine stays) and transaction tracing, all read-only, with agent traces.
  2. SAR drafting from cited evidence with unsupported statements removed, and four-eyes approval workflow.
  3. Jurisdiction-aware compliance and wealth RAG assistant with citations and abstention.
  4. Region-pinned AI gateway: redaction, guardrails, semantic cache, cascade, failover, quotas, audit logging, WORM storage.
* **Out-of-Scope (this release)**:
  1. Automatic SAR filing, fund movement or case closure by any agent. Credit and customer risk scoring (Q-4).
  2. PRC data processing (Q-5), customer-facing chatbots, and training foundation models on customer PII.

### Detailed 12-Month Financial Model & Risk-Adjusted Return

```
Baseline ROI:           (Benefits - TCO) / TCO
Risk-Adjusted Benefits: Benefits x Ps          (Ps = 55%)
r-ROI:                  (Risk-Adjusted Benefits - TCO) / TCO
EMV:                    Ps x (Benefits - TCO) - (1 - Ps) x Capex
```

| Financial Category | Baseline Projection | Risk-Adjusted Projection | Notes & Calculation Basis |
| :--- | :---: | :---: | :--- |
| **Upfront Setup & Engineering (Capex)** | `$7,357,828` | `$7,357,828` | Section 3A. Capex is not discounted by $P_s$ because it is spent at risk |
| **12-Month Opex** | `$2,028,633` | `$2,028,633` | Section 3B, Year 1 |
| **Total 12-Month Investment (TCO)** | **`$9,386,461`** | **`$9,386,461`** | Capex + 12M Opex |
| **12-Month Expected Benefits** | `$887,588` | `$488,174` | Base x 55%. Go-live month 9, 18-month ramp |
| **Net Financial Value** | `-$8,498,872` | `-$8,898,287` | Benefits - TCO |
| **ROI / r-ROI (12M)** | **`-91%`** | **`-95%`** | Expected for a build-heavy programme. The 12M view is not the decision window |
| **EMV (12M)** | N/A | **`-$7,985,402`** | $0.55 \times (-8.50M) - 0.45 \times 7.36M$ |
| **Payback Period** | Month 25 (cumulative cash) | Month 25 base; month 29 conservative | The simple-payback formula (127 months) is meaningless with an 18-month ramp, so cumulative cash is the headline |

### 3A. Capex Build-Up (location-sensitive)

Engineering location: India 70% / UK 30% onshore · Contingency: 25% · Compliance uplift: 15% (multiple regimes) · All rates ASSUMED from the rate card (no HR rate card supplied)

| Role | FTE | Months | Monthly Rate ($) | Basis | Cost ($) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Architect | 2 | 12 | 11,070 | ASSUMED | 265,680 |
| ML / LLM engineer | 6 | 12 | 9,430 | ASSUMED | 678,960 |
| Data engineer | 5 | 12 | 8,200 | ASSUMED | 492,000 |
| Backend engineer | 8 | 12 | 7,790 | ASSUMED | 747,840 |
| DevOps / SRE engineer | 4 | 12 | 8,200 | ASSUMED | 393,600 |
| Security engineer | 3 | 12 | 9,840 | ASSUMED | 354,240 |
| QA engineer | 4 | 12 | 6,150 | ASSUMED | 295,200 |
| Product manager | 2 | 12 | 8,200 | ASSUMED | 196,800 |
| Designer | 1 | 6 | 6,970 | ASSUMED | 41,820 |
| **Subtotal (414 FTE-months)** | | | | | **3,466,140** |
| Contingency 25% + compliance uplift 15% | | | | | 1,386,456 |
| Change management, training, MRM validation, EU AI Act conformity, red team | | | | ASSUMED | 2,500,000 |
| Initial corpus ingestion (OCR) | | | | DERIVED | 5,232 |
| **Total Capex** | | | | | **7,357,828** |

### 3B. Opex Build-Up (Year 1 / Year 2 / Year 3)

Cloud: AWS + Azure, three active-active regions · LLM: Claude via Bedrock / Azure, plus self-hosted SLMs · SLA multiplier: 1.8 (see note) · Environments: prod + staging (1.35)

| Cost Line | Driver & Unit Price | Year 1 | Year 2 | Year 3 |
| :--- | :--- | :---: | :---: | :---: |
| LLM inference (AML cases) | 40 calls per case = $0.87 per case (blended Sonnet 5.5 / Opus 5.5, 40% prompt-cache hits, +10% premium, +10% retries) | 7,857 | 82,002 | 150,051 |
| OCR + embeddings | 1.5M pages per month x $0.0016; embeddings self-hosted | 13,734 | 29,430 | 29,430 |
| Object / relational storage | 60-month WORM retention, grows with cases | 361 | 1,254 | 2,312 |
| Vector DB | Policy and case index, 2% footprint | 94 | 327 | 603 |
| App compute (platform) | 3 regions x $9,000 x 1.09 regional x 1.8 SLA x 1.35 environments | 400,483 | 858,179 | 858,179 |
| GPU (self-hosted SLM, embeddings, reranker, guardrails) | 16 A10-class GPUs x 730 h x $1.74 | 114,072 | 244,439 | 244,439 |
| Network egress / replication | 5 TB per month x $0.098 | 2,747 | 5,886 | 5,886 |
| Observability, security, support overhead | 23% of infrastructure | 119,084 | 255,320 | 255,626 |
| Run team | 14 FTE x $8,200 blended, from go-live | 459,200 | 1,377,600 | 1,377,600 |
| Licences, tools and RAG assistant inference | $600k tools + $311k RAG LLM ($25.9k/month), flat from month 1 | 911,000 | 911,000 | 911,000 |
| **Total Opex** | | **2,028,633** | **3,765,438** | **3,835,126** |

**Notes on the Opex model.**
- **RAG inference** has no line of its own in the model script, so it is carried in the licences line. It is shown flat from month 1 although RAG launches in Phase 2, which overstates Year 1 by roughly $0.15M (conservative).
- **SLA multiplier:** the 99.99% target would give 2.5x on one region. Three active-active regions already provide the redundancy, so 99.95% (1.8x) is used to avoid double counting. This is an engineering judgement to be replaced by the platform bill of materials.
- **AML LLM cost is small:** about $0.87 per case, or $0.15M in Year 3. Model price changes barely move the result. What drives cost is the platform, the run team and RAG volume.
- **G-4 cap check (month 24, monthly):** AI inference spend is about $57k (AML LLM $11k, RAG $26k, GPU $20k), inside the US$120k cap. Total platform run cost is about $318k per month. If the cap was meant to cover the whole platform, it is exceeded.

### 3C. Benefits Build-Up

| Benefit Line | Calculation | Year 1 | Year 2 | Year 3 |
| :--- | :--- | :---: | :---: | :---: |
| Analyst time saved | cases x adoption x 65% x 6.8 h x $56.5/h x 50% realisation | 887,588 | 11,822,757 | 21,633,738 |
| Error / rework reduction | Not booked (no baseline) | 0 | 0 | 0 |
| Loss and penalty avoidance, SAR quality, sanctions false-positive reduction | Not booked | 0 | 0 | 0 |
| RAG productivity for advisors and bankers | Not booked (no sourced baseline) | 0 | 0 | 0 |
| **Total Benefits** | | **887,588** | **11,822,757** | **21,633,738** |

Full-ramp benefit is $124.87 per case: $384.20 manual cost x 65% x 50%. Year 3 benefits equal about 190 analyst FTEs of redeployed capacity. Booking none of the other benefit lines makes this a conservative case.

### 3D. Returns by Window, Unit Economics & Scenarios

| Window | TCO | Benefits | Net | ROI | r-ROI | EMV |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 12 months | $9,386,461 | $887,588 | -$8,498,872 | -91% | -95% | -$7,985,402 |
| 24 months | $13,151,898 | $12,710,345 | -$441,553 | -3% | -47% | -$3,553,877 |
| 36 months | $16,987,025 | $34,344,083 | $17,357,059 | 102% | **11%** | **$6,235,360** |

* **Cumulative-cash payback**: month 25 · **NPV @ 10%**: `$12,376,488` · **IRR**: `67%` · **Peak cash exposure**: `-$8.55M`
* **Unit economics**: all-in run cost per case at month 24 is `$25.70` (platform, run team, RAG, LLM) vs manual cost `$384.20`: **93% cheaper**. AI LLM cost alone is `$0.87` per case.
* **Break-even volume** (month 24 cost structure, about $307k fixed per month vs $124.87 benefit per case): about **2,500 cases per month** to cover run cost, and about **4,100 per month** to also recover Capex over 36 months. These break-evens are derived by hand from the model output, not by the script.
* **Break-even time saving**: NPV reaches zero at a **36% reduction (2.5 h saved per case)**, against the 65% target. The investment tolerates the target being missed by about 45%.

| Scenario | P_s | Benefits | Cost | 36M NPV | 36M r-ROI | 36M EMV | Payback |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Conservative | 40% | -20% | +15% | $4.84M | -43% | -$1.53M | month 29 |
| Base | 55% | base | base | $12.38M | +11% | +$6.24M | month 25 |
| Aggressive | 65% | +20% | base | $17.96M | +58% | +$13.17M | month 23 |

### 3H. Sensitivity (±20%, one driver at a time; base NPV $12.38M)

| Driver | Basis | NPV at -20% | NPV at +20% | Swing |
| :--- | :---: | :---: | :---: | :---: |
| Case volume (12,000 per month) | GIVEN (approx.) | $6.84M | $17.92M | $11.08M |
| Time reduction per case (65%) | GIVEN (target) | $6.80M | $17.96M | $11.16M |
| Loaded analyst rate ($56.5/h) | GIVEN (approx.) | $6.80M | $17.96M | $11.16M |
| Realisation factor (50%) | GIVEN | $6.80M | $17.96M | $11.16M |
| Benefit ramp (18 months) | ASSUMED | $15.25M (14 months) | $9.51M (22 months) | $5.74M |
| Build effort (414 FTE-months) | ASSUMED | $13.35M | $11.41M | $1.94M |
| Run team (14 FTE) | ASSUMED | $12.92M | $11.84M | $1.08M |
| Change mgmt, MRM, red team ($2.5M) | ASSUMED | $12.88M | $11.88M | $1.00M |
| Platform compute ($29.4k per month) | ASSUMED | $12.82M | $11.94M | $0.88M |
| GPU hours (11,680 per month) | ASSUMED | $12.50M | $12.25M | $0.25M |

**Other single-driver tests**

| Test | 36M NPV | Payback |
| :--- | :---: | :---: |
| AML pilot goes live at month 12 instead of 9 | $8.64M | month 28 |
| AML pilot goes live at month 15 | $4.91M | month 31 |
| Cases capped at analyst capacity (about 9,265 per month) | $6.06M | month 28 |
| Realisation 85% (headcount reduction) instead of 50% | $31.91M | n/a |
| RAG usage x3 (about 15 RPS average): RAG inference $78k/month | $10.76M | month 26 |
| RAG usage x5: RAG inference $130k/month (**exceeds the G-4 cap on its own**) | $9.14M | month 27 |
| RAG usage x10: RAG inference $259k/month | $5.10M | month 30 |
| **Combined downside:** 40% time reduction + cases at capacity + go-live month 12 | **-$3.69M** | **none within 36 months** |

**Reading the sensitivity.** The decision turns on three questions: how much analyst time is really saved per case, how many cases there are, and when the pilot goes live. Cost estimates and model prices matter much less. RAG usage is the one cost driver that can break the G-4 cap. Average RAG load needs to be confirmed before Phase 2 is sized.

### 3I. Location Sensitivity

| Variant | Capex | 36M Opex | 36M NPV | Payback |
| :--- | :---: | :---: | :---: | :---: |
| **Base**: India 70% + UK 30% | $7.36M | $9.63M | $12.38M | month 25 |
| Engineering: 100% India offshore | $5.76M | $8.57M | $14.86M | month 23 |
| Engineering: 100% Singapore hub | $9.01M | $10.73M | $9.80M | month 27 |
| Engineering: 100% UK onshore | $11.09M | $12.10M | $6.58M | month 29 |
| Engineering: 100% US onshore | $12.86M | $13.27M | $3.82M | month 31 |
| Cloud regions priced at US level (x1.00) | $7.36M | $9.35M | $12.62M | month 25 |
| Cloud regions priced at EU/APAC level (x1.15) | $7.36M | $9.82M | $12.22M | month 25 |
| LLM regional / partner premium 0% | $7.36M | $9.61M | $12.39M | month 25 |
| LLM regional / partner premium 25% | $7.36M | $9.66M | $12.35M | month 25 |
| LLM: Sonnet 5.5 only for AML cases | $7.36M | $9.58M | $12.41M | month 25 |
| LLM: Opus 5.5 for all AML calls | $7.36M | $9.78M | $12.26M | month 25 |
| LLM: Fable 5.2 for SAR drafting (price test only; **not eligible**, see below) | $7.36M | $9.72M | $12.30M | month 25 |
| LLM: all AML work on self-hosted SLMs (+8 GPUs) | $7.36M | $9.76M | $12.26M | month 25 |

**Findings.**
- **Engineering location is the largest cost lever.** Going from an India/UK blend to all-onshore costs $5.8M to $8.6M of NPV. Because of data-access rules, regulated roles may need to stay onshore, so keep the blend and validate it with Security and the DPOs.
- **Cloud region and LLM choice barely move the result** (under $0.3M of NPV). Choose the LLM on quality, residency and contract grounds, not price.
- **Fable 5.2 is not eligible.** The `claude-api` skill states it needs 30-day data retention and is not available under zero data retention, which conflicts with FR-SOV-04. Opus 5.5 is used for SAR drafting. Confirm Opus 5.5 zero-retention eligibility on Bedrock and Azure before commitment.
- **Self-hosting all AML work saves almost nothing** and carries the quality risk in R-4.

> Regenerate every figure from `financial-model-input.json` with `python .agents/skills/ai-business-strategy-roadmap/scripts/financial_model.py <input.json>`. The variant tables were produced by re-running the script's model with the single input changed.

### 3J. Stage-Gate Capital Release Schedule (of the 12-month TCO of $9.39M)

| Gate Horizon | Phase / Tranche | Capital Allocation (%) | Dollar Amount ($) | Gate Release Milestone & Kill-Switch Criteria |
| :--- | :--- | :---: | :---: | :--- |
| **Gate 0** | **Discovery and Data Audit** (months 0–2) | `10%` | `$938,646` | **Milestone**: reconcile case volume, headcount and time baseline; build RAG gold sets with Compliance; inspect sanctions-disposition labels; confirm approved models and zero-retention contracts per region (Q-1, Q-2); decide Hong Kong (Q-3); platform bill of materials; confirm the G-4 scope.<br>**Kill switch**: measured time per case is under 4 h, or usable disposition labels do not exist and no baseline-and-shadow plan is agreed, or no zero-retention model is approved in any region. |
| **Gate 1** | **Seed: Foundations and Evaluation** (months 2–5): gateway, redaction, audit/WORM, evaluation harness, RAG proof of concept | `20%` | `$1,877,292` | **Milestone**: 0 cross-region PII in red-team tests; RAG faithfulness >= 0.90 on the gold set; TTFT p95 < 1.2 s in one region; MRM agrees the validation plan.<br>**Kill switch**: faithfulness < 0.85 after 2 tuning sprints, or PII leakage not closed after remediation. |
| **Gate 2** | **Pilot and Integration** (months 5–12): RAG in all regions, AML agents in one region with full HITL | `40%` | `$3,754,584` | **Milestone**: AML pilot live (model assumes month 9); SAR acceptance >= 70% and 0 unsupported-claim escapes on seeded tests; measured time reduction >= 45%; second-line validation signed off.<br>**Kill switch**: measured time reduction < 36% (the NPV break-even), SAR acceptance < 60%, any agent write action, or officer rejection > 40% after 2 months. |
| **Gate 3** | **Scale** (months 12 onward): all regions, SLM failover, cascade and cache at scale | `30%` | `$2,815,938` | **Milestone**: time reduction >= 55%; SAR acceptance >= 80% (G-7); failover drills meet RPO/RTO; cache hit > 35%; EU AI Act documentation complete.<br>**Kill switch**: total cost overrun > 30% over this plan, or inference spend above the cap with no mitigation. |

The gates release the 12-month TCO. The remaining months 13 to 36 (about $7.6M of Opex, mostly the run team, compute and licences) need separate approval at the Gate 3 review, once measured benefits replace the assumptions.

---

## STEP 4: Comprehensive AI Risk Profile & Mitigation Plan

| Risk Category | Risk Event / Failure Mode | Impact | Probability | Mitigation Strategy | Residual Risk |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Technical & Model** | SAR narrative contains an unsupported claim (R-1) | High | Medium | Evidence ledger, sentence-level verification by an independent model, removal of unsupported text, seeded-hallucination tests as a release gate, officer approval | Medium |
| **Technical & Model** | Sanctions ranker lowers recall on true matches | High | Low-Medium | Ranker only orders and explains; every disposition human-confirmed; recall floor vs the engine baseline; shadow period | Low |
| **Technical & Model** | TTFT < 1 s p95 missed (almost no latency headroom) | Medium | Medium-High | Parallel redaction and retrieval, stream-then-verify, reranker deadline with fallback, regional endpoints, semantic cache, load test at 500 RPS | Medium |
| **Data & Governance** | PII crosses a region boundary via logs, caches, replicas or embeddings (R-2) | High | Low | In-region everything, masked replicas, region-pinned routing in code, entitlement-scoped cache, egress scanning, automated residency tests | Low |
| **Data & Governance** | No gold sets and unreliable labels: targets cannot be proven | High | High | Gate 0 builds gold sets and inspects labels; shadow mode; no target claims without measurement | Medium |
| **Security** | Prompt injection through customer documents or SWIFT free text (R-6) | High | Medium | Data-as-data handling, injection classifier, read-only tools, no write tools exist, red-team in the release gate | Low |
| **Regulatory** | Regulator rejects AI-assisted SARs, or EU AI Act / SR 11-7 evidence is judged inadequate (R-3) | High | Medium | Full traces, human accountability, early regulator engagement, MRM validation pack, EU AI Act technical documentation. $2.5M budget included | Medium |
| **Operational & Adoption** | Analysts rubber-stamp drafts (R-7) or resist the workflow | High | Medium | Edit-rate monitoring, seeded errors in QA, training, per-section acknowledgement, four-eyes | Medium |
| **Operational & Adoption** | Benefit is redeployed capacity, not cash, and is never realised | Medium | Medium | Agree with Compliance Operations what redeployed time buys (backlog, quality reviews); track hours, not headcount | Medium |
| **Financial & Vendor** | RAG usage far above assumption breaks the cost cap | Medium | Medium | Gateway quotas, cascade, cache, 80% alert and 100% throttle with AML exempt (BR-07); confirm average load at Gate 0 | Low |
| **Financial & Vendor** | Provider outage, rate limits or model retirement | Medium | Medium | Three-tier failover, self-hosted floor, model-agnostic gateway, quarterly drills | Low |
| **Financial & Vendor** | Zero-retention terms unavailable for the preferred frontier model in some region (Fable 5.2 is already excluded) | Medium | Medium | Q-2 resolved in Gate 0; fall back to Sonnet-class tier; SAR template-slot mode (algorithm report 7.4) | Low |
| **Programme** | Delay: go-live slips (the original Q4 2026 date has passed, Q-6) | Medium | High | Stage-gating; RAG and gateway deliver value first; each 3-month slip costs about $3.7M of NPV | Medium |

---

## STEP 5: End-to-End Phased AI Project Roadmap

Phases follow the requirements' release plan. The model assumes the AML pilot goes live in month 9 and ramps to full volume by month 27.

| Workstream | Phase 1: Foundation (0–3M) | Phase 2: Pilot (3–6M) | Phase 3: Scale (6–12M) | Phase 4: Transform (12+M) |
| :--- | :--- | :--- | :--- | :--- |
| **Data & Infrastructure** | Gate 0 data audit; regional landing zones (AWS and Azure); identity; redaction and token vault; audit and WORM storage; policy ingestion pipeline | Hybrid index with row-level security; sanctions-list refresh; self-hosted SLM, embedding and reranker clusters in each region | SWIFT/ISO 20022 parsers; core banking, KYC and screening connectors (read-only); case-file assembly | Masked cross-region replicas; graph store; feature store only if reuse justifies |
| **Model Development** | Evaluation harness and gold sets; model shortlist benchmark (algorithm report, Phase 5); SLM tier benchmark | RAG with citations and abstention; guardrails and injection classifier | Sanctions disposition ranker (shadow, then live); tracing and typology rules; SAR ledger-and-verifier pipeline | Retraining on a schedule; learned router; graph ML only with enough labelled cases |
| **Integration & STP** | Gateway: OIDC, quotas, routing, request logging | RAG assistant UI with streaming and citations; regional failover; semantic cache | Supervisor workflow and tool registry; four-eyes SAR approval workflow; case system export (INT-06) | All regions active-active; kill-switch drills; expansion to other case types |
| **Change Management** | Sponsors aligned; HITL policy approved by Compliance and MLROs; time-and-motion baseline | Advisor and banker onboarding; officer training design | Analyst and MLRO training; pilot cohort; feedback loop | Region-by-region rollout; automation-bias monitoring; AI-literacy programme |
| **Value Realization** | Gate 0/1 audit; cost and time baselines logged | Gate 2 review: RAG faithfulness, cost per query, cache hit | Gate 2 pilot review: measured time per case, SAR acceptance, edit and rejection rates | Gate 3 review; benefit tracking against section 3C; annual r-ROI audit; MRM annual validation |

---

## STEP 6: Govern, Measure & Adapt (Ensure Value Realization)

### Critical Business & Technical KPIs

#### 1. Financial & Business Impact KPIs
* **Median analyst time per case**: 6.8 h to **2.4 h** (-65%); stretch < 2 h (G-1). Break-even 4.3 h.
* **All-in run cost per case**: about $25.70 vs $384.20 manual.
* **Redeployed capacity**: hours per month moved to backlog or quality work, owned by the Head of Compliance Operations. The model books $21.6M in Year 3.
* **Inference spend**: <= US$120k per month (G-4); cost per request -40%.

#### 2. Operational Efficiency KPIs
* **Case assembly**: analyst opens a fully assembled case in <= 2 clicks (NFR-13); case and plan created in < 1 minute (FR-AGT-01).
* **SAR draft time**: < 30 s once data is assembled (NFR-02). Share of agent runs within the 50-step / 10-minute budget.
* **Semantic cache hit rate** > 35% (NFR-10).

#### 3. AI Performance & Quality KPIs
* **RAG faithfulness** >= 0.95 on the gold set (G-6); **TTFT p95** < 1.0 s (NFR-01).
* **SAR acceptance without major rewrite** >= 80% (G-7); **unsupported-claim escapes** = 0 on seeded tests.
* **Sanctions**: recall on confirmed true matches >= engine baseline; 100% human-confirmed (NFR-11).
* **Safety**: 0 cross-region PII transfers, 0 unauthorised retrievals, 0 agent write actions (requirements section 14).

#### 4. Adoption and Governance KPIs
* **Analyst adoption** >= 85% of in-scope cases handled in the tool within 60 days of regional launch.
* **Officer edit rate and rejection rate** monitored for automation bias (R-7); alert on a rise from 10% to 25% in a week (FR-GOV-05).
* **Failover drills** meet RPO < 5 min and RTO < 30 min in each region. Kill switch takes effect within 15 minutes (FR-GOV-06).

### Governance Structure & Steering Cadence
1. **Executive Steering Committee** (monthly): CTO, Head of Global Compliance (co-sponsors), CFO, CISO, regional MLROs. Reviews r-ROI against section 3D, releases gate capital, and owns the G-4 scope decision.
2. **AI Governance and Model Risk Board** (monthly, plus per release): Model Risk Management (second line) signs off every model, prompt and agent version (FR-GOV-02); DPOs approve data flows; Internal Audit attends as observer. Nothing reaches production without the evaluation suite and sign-off.
3. **Cross-functional delivery squads** (weekly sprints): product owners, ML and platform engineers, SRE, security, and compliance SMEs per workstream.
4. **Continuous oversight** (bi-weekly): drift, officer edit and rejection rates, injection and PII-egress alerts, cost and quota dashboards.

### Kill-Switch Triggers (pause capital or pivot)

| Trigger | Threshold | Action |
| :--- | :--- | :--- |
| Measured time reduction per case | < 36% (NPV break-even) at the Gate 2 review | Stop AML scale-up. Keep gateway and RAG. Re-plan |
| SAR acceptance | < 60% after 2 months of pilot | Fall back to template-slot SAR mode (algorithm report 7.4) |
| Safety | Any agent write action, any confirmed cross-region PII transfer, any unsupported claim in a filed SAR | Trigger the kill switch within 15 minutes; root-cause review; resume only with MRM sign-off |
| RAG quality | Faithfulness < 0.85 after 2 tuning sprints | Pause Phase 2 rollout |
| Cost | Programme cost > 30% over this plan, or inference spend > US$120k per month for 2 months | Freeze scope; throttle non-critical use (AML exempt); re-baseline |
| Schedule | AML pilot not live by month 15 | Re-approve at Steering Committee (NPV at risk: $7.5M) |
| Regulatory | Regulator objection to AI-assisted SARs in any region | Pause that region; engage regulator |

---

## Appendix: How to regenerate and what to confirm next

1. Re-run: `python .agents/skills/ai-business-strategy-roadmap/scripts/financial_model.py apps/globalbank-sovereign-aml-ai-platform/docs/business-strategy-roadmap/financial-model-input.json`.
2. Replace ASSUMED parameters in `financial-model-input.json` (see `requirements-financial-parameters.md`), starting with those that move NPV most: case volume and analyst headcount (reconcile them), time-and-motion baseline, benefit ramp and go-live month, then RAG usage and the build estimate.
3. Rate-card engineering and ops rates are planning defaults, not HR figures. Token prices are the Anthropic first-party list cached 2026-11-03; Bedrock and Azure prices will differ.
4. The model books Capex at month 0 and does not time-phase the 12-month build. It also starts benefits at one go-live month for all regions, and it has no RAG-specific cost line. These simplifications are noted in the sections above.
