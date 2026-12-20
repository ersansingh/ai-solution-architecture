# Financial Model - GlobalBank Sovereign Multi-Region AI Platform (AML Investigation Agents and Compliance RAG)  (USD)

Cloud: **aws (NA, APAC) + azure (EU) / us-east-1** (group US); LLM: **Claude via Amazon Bedrock (NA/APAC) + Azure-hosted Claude / Azure OpenAI (EU); self-hosted 7-8B SLM floor in each region / claude-sonnet-5-5 (agents, RAG) + claude-opus-5-5 (SAR drafting) + claude-haiku-5-5 (guardrail/verifier); blended**; Engineering: **INDIA** (group INDIA); Ops staff: **US**.

## 1. Capex (one-time build)

| Role | FTE | Months | Monthly rate | Cost |
| :--- | ---: | ---: | ---: | ---: |
| architect | 2 | 12 | $11,070 | $265,680 |
| ml_engineer | 6 | 12 | $9,430 | $678,960 |
| data_engineer | 5 | 12 | $8,200 | $492,000 |
| backend_engineer | 8 | 12 | $7,790 | $747,840 |
| devops_engineer | 4 | 12 | $8,200 | $393,600 |
| security_engineer | 3 | 12 | $9,840 | $354,240 |
| qa_engineer | 4 | 12 | $6,150 | $295,200 |
| product_manager | 2 | 12 | $8,200 | $196,800 |
| designer | 1 | 6 | $6,970 | $41,820 |

| Capex item | Amount |
| :--- | ---: |
| Engineering incl. 25% contingency + 15% compliance | $4,852,596 |
| Change mgmt / training | $2,500,000 |
| Initial corpus ingestion (OCR + embeddings) | $5,232 |
| **Total Capex** | **$7,357,828** |

## 2. Opex (36-month totals)

| Cost line | Total |
| :--- | ---: |
| LLM inference | $239,910 |
| OCR + embeddings (ongoing) | $72,594 |
| Object + relational storage | $3,928 |
| Vector DB | $1,025 |
| App compute (HA/env adjusted) | $2,116,841 |
| GPU | $602,950 |
| Network egress | $14,519 |
| Observability + security + support | $630,030 |
| Run team (MLOps/support) | $3,214,400 |
| Licences & tools | $2,733,000 |

LLM cost per call 0.02165; per transaction 0.86606. Steady-state all-in run cost per processed transaction (month 24): 25.7014.

## 3. Benefits (horizon totals)

| Benefit line | Total |
| :--- | ---: |
| Labor time saved (x realisation) | $34,344,083 |
| Error / rework reduction | $0 |
| Other (loss avoidance, retention) | $0 |

## 4. Returns

Weighted feasibility **5.5/10** -> Ps **55%**

| Window | TCO | Benefits | Net | ROI | Risk-adj benefits | r-ROI | EMV |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 months | $9,386,461 | $887,588 | $-8,498,872 | -91% | $488,174 | -95% | $-7,985,402 |
| 24 months | $13,151,898 | $12,710,345 | $-441,553 | -3% | $6,990,690 | -47% | $-3,553,877 |
| 36 months | $16,987,025 | $34,344,083 | $17,357,059 | 102% | $18,889,246 | 11% | $6,235,360 |

NPV @ 10%: **$12,376,488** | IRR: **67%** | Cumulative-cash payback: **month 25** | Simple payback (12M TCO / avg monthly benefit): **126.9 months**

## 5. Scenarios

| Scenario | Ps | 12M r-ROI | 36M NPV | Payback |
| :--- | ---: | ---: | ---: | ---: |
| Conservative (Ps-15pts, benefits -20%, cost +15%) | 40% | -97% | $4,844,106 | 29 |
| Base | 55% | -95% | $12,376,488 | 25 |
| Aggressive (Ps+10pts, benefits +20%) | 65% | -93% | $17,956,282 | 23 |

## 6. Sensitivity (one driver at a time)

| Case | NPV | 12M ROI | Payback month |
| :--- | ---: | ---: | ---: |
| Volume -20% | $6,835,723 | -92% | 27 |
| Volume +20% | $17,917,253 | -89% | 23 |
| Benefits -20% | $6,796,694 | -92% | 27 |
| Benefits +20% | $17,956,282 | -89% | 23 |
| Costs +20% | $9,773,038 | -92% | 26 |
| Costs -20% | $14,979,938 | -89% | 23 |

## 7. Stage-gate capital release (of 12M TCO)

| Gate | % | Amount |
| :--- | ---: | ---: |
| Gate 0 Discovery | 10% | $938,646 |
| Gate 1 Seed/POC | 20% | $1,877,292 |
| Gate 2 Pilot | 40% | $3,754,584 |
| Gate 3 Scale | 30% | $2,815,938 |

Downside capital used in EMV = Capex $7,357,828.

## 8. Assumptions register (ASSUMED = not supplied by user)

| Item | Value | Source |
| :--- | :--- | :--- |
| infra unit price gpu_hourly_a10_class | 1.6000 | rate_card US base x 1.0 (US) |
| infra unit price gpu_hourly_a100_class | 4.1000 | rate_card US base x 1.0 (US) |
| infra overhead (observability+security+support) | 23% | rate_card |
| availability multiplier | 1.8 | SLA 99.95 |
| environment multiplier | 1.35 | prod_plus_staging |
| rate architect | 11,070/month | rate_card INDIA blended 30% UK x role 1.35 |
| rate ml_engineer | 9,430/month | rate_card INDIA blended 30% UK x role 1.15 |
| rate data_engineer | 8,200/month | rate_card INDIA blended 30% UK x role 1.0 |
| rate backend_engineer | 7,790/month | rate_card INDIA blended 30% UK x role 0.95 |
| rate devops_engineer | 8,200/month | rate_card INDIA blended 30% UK x role 1.0 |
| rate security_engineer | 9,840/month | rate_card INDIA blended 30% UK x role 1.2 |
| rate qa_engineer | 6,150/month | rate_card INDIA blended 30% UK x role 0.75 |
| rate product_manager | 8,200/month | rate_card INDIA blended 30% UK x role 1.0 |
| rate designer | 6,970/month | rate_card INDIA blended 30% UK x role 0.85 |
| benefit realisation factor | 0.5 | redeploy_capacity |
