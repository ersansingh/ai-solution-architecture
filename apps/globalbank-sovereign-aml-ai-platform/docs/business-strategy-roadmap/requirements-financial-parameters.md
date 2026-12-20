# Financial Modeling Parameters: GlobalBank Sovereign Multi-Region AI Platform

> Companion to `apps/globalbank-sovereign-aml-ai-platform/docs/globalbank-sovereign-aml-ai-platform-requirements.md`. It records the parameters confirmed with the user on 2026-12-20 and the planning assumptions made to fill gaps, so a later run of `ai-business-strategy-roadmap` does not have to ask again.
> **Status:** the user's own requirements document has **not** been edited. This file sits beside it. Append it to section 7 or 10 of the requirements document once you agree.
> Basis: **GIVEN** = in the requirements or chosen by the user; **DERIVED** = calculated from given figures; **ASSUMED** = my planning default, **to be replaced with your figures**.

## A. Location and provider

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| LOC-01 | Cloud provider | AWS (NA, APAC) + Azure (EU) | GIVEN | Requirements C-1 | High |
| LOC-02 | Regions (primary / DR) | NA: us-east-1 / us-west-2. EU: Azure Frankfurt / Ireland. APAC: ap-southeast-1. Hong Kong undecided (Q-3) | GIVEN | Requirements C-1, Q-3 | Medium |
| LOC-03 | LLM provider and models | Claude via Amazon Bedrock (NA/APAC) + Azure-hosted Claude / Azure OpenAI (EU); self-hosted 7-8B SLM floor per region. Tiers: Haiku 5.5 (guardrail/verifier), Sonnet 5.5 (agents, RAG), Opus 5.5 (SAR drafting) | GIVEN (provider, user choice); tiering DERIVED from `algorithm-recommendation.md` | User answer 2026-12-20 | Medium |
| LOC-03a | Token prices | Haiku 5.5 $0.10/$0.50, Sonnet 5.5 $2/$10, Opus 5.5 $4/$20 per MTok (input/output); cache read $0.10 / $0.10 / $0.20 | GIVEN (Anthropic first-party list, cached 2026-11-03 in the `claude-api` skill) | claude-api skill | Medium: Bedrock and Azure partner prices differ; a 10% premium is ASSUMED |
| LOC-04 | Data residency | Zero cross-border PII; failover stays in region | GIVEN | G-2, FR-SOV-03 | High |
| LOC-05 | Engineering delivery | Blended: 70% India offshore, 30% UK onshore (US/UK/EU leads) | GIVEN (user choice) | User answer; share ASSUMED | Medium |
| LOC-06 | Business staff location and rate | Global blend (NA, EU, APAC); loaded cost about $95,000 per analyst per year = $56.5/h at 1,680 productive h/year | GIVEN (user-selected scale option) | User answer | Medium |
| LOC-07 | Currency | USD | GIVEN | G-4 | High |

## B. Workload and non-functional parameters

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| NFR-01 | AML cases per month | 12,000 (user-selected "Large" scale) | GIVEN (approximate) | User answer | Medium |
| NFR-01a | Peak-to-average | 3.0 | ASSUMED | Rate-card default | Low |
| NFR-01b | RAG usage | 15,000 active users x 21 days x 12 queries = 3.78M queries/month (about 5 RPS average in business hours). The 500 RPS peak in NFR-03 is a design figure, not an average | ASSUMED | Derived from 100,000 employees (NFR-03) | **Low: biggest cost unknown** |
| NFR-02 | Case growth | 8% per year | ASSUMED | None | Low |
| NFR-03 | Documents per month | 300,000 (about 25 per case), 5 pages, 0.8 MB each | ASSUMED | None | Low |
| NFR-04 | Initial corpus | 500 GB (policy libraries x 3 regions + reference material) | ASSUMED | Algorithm report section 5 | Low |
| NFR-05/06 | Tokens and calls per AML case | 40 calls; 280k input / 21.8k output tokens per case (Sonnet 5.5 208k/17k, Opus 5.5 72k/4.8k) | DERIVED from FR-AGT-01 to 11 and the algorithm report | Section 7.4 and 7.6 of the algorithm report | Medium |
| NFR-05/06 | Tokens per RAG query | 4,500 in / 450 out; 2 Haiku guardrail calls per query | ASSUMED | Algorithm report section 8.1 | Medium |
| NFR-07 | Retention | 60 months for cases (WORM); 7 years for logs | GIVEN | A-7, NFR-09 | High |
| NFR-08 | Latency, throughput | TTFT < 1 s p95, 500 RPS peak | GIVEN | NFR-01, NFR-03 | High |
| NFR-09 | Availability / DR | 99.99%, RPO < 5 min, RTO < 30 min, 3 active-active regions | GIVEN | NFR-04 | High |
| NFR-10 | Environments | Prod + staging | ASSUMED | Rate-card default | Medium |
| NFR-11 | Human-in-the-loop share | 100% of SARs and dispositions are human-confirmed | GIVEN | FR-HITL-01 to 05 | High |
| CACHE | Semantic cache hit rate | 35% for RAG (GIVEN target); 40% prompt-cache hit for case prompts (ASSUMED) | GIVEN / ASSUMED | NFR-10 | Medium |

## C. Business baseline

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| BIZ-01 | Handling effort | 6.8 h per case | GIVEN | G-1 | High |
| BIZ-02 | Analysts | About 450 FTE (user-selected scale) | GIVEN (approximate) | User answer | Medium |
| BIZ-03 | Time reduction | 65% (6.8 h -> 2.4 h). G-1 also says "< 2 h", which would be 71%; the model uses 65% | GIVEN, resolved to the conservative reading | G-1 | Medium |
| BIZ-04 | Error / penalty cost | Not booked (no baseline) | n/a | None | n/a |
| BIZ-05 | Loss avoidance | Not booked (regulatory-fine avoidance is upside) | n/a | None | n/a |
| BIZ-06 | Benefit realisation | Redeploy capacity: 50% | GIVEN (user choice) | User answer | Medium |
| BIZ-07 | Hurdle / discount rate | 10% | ASSUMED | Rate-card default | Low |

## D. Delivery and compliance

| ID | Parameter | Value | Basis | Source | Confidence |
| :--- | :--- | :--- | :---: | :--- | :---: |
| DEL-01 | Build team and timeline | 35 FTE, 414 FTE-months over about 12 months; AML pilot live month 9; ramp to full volume over 18 months | ASSUMED | Phase plan in requirements section 3.3 | Low |
| DEL-02 | Compliance regime | EU AI Act (high-risk), GDPR, SR 11-7, SEC 17a-4, MiFID II, MAS TRM, HKMA SPM, PDPA, PCI DSS: 15% capex uplift | GIVEN | NFR-08 | High |
| DEL-03 | Integrations | 11 interfaces (INT-01 to INT-11) | GIVEN | Requirements section 8 | High |
| DEL-04 | Discounts / committed spend | None assumed | ASSUMED | None | Low |
| DEL-05 | Reuse | None assumed (bank SIEM, IdP and case management are integrated, not rebuilt) | ASSUMED | None | Low |
| OTH-01 | Run team | 14 FTE (SRE 6, MLOps 3, eval/prompt owners 2, model-risk monitoring 2, security ops 1) at the blended rate | ASSUMED | None | Low |
| OTH-02 | Change management, MRM validation, EU AI Act conformity, red team | $2.5M one-time | ASSUMED | None | Low |
| OTH-03 | Tooling licences | $600k per year | ASSUMED | None | Low |

## E. Inconsistencies found in the inputs (please resolve)

1. **Analyst capacity does not reconcile.** 12,000 cases x 6.8 h = 81,600 h/month, but 450 analysts x 140 h = 63,000 h/month, which is 130% of total capacity. Either cases per month are about 9,300 or fewer, or the analyst pool is about 580 or more, or 6.8 h includes officer time. The strategy report shows the effect (section 3H): at 9,265 cases per month the 36-month NPV falls from $12.4M to $6.1M.
2. **G-1 states two targets:** "-65%" (2.4 h) and "< 2 h" (-71%).
3. **G-4 cap scope:** US$120,000/month is read here as **AI inference spend** (LLM + self-hosted GPU). Total platform run cost at month 24 is about $318k/month.
