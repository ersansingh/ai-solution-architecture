# Financial Model - Telecom Customer Churn Prediction Platform  (USD)

Cloud: **azure / centralindia** (group INDIA); LLM: **none (GBDT model, no LLM) / n/a**; Engineering: **INDIA** (group INDIA); Ops staff: **INDIA**.

## 1. Capex (one-time build)

| Role | FTE | Months | Monthly rate | Cost |
| :--- | ---: | ---: | ---: | ---: |
| architect | 0.5 | 7 | $7,425 | $25,988 |
| ml_engineer | 2 | 7 | $6,325 | $88,550 |
| data_engineer | 3 | 7 | $5,500 | $115,500 |
| backend_engineer | 1 | 7 | $5,225 | $36,575 |
| devops_engineer | 1 | 7 | $5,500 | $38,500 |
| qa_engineer | 1 | 6 | $4,125 | $24,750 |
| product_manager | 0.5 | 7 | $5,500 | $19,250 |

| Capex item | Amount |
| :--- | ---: |
| Engineering incl. 15% contingency + 5% compliance | $418,935 |
| Change mgmt / training | $60,000 |
| Initial corpus ingestion (OCR + embeddings) | $0 |
| **Total Capex** | **$478,935** |

## 2. Opex (36-month totals)

| Cost line | Total |
| :--- | ---: |
| LLM inference | $0 |
| OCR + embeddings (ongoing) | $0 |
| Object + relational storage | $13,421 |
| Vector DB | $210 |
| App compute (HA/env adjusted) | $443,232 |
| GPU | $0 |
| Network egress | $1,436 |
| Observability + security + support | $105,409 |
| Run team (MLOps/support) | $358,875 |
| Licences & tools | $108,000 |

LLM cost per call 0.00000; per transaction 0.00000. Steady-state all-in run cost per processed transaction (month 24): 0.0017.

## 3. Benefits (horizon totals)

| Benefit line | Total |
| :--- | ---: |
| Labor time saved (x realisation) | $0 |
| Error / rework reduction | $0 |
| Other (loss avoidance, retention) | $27,427,500 |

## 4. Returns

Weighted feasibility **7.3/10** -> Ps **73%**

| Window | TCO | Benefits | Net | ROI | Risk-adj benefits | r-ROI | EMV |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 months | $696,664 | $2,587,500 | $1,890,836 | 271% | $1,888,875 | 171% | $1,250,998 |
| 24 months | $1,102,614 | $15,007,500 | $13,904,886 | 1,261% | $10,955,475 | 894% | $10,021,254 |
| 36 months | $1,509,518 | $27,427,500 | $25,917,982 | 1,717% | $20,022,075 | 1,226% | $18,790,814 |

NPV @ 10%: **$21,503,575** | IRR: **1,363%** | Cumulative-cash payback: **month 10** | Simple payback (12M TCO / avg monthly benefit): **3.2 months**

## 5. Scenarios

| Scenario | Ps | 12M r-ROI | 36M NPV | Payback |
| :--- | ---: | ---: | ---: | ---: |
| Conservative (Ps-15pts, benefits -20%, cost +15%) | 58% | 52% | $16,738,542 | 10 |
| Base | 73% | 171% | $21,503,575 | 10 |
| Aggressive (Ps+10pts, benefits +20%) | 83% | 270% | $26,074,757 | 9 |

## 6. Sensitivity (one driver at a time)

| Case | NPV | 12M ROI | Payback month |
| :--- | ---: | ---: | ---: |
| Volume -20% | $21,503,575 | 271% | 10 |
| Volume +20% | $21,503,575 | 271% | 10 |
| Benefits -20% | $16,932,392 | 197% | 10 |
| Benefits +20% | $26,074,757 | 346% | 9 |
| Costs +20% | $21,245,107 | 214% | 10 |
| Costs -20% | $21,762,042 | 354% | 9 |

## 7. Stage-gate capital release (of 12M TCO)

| Gate | % | Amount |
| :--- | ---: | ---: |
| Gate 0 Discovery | 10% | $69,666 |
| Gate 1 Seed/POC | 20% | $139,333 |
| Gate 2 Pilot | 40% | $278,666 |
| Gate 3 Scale | 30% | $208,999 |

Downside capital used in EMV = Capex $478,935.

## 8. Assumptions register (ASSUMED = not supplied by user)

| Item | Value | Source |
| :--- | :--- | :--- |
| infra unit price object_storage_per_gb_month | 0.0242 | rate_card US base x 1.05 (INDIA) |
| infra unit price vector_db_per_gb_month | 0.2625 | rate_card US base x 1.05 (INDIA) |
| infra unit price relational_db_per_gb_month | 0.1208 | rate_card US base x 1.05 (INDIA) |
| infra unit price egress_per_gb | 0.0945 | rate_card US base x 1.05 (INDIA) |
| infra unit price ocr_per_page | 0.0016 | rate_card US base x 1.05 (INDIA) |
| infra overhead (observability+security+support) | 23% | rate_card |
| availability multiplier | 1.8 | SLA 99.95 |
| environment multiplier | 1.35 | prod_plus_staging |
| rate architect | 7,425/month | rate_card INDIA x role 1.35 |
| rate ml_engineer | 6,325/month | rate_card INDIA x role 1.15 |
| rate data_engineer | 5,500/month | rate_card INDIA x role 1.0 |
| rate backend_engineer | 5,225/month | rate_card INDIA x role 0.95 |
| rate devops_engineer | 5,500/month | rate_card INDIA x role 1.0 |
| rate qa_engineer | 4,125/month | rate_card INDIA x role 0.75 |
| rate product_manager | 5,500/month | rate_card INDIA x role 1.0 |
| run team FTE | 2.2 | 25% of build team (rate_card) |
| benefit realisation factor | 0.5 | redeploy_capacity |
