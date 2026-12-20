# Financial Modeling Parameters: Telecom Customer Churn Prediction Platform

> Companion to `../customer-churn-prediction-requirements.md` (left unchanged, as you chose).
> Captured by the `ai-business-strategy-roadmap` skill, Step 0. Date: 2026-12-19.
> Basis: **GIVEN** = in the requirements or confirmed by the user · **DERIVED** = computed from given values · **ASSUMED** = my default, to be confirmed.

**Readiness status: Indicative, not for funding approval.** Several P0 and benefit-driving parameters are ASSUMED (marked below).

| ID | Parameter | Value | Basis | Source |
| :--- | :--- | :--- | :---: | :--- |
| LOC-01 | Cloud provider | Azure | GIVEN | Requirements §10 |
| LOC-02 | Cloud region (primary / DR) | Central India / South India | GIVEN | User answer, 2026-12-19 |
| LOC-03 | LLM provider & model | None. Recommended design is LightGBM + SHAP | DERIVED | `../algorithm-recommendation.md` |
| LOC-04 | Data-residency constraint | Not stated. GDPR applies (Q-1 open: which countries and residency rules) | ASSUMED | Requirements §13 Q-1 |
| LOC-05 | Engineering delivery location | India, 100% offshore | GIVEN | User answer |
| LOC-06 | Business-staff location & loaded rate | India, USD 10/hour (not used: no labor-saving benefit is claimed) | ASSUMED | Rate card |
| NFR-01 | Volume | 18M customers scored per month, +5%/year growth, peak 5,000 req/s | GIVEN / ASSUMED growth | Requirements NFR-02, NFR-09 (2× headroom) |
| NFR-03/04 | Data volume | ~900M activity records/month (~175 GB), 10 TB initial history | GIVEN / DERIVED | Requirements §7.2 (200 B per record assumed) |
| NFR-07 | Storage & retention | 60 months | GIVEN | Requirements §7.1 (5-year history) |
| NFR-08/09 | Latency, SLA, DR | p95 < 500 ms, 99.95%, prod + staging, DR in South India | GIVEN | Requirements NFR-01, NFR-04 |
| INF-01 | Compute base (AKS serving, nightly batch, weekly training) | USD 6,000/month before SLA and environment multipliers | ASSUMED | Sizing estimate |
| BIZ-02 | Customers & churn | 18M customers; 18% → < 14% | GIVEN | Requirements G-1 |
| BIZ-05 | ARPU | USD 45 / month | ASSUMED | User chose "use assumed default" |
| BIZ-05 | Contribution margin on retained revenue | 35% | ASSUMED | My default |
| BIZ-05 | Share of churn reduction attributable to this model | 25% | ASSUMED | My default (pricing, network and service quality also contribute) |
| BIZ-04 | Retention offer cost | USD 30 per offer | ASSUMED | User chose "use assumed default" |
| BIZ-03 | Offer save rate | 25% | ASSUMED | User chose "use assumed default" |
| BIZ-07 | Budget ceiling | USD 600,000 / year | GIVEN | Requirements NFR-12 |
| BIZ-07 | Hurdle rate | 10% | ASSUMED | Rate card |
| DEL-01 | Build duration / team | 7 months; 9.0 FTE-equivalent build team | ASSUMED | Roadmap in `../algorithm-recommendation.md` |

**Still open (ask the business):** ARPU, contribution margin, offer cost and save rate (Q-2), attribution share, country scope and data residency (Q-1), unit of prediction (Q-3).
