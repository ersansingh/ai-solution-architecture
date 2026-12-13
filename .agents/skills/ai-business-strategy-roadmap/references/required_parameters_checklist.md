# Required Parameters Checklist (Requirements Gap Scan)

The financial model is only as good as its inputs. **Engineer cost, cloud cost, LLM cost and data-residency are all location-sensitive**, and run-cost is driven by workload numbers (transactions, document sizes, storage). Before modelling, scan the input documents against this checklist and ask the user about every gap.

`scripts/requirements_gap_scan.py` automates the scan (same IDs as below). Priority meaning:

- **P0 – Blocking**: the model is materially wrong without it. Always ask; never silently default.
- **P1 – Important**: changes cost by > ~10%. Ask; if the user declines, default from `rate_card.json` and label `ASSUMED`.
- **P2 – Refinement**: ask only if the user is available; otherwise default and label `ASSUMED`.

> "Cloud provider" = where the workload runs (AWS / Azure / GCP / on-prem / hybrid). "LLM provider" = who serves the model (Anthropic API direct, Amazon Bedrock, Google Vertex AI, Azure-hosted, self-hosted open-weights). They are separate questions — ask both.

---

## A. Location & Provider (all P0 unless noted)

| ID | Parameter | Why it matters | Ask |
| :--- | :--- | :--- | :--- |
| `LOC-01` | Cloud provider(s) | Unit prices, managed-service options, discounts | "Which cloud provider will host this: AWS, Azure, GCP, on-prem, or hybrid?" |
| `LOC-02` | Primary cloud region (and DR region) | Regional price multiplier (up to ~1.5x), egress, DR duplication | "Which region(s) will it run in (primary + DR)?" |
| `LOC-03` | LLM provider & model tier | Token price dominates run-cost; model tier (large/medium/small) changes cost 5–20x | "Which LLM provider and model (e.g. Claude via Anthropic API / Bedrock / Vertex, or self-hosted)? Is a cheaper small model acceptable for routing/extraction?" |
| `LOC-04` | LLM serving region / data-residency | Regional or in-region inference may carry a price premium; residency may rule out options | "Must prompts and documents stay inside a country or region? Which?" |
| `LOC-05` | Engineering delivery location | Engineer cost varies ~3x by location | "Where will the build team sit (country/city)? Onshore, offshore or blended — what mix?" |
| `LOC-06` | Business-user (ops staff) location | Drives the labor cost avoided = the main benefit | "Where are the staff whose work is automated, and what is their loaded hourly/monthly cost?" |
| `LOC-07` | Currency & reporting basis | FX and tax treatment | "Which currency should the model report in? Any FX assumption?" (P2) |

## B. Workload & Non-Functional Requirements

| ID | Parameter | Why it matters | Ask |
| :--- | :--- | :--- | :--- |
| `NFR-01` | Transactions / requests per day-month-year (current + peak) | Linear driver of LLM, compute and benefit | "How many transactions per month today? Peak-to-average ratio?" (P0) |
| `NFR-02` | Volume growth rate (monthly or yearly) | 3-year cost and benefit curve | "Expected volume growth per year?" (P1) |
| `NFR-03` | Documents per month & average document size (pages and MB) | Ingestion/OCR/embedding cost, storage | "How many documents per month, avg pages and MB per document?" (P0 if document-centric, else P2) |
| `NFR-04` | Total historical corpus size (GB / doc count) to ingest at launch | One-time ingestion + vector index size | "How large is the existing corpus to be loaded on day 1?" (P0 if RAG, else P2) |
| `NFR-05` | Tokens per request (input / output) or prompt/context length | Direct LLM cost | "Typical prompt + retrieved context size and answer length (tokens or words)?" (P1; derive from docs if missing) |
| `NFR-06` | LLM calls per transaction (agent steps, retries) | Multiplies token cost | "Single call or multi-step agent per transaction?" (P1) |
| `NFR-07` | Data storage volume & retention (hot / archive, years) | Storage cost, compliance | "How long must data and audit logs be kept?" (P1) |
| `NFR-08` | Latency target (p95), throughput (peak TPS/RPS), concurrency | Sizing, provisioned vs on-demand, GPU need | "Required p95 latency and peak concurrent users/TPS?" (P1) |
| `NFR-09` | Availability / SLA and DR (RTO/RPO), multi-AZ / multi-region | 1.5–2.5x infra multiplier | "Required uptime (99.5/99.9/99.99%) and DR objectives?" (P1) |
| `NFR-10` | Environments (dev/test/stage/prod) | 1.3–2x infra | "How many non-prod environments?" (P2) |
| `NFR-11` | Human-in-the-loop share (% routed to review) | Residual labor cost | "What share of outputs needs human review?" (P1) |
| `NFR-12` | Languages / modalities (image, audio, scanned docs) | OCR/multimodal cost | "Languages and file types (scanned PDFs, images, audio)?" (P2) |

## C. Business Baseline (benefit side)

| ID | Parameter | Ask |
| :--- | :--- | :--- |
| `BIZ-01` | Current handling effort (minutes per transaction) | "How long does one transaction take a person today?" (P0) |
| `BIZ-02` | Current FTE count and loaded cost | "How many FTEs do this work, at what fully loaded cost?" (P0) |
| `BIZ-03` | Target automation / STP rate | "What share of transactions should be fully automated?" (P1) |
| `BIZ-04` | Current error / rework / penalty cost | "Current error rate and cost per error (refunds, fines, losses)?" (P1) |
| `BIZ-05` | Revenue or loss-avoidance at stake (e.g. fraud loss, churn) | "Annual loss or revenue the system influences?" (P1) |
| `BIZ-06` | Benefit realisation: redeploy vs. reduce headcount | "Is saved time converted to cash savings, or redeployed capacity?" (P1 — changes benefit realisation factor) |
| `BIZ-07` | Budget ceiling / hurdle rate / discount rate | "Budget cap and company hurdle rate (default 10%)?" (P2) |

## D. Delivery & Compliance

| ID | Parameter | Ask |
| :--- | :--- | :--- |
| `DEL-01` | Target go-live date / timeline and team size | "Target go-live and available team?" (P1) |
| `DEL-02` | Compliance regime (GDPR, HIPAA, PCI-DSS, SOC 2, RBI/DPDP …) | "Which regulations apply?" (P1 — adds cost and affects feasibility) |
| `DEL-03` | Integration landscape (number of systems to integrate) | "How many existing systems must be integrated?" (P1) |
| `DEL-04` | Build vs. buy / existing licences & enterprise discounts | "Any committed-spend discount, existing licences, or reserved capacity?" (P2) |
| `DEL-05` | Existing platform to reuse (data lake, K8s, MLOps) | "What can be reused rather than built?" (P2) |

---

## Question Craft Rules

1. **Scan first, ask second.** Only ask for what the documents do not already state. Quote what you found ("Found: 'about 200,000 tickets a month' in requirements.md §3 — confirm?").
2. **Batch and prioritise.** Ask P0 items first, grouped (≤ 4 questions per round). Offer concrete options plus "Other" (e.g. regions list, engineering locations) so answers are quick.
3. **Offer a default only when the user cannot answer.** State the default and its source ("rate-card: India engineering, USD 5.5k/month blended").
4. **Write answers back.** Offer to append the *Financial Modeling Parameters* addendum (script output) to the user's requirements document so the next run does not ask again. Edit the user's document only with their agreement.
5. **Record every default** in the Assumptions Register (Step 3) with a confidence rating; any P0 default caps the report at "Indicative – not for funding approval".
