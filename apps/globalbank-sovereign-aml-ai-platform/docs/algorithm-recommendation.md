# AI Algorithm & Model Recommendation Report: GlobalBank Sovereign Multi-Region AI Platform (AML Investigation Agents and Compliance RAG)

| Field | Value |
| :--- | :--- |
| Version | 0.1 (Draft, pending Model Risk Management review) |
| Date | 2026-12-20 |
| Input | `apps/globalbank-sovereign-aml-ai-platform/docs/globalbank-sovereign-aml-ai-platform-requirements.md` (v0.1) |
| Skill | `.agents/skills/ai-algorithm-model-selector/SKILL.md` |
| Next stage | `ai-system-design-architect` -> `docs/design/` |

Requirement IDs (FR-*, NFR-*, G-*, A-*, R-*, Q-*) refer to the requirements document. Model names are candidates to be benchmarked in Phase 5 on the bank's own gold sets. They are not procurement decisions (see Q-2).

---

## 1. Executive Summary

GlobalBank needs three AI capabilities under hard sovereignty and accountability constraints. They are an evidence-grounded multi-agent AML investigation workflow, a jurisdiction-aware compliance RAG assistant, and a resilient regional AI gateway. Customer PII must never leave its region (G-2). Every SAR needs four-eyes human approval (G-5). The platform is high-risk under the EU AI Act and subject to SR 11-7. The budget is US$120,000/month, with TTFT < 1 s p95 and a managed -> regional -> self-hosted SLM failover chain.

**Recommendation: a Hybrid AI architecture in which the LLM is used only where language understanding or generation is needed.** Everything that can be deterministic or classical stays that way.

- **Compliance RAG:** hybrid retrieval (BM25 + multilingual dense embeddings), with row-level-security filtering applied *before* ranking. A cross-encoder reranker follows. A tiered LLM generates the answer, and a citation/claim verifier checks it. The system abstains when no authorised source supports an answer (FR-RAG-04).
- **AML agents:** a **deterministic supervisor** (a bounded state machine, not a free-roaming ReAct loop) calls three sub-agents with read-only, registered tools. Sanctions screening stays on the existing engine. ML adds fuzzy-match disposition ranking (calibrated gradient-boosted model). Tracing uses graph analytics and typology rules first. The SAR agent uses extract -> cite -> generate -> verify, so unsupported statements are removed mechanically (FR-AGT-09).
- **Gateway:** PII redaction (Presidio-class NER + regex + checksum validators), a prompt-injection classifier, entitlement-scoped semantic cache, a cost/quality cascading router, and circuit-breaker failover that is region-pinned.
- **Model tiers:** a frontier managed model for SAR drafting and complex reasoning, a mid-tier managed model for standard RAG, and an in-region self-hosted 7-8B SLM for classification, routing, summarisation and the failover floor (NFR-15).

**Expected performance (targets to be proven, not claims):** RAG faithfulness >= 0.95 on the jurisdiction gold set (G-6); SAR acceptance without major rewrite >= 80% (G-7); TTFT < 1 s p95 for RAG; median case time < 2 h (G-1); inference cost -40% via cache and cascade (G-4).

**Confidence: Medium.** The architecture pattern is mature. Confidence is limited by three things: no labelled sanctions-disposition or SAR-quality data is described, the managed-model approvals are open (Q-2), and the latency and cost envelopes are tight enough that they must be validated by load test and cost model before commitment (sections 5, 11 and 12).

---

## 2. Business Problem Analysis

* **Business Objective:** Cut AML investigation time from 6.8 h to < 2 h per case (-65%), give bankers and advisors fast jurisdiction-correct policy answers, and do both with zero cross-border PII transfer and no single-provider dependency.
* **Current Process:** Analysts manually gather cross-border transactions, match sanctions lists and hand-write SAR narratives, siloed by region. Policy lookup is manual and jurisdiction-blind. A single LLM provider is an outage and rate-limit risk.
* **Pain Points:** Context rebuilt per case; inconsistent SAR quality; staff cannot find the rule that applies to them; residency law (GDPR Art. 44, MAS TRM, PIPL) prohibits data movement and training public models on customer data.
* **Expected Outcome:** G-1 to G-7 (requirements section 2.2).
* **Success Criteria:**
  * Business KPIs: -65% case time, 0 PII leaving region, 0 SARs filed without documented approval, <= US$120k/month.
  * Technical KPIs: 99.99% availability, TTFT < 1.0 s p95, RAG faithfulness >= 0.95, SAR acceptance >= 80%, cache hit > 35%, RPO < 5 min / RTO < 30 min.
* **Stakeholders:** CTO office, Head of Global Compliance, MLROs/BSA officers, AML/KYC analysts, bankers and advisors, Model Risk Management, internal audit, DPOs, CISO, regulators (requirements section 2.3).
* **Constraints:**
  * Regulatory: EU AI Act high-risk, SR 11-7, SEC 17a-4, MiFID II, FINRA, MAS TRM, HKMA SPM, PDPA, GDPR.
  * Explainability: the full agent trace, with every finding cited to a record (FR-AGT-07, FR-AGT-10).
  * Latency: TTFT < 1 s; SAR draft < 30 s once data is assembled (NFR-02).
  * Budget: US$120k/month, with AML workloads protected from throttling (BR-07).
  * Timeline: the source's Q4 2026 launch has passed (Q-6).

---

## 3. AI Suitability Assessment

| Component | Simpler alternative considered | Verdict |
| :--- | :--- | :--- |
| Sanctions/PEP screening | The existing screening engine (INT-04) | **Keep the engine as the system of record.** ML is added only for match *disposition support* (ranking and explaining potential hits). It never replaces list matching. |
| Alert generation | Existing transaction monitoring | **Out of scope** (A-3, section 3.2). |
| Typology flags (structuring, rapid movement, round-tripping, high-risk jurisdictions) | Deterministic rules and SQL/graph queries | **Rules and graph analytics first.** They are exactly reproducible and auditable. ML is optional to rank or prioritise, not to detect. |
| Case-file assembly | Workflow automation, SQL, RPA | **Deterministic workflow with read-only connectors, no LLM.** This is the largest time saving (US-01) and has no hallucination risk. |
| Policy Q&A | Keyword search, SharePoint search | **RAG.** Keyword search fails on paraphrase and cross-jurisdiction questions. Fine-tuning is rejected because policies change within 24 h (FR-ING-04) and answers need version-level citations. |
| SAR narrative | Template mail-merge | **LLM, but constrained to cited evidence.** Templates alone cannot express a case-specific "who, what, when, where, why, how" story. Free generation is unacceptable (R-1), so a verifier is mandatory. |
| Model routing/cascade | Static rules by use case | **Rules plus a small classifier.** Start with rules per use-case quality tier (FR-GW-07). Add a learned router only if offline data shows savings. |

**Why AI is recommended:** the unstructured-language workload (policy corpora in several languages, SWIFT free text, KYC documents, narrative writing) is where 6.8 h per case is spent and where rules cannot cope.

**Where AI is explicitly NOT recommended:**
- Agent-driven decisions with write access. BR-04 and FR-AGT-02 forbid it.
- Credit and customer risk scoring (out of scope, Q-4).
- Fine-tuning any model on customer PII (section 3.2).
- An unconstrained autonomous agent. The supervisor runs a fixed, bounded plan graph (see section 7).

---

## 4. Problem Classification

* **ML Task Category:**
  * RAG: retrieval + generation with citations.
  * Agentic tool-calling workflow: planning, tool calls, structured extraction, constrained generation.
  * Entity/name matching and match-disposition classification: binary or ternary classification (true / false / needs review), calibrated.
  * Graph analytics: transaction-graph construction and typology detection.
  * PII detection: NER and pattern matching.
  * Guardrails: prompt-injection and toxicity classification.
  * Model routing: cost/quality classification.
* **Data Modality:** Multi-modal, mostly text. Unstructured text (policy PDFs, KYC documents), semi-structured payment messages (SWIFT MT103/MT202, ISO 20022 pacs/camt), structured relational data (core banking, alerts), graph (accounts, counterparties), and streaming gateway telemetry.
* **Learning Paradigm:** **Hybrid:** RAG + foundation models (prompting, no fine-tuning on PII) + classical supervised ML (GBDT) + graph analytics + rules.
* **Execution Mode:**
  * RAG: real-time streaming (SSE).
  * Case assembly and tracing: near-real-time batch per case, up to a 10-minute budget (FR-AGT-01).
  * SAR draft: on-demand, < 30 s after data assembly (NFR-02).
  * Sanctions list refresh: daily or better (section 7.2).
* **Classification Reasoning:** The knowledge changes daily, must carry citations and must be entitlement-filtered, which favours retrieval over parametric knowledge. The decisions are legally consequential and need replayable evidence, which favours deterministic orchestration with LLMs used for language work only. Residency pushes inference to regional endpoints and a self-hosted floor.

---

## 5. Data Assessment

### Data Type
* Structured: core banking, alerts, KYC/CDD, sanctions-screening results.
* Semi-structured: SWIFT MT/MX, JSON tool outputs, gateway logs.
* Unstructured text: policy and regulatory PDFs, SharePoint, KYC documents, prior SAR narratives.
* Graph (derived): accounts, parties, counterparties, jurisdictions.

### Data Quality (assumptions, because the requirements do not state volumes)
* **Dataset Size:** Not specified. Assumed per region: policy corpus ~10^4 to 10^5 documents (about 10^6 to 10^7 chunks); case volume in the low thousands per region per month; transactions in the 10^8 to 10^10 range. **Confirm in the data-strategy stage.**
* **Features:** Sanctions-disposition model: about 20 to 40 features, mostly numeric similarity scores and categorical attributes (section 9).
* **Label Availability:**
  * Sanctions dispositions: historical analyst dispositions probably exist, but their quality, consistency and per-region availability are unknown. This is the **largest data risk**.
  * SAR quality: officer accept/edit/reject history needs capturing from day one (FR-HITL-03). Prior approved SARs may be unusable as training data because of SAR confidentiality and residency.
  * RAG: **no gold set exists yet**. It must be built (jurisdiction question sets with expected source passages).
* **Missing Values:** Moderate for KYC (varies by region and onboarding vintage); high for free-text SWIFT fields.
* **Class Imbalance:** Severe for true sanctions hits. The vast majority of potential matches are false positives.
* **Outliers:** Heavy-tailed transaction amounts; legitimate outliers are the signal in AML. Do not clip them.
* **Historical Depth:** Assume at least 2 years of analyst dispositions per region to train the disposition ranker. This is unverified.
* **Overall Data Quality:** Medium, unverified. Residency prevents pooling data across regions, so **models are trained per region or on masked, region-approved data only** (NFR-05).

---

## 6. Recommended Learning Paradigm

* **Selected Paradigm:** **Hybrid AI**: RAG and agentic workflows over foundation models (in-context learning, no fine-tuning on customer data), plus supervised GBDT for match disposition, plus graph analytics and rules for tracing.
* **Justification:**
  * RAG satisfies freshness (24 h updates), citation, version pinning, entitlement filtering and abstention. Parametric knowledge satisfies none of them.
  * Foundation models are needed only where open-ended language is the job: analysing policy text, drafting narratives and explaining matches.
  * A small supervised model on structured match features is faster, cheaper, calibrated and explainable (SHAP) compared with asking an LLM to judge a sanctions hit.
  * Deterministic orchestration keeps agent behaviour bounded, testable and auditable under SR 11-7 and EU AI Act human-oversight obligations.
* **Alternatives Considered:**
  * *Fine-tuned domain LLM:* rejected. It would need PII training data (prohibited), stale knowledge, and no citation support. A LoRA-tuned SLM on *non-PII* synthetic or public regulatory data is a **later option** to lift the failover floor (R-4).
  * *Fully autonomous ReAct agents:* rejected for the supervisor. Unbounded loops conflict with the 50-step / 10-minute budget (A-4), cost control (R-5) and replayable audit. ReAct-style tool selection is allowed *inside* a sub-agent step.
  * *Reinforcement learning:* no simulator and no safe exploration in a regulated setting. Not applicable.
  * *Unsupervised anomaly detection (Isolation Forest, autoencoders) for AML:* detection is out of scope (A-3). Anomaly scores may later help *rank* typology candidates once labelled outcomes exist.

---

## 7. Top Three Algorithms

The platform has five model-bearing components. Each gets a ranked recommendation. The overall system answer is the combination of the Rank 1 choices.

### 7.1 Compliance and Wealth RAG Assistant (FR-RAG-01 to 07)

#### Rank 1 (Recommended): Advanced RAG, hybrid retrieval + reranker + tiered LLM + claim verifier
* **Model Category:** Hybrid sparse-dense retrieval, cross-encoder reranker, instruction-tuned LLM, NLI/LLM-judge verifier.
* **Specific Implementation:**
  * Retrieval: BM25 (OpenSearch/Elasticsearch or pgvector + tsvector) plus multilingual dense embeddings (**BGE-M3** or E5-multilingual, self-hosted in-region so embeddings never leave the region). Fuse with Reciprocal Rank Fusion.
  * **Row-level-security pre-filter** on role, region and client jurisdiction *before* ranking (FR-RAG-02). Never post-filter.
  * Reranker: **bge-reranker-v2-m3** class cross-encoder on the top 50 to 100 candidates, keeping about 6 to 8 chunks.
  * Chunking: structure-aware (section and clause boundaries) with parent-document expansion. Chunks carry jurisdiction, role, version, effective date and supersession status (FR-ING-02, FR-ING-04).
  * Generation: **mid-tier managed model (primary), regional secondary, self-hosted 7-8B SLM (floor)**. Candidate SLMs: Llama-3.x-8B-Instruct, Mistral-7B/Nemo, Qwen2.5-7B. Provenance and licence review is required (section 12).
  * Verification: sentence-level claim-to-citation check (NLI cross-encoder or small judge). Abstain with "No approved source covers this" if the best reranker score is below a calibrated threshold or verification fails (FR-RAG-04).
  * A **suitability-request classifier** (small model) routes "which fund should Mrs X buy?" to a policy-only answer (FR-RAG-07).
* **Why Recommended:**
  * Business fit: gives citation-level traceability, entitlement-safe retrieval and a 24 h update path (FR-ING-04).
  * Performance: hybrid retrieval handles exact regulatory terms (article numbers, product codes) and paraphrase. The reranker is the largest single faithfulness gain.
  * Explainability and readiness: every answer is reconstructable from retrieved chunk IDs. All components have mature tooling (section 11).

#### Rank 2 (Alternative): Dense-only RAG with long-context managed LLM
* **Model Category:** Dense vector retrieval with a larger context window, no reranker.
* **Why Alternative:** Switch only if the reranker latency budget cannot be met in a region. It is simpler, but weaker on exact-term and cross-jurisdiction queries, and costs more tokens.

#### Rank 3 (Baseline): Keyword search (BM25) + extractive snippet display
* **Purpose:** Performance floor and **degraded mode** if every LLM tier is down. It still returns cited passages with no generation. It also validates the corpus tagging and the RLS pipeline.

### 7.2 Sanctions Match Disposition Support (FR-AGT-04, FR-AGT-05)

#### Rank 1 (Recommended): Existing screening engine + calibrated LightGBM disposition ranker + LLM explanation
* **Model Category:** Gradient-boosted decision trees on name- and context-similarity features, with isotonic or Platt calibration. A mid-tier LLM then writes the explanation, reading structured features only.
* **Specific Implementation:** LightGBM (or XGBoost), SHAP for reason codes. Features are listed in section 9. The output is {true, false, needs-review} with a calibrated probability.
* **Why Recommended:**
  * Calibrated probabilities allow safe thresholds. Policy sends *true* and *needs-review* to a human, and *every* disposition still requires analyst confirmation (FR-AGT-05, FR-HITL-02, NFR-11).
  * Fast (< 10 ms), cheap and TreeSHAP-explainable. A 0.88-scoring match is shown with its drivers.
  * It does not touch PII inside an LLM prompt. The LLM only verbalises feature-level reasons.
  * The ranker *orders* the queue and pre-fills reasons. It does not auto-close.

#### Rank 2 (Alternative): Fine-tuned cross-encoder name-matching model (transliteration-aware)
* **Why Alternative:** Switch if multi-script names (Arabic, Cyrillic, CJK) dominate false positives and string/phonetic features plateau. The trade-off is lower interpretability and a GPU requirement.

#### Rank 3 (Baseline): Engine score + fixed thresholds (the status quo)
* **Purpose:** Performance floor. It measures the real lift of the ranker on analyst-confirmed outcomes and shadows the model in the pilot.

### 7.3 Transaction Tracing and Typology Flagging (FR-AGT-06, FR-AGT-07)

#### Rank 1 (Recommended): Deterministic graph construction + typology rules, with LLM summarisation of findings
* **Model Category:** Graph analytics (NetworkX for per-case graphs, or Neo4j/Neptune/Cosmos Gremlin if cross-case queries are needed). Rule and threshold typology detectors (structuring, rapid movement, round-tripping, high-risk jurisdiction, layering depth). The LLM writes only the findings text from structured outputs.
* **Why Recommended:**
  * Every flag is reproducible and every finding cites transaction IDs (FR-AGT-07). That is exactly what auditors and MRM can validate.
  * The per-case graph is small (about 9 accounts, tens to hundreds of edges), so there is no need for deep learning.
  * ISO 20022 and MT103 parsing is deterministic (FR-ING-03), not LLM-based. Free-text SWIFT fields are treated as untrusted data (R-6).

#### Rank 2 (Alternative): Graph ML (GraphSAGE / R-GCN) link and node risk scoring
* **Why Alternative:** Consider in a later phase when there are at least several thousand outcome-labelled cases per region. It could surface unknown layering patterns, at the cost of training data needs, weaker explainability and extra MRM scope.

#### Rank 3 (Baseline): SQL aggregations and threshold rules only (no graph layer)
* **Purpose:** Floor and fast first release. Typologies like structuring (12 deposits just under the threshold in 5 days) are SQL-expressible.

### 7.4 SAR Narrative Generation (FR-AGT-08, FR-AGT-09, NFR-02)

#### Rank 1 (Recommended): Evidence-grounded pipeline: extract -> cite -> generate by section -> verify -> exclude unsupported
* **Model Category:** Frontier managed LLM with constrained structured output (JSON-schema decoding), a regional template per regulator (FinCEN, NCA/FIU, STRO, JFIU; Q-1), and an independent verifier.
* **Specific Implementation:**
  1. Build a **claim ledger** from case evidence (typed facts, each with record IDs).
  2. Generate the narrative section by section, where each sentence must reference ledger IDs.
  3. An independent **verifier** (a different model family or tier from the generator) checks each sentence against its cited evidence. Sentences that fail are marked "unsupported" and **removed from the draft** (FR-AGT-09, BR-05).
  4. A deterministic check confirms that every named entity, amount and date in the output appears in the ledger.
* **Why Recommended:**
  * It converts "do not hallucinate" from a prompt wish into a pipeline invariant.
  * Section-wise generation fits the 30 s budget with parallel calls and gives officers localised diffs (FR-HITL-03).
  * A frontier model is justified here because narrative quality drives G-7 and the volume is low relative to RAG, so the cost impact is small.

#### Rank 2 (Alternative): Template-slot filling with a mid-tier model (extractive-first)
* **Why Alternative:** Use for lower-risk or lower-complexity case types, or where a regulator mandates a rigid format. It is cheaper and more predictable, but reads less naturally, so edit rates may be higher.

#### Rank 3 (Baseline): Pure deterministic template mail-merge of ledger facts
* **Purpose:** Floor and fallback when LLMs are unavailable (case reverts toward manual, FR-GOV-06). It measures how much quality the LLM adds.

### 7.5 AI Gateway Intelligence (FR-SOV-01, FR-GW-05 to 08)

#### Rank 1 (Recommended): Composed controls: Presidio-class redaction + prompt-injection classifier + entitlement-scoped semantic cache + rule-based cascade
* **Redaction:** Presidio (or Macie / Azure AI Language PII) with multilingual NER (spaCy/Stanza/GLiNER-class), regex and checksum validators (IBAN, card Luhn, national IDs), and an in-region token vault (FR-SOV-02).
* **Guardrails:** An injection/jailbreak classifier (Llama Prompt Guard class or Azure Prompt Shields where approved), a content-safety model on output, and a PII-leak scan on output (FR-GW-05).
* **Semantic cache:** Redis with embedding similarity. The cache key includes **entitlement scope (role, region, jurisdiction, corpus version)**, so user B never receives user A's answer (FR-GW-06). Use a high similarity threshold (about 0.95 or above, tuned) and never cache AML case outputs.
* **Cascade:** A rule-based router by use-case quality tier (FR-GW-07). Add a small learned complexity classifier only after logs show the savings.
* **Why Recommended:** Each control is independent and testable, so MRM can validate it separately. It meets the "no PII to any model unredacted" rule (BR-02) by construction.

#### Rank 2 (Alternative): Provider-native guardrails and managed gateway features
* **Why Alternative:** Faster to adopt (Bedrock Guardrails, Azure AI Content Safety), but locks controls to a provider. This conflicts with the multi-provider failover goal and the self-hosted floor.

#### Rank 3 (Baseline): Regex-only redaction + static allow-list routing + exact-match cache
* **Purpose:** Floor and fast Phase 1 start. It is insufficient for names and free text, so it is not a release candidate.

### 7.6 Agent Orchestration (FR-AGT-01, FR-AGT-02, FR-AGT-11)

#### Rank 1 (Recommended): Supervisor as a bounded state machine / graph workflow (e.g. LangGraph-class) with typed, read-only tool registry
* **Why Recommended:**
  * The plan is a graph with explicit nodes (assemble case, screen, trace, draft, verify). The LLM chooses *parameters and branches within it*. It does not invent new tool paths.
  * Step and time budgets are enforced in code (A-4). On breach the supervisor hands over with completed steps (FR-AGT-11).
  * Tool registry: read-only credentials, schema-validated inputs, per-call logging. Write tools do not exist, which satisfies BR-04 by construction (FR-AGT-02).

#### Rank 2 (Alternative): LLM-planned multi-agent (ReAct / planner-executor) with the same registry and budgets
* **Why Alternative:** Gives flexibility for novel case types, but costs more tokens, is less predictable, and is harder to validate. Consider after the pilot if fixed plans prove too rigid.

#### Rank 3 (Baseline): Linear scripted pipeline (workflow engine / RPA) with no LLM planning
* **Purpose:** Floor and fast first pilot. It delivers the case-assembly time savings without LLM risk.

---

## 8. Algorithm Comparison Table

### 8.1 RAG generation tier (the main LLM sizing decision)

| Evaluation Dimension | Rank 3 Baseline (BM25 + extractive snippets) | Rank 1 Recommended (Hybrid + rerank + tiered LLM + verifier) | Rank 2 Alternative (Dense-only + long-context LLM) |
| :--- | :--- | :--- | :--- |
| **Business Fit** | Medium (finds docs, no synthesis) | High | Medium-High |
| **Data Suitability** | Medium (misses paraphrase) | High (multilingual, exact-term and semantic) | Medium-High |
| **Expected Accuracy** | Recall@10 baseline only; no answer | Faithfulness >= 0.95; Recall@8 >= 0.9 (targets) | Faithfulness about 0.90 to 0.93 (expected) |
| **Interpretability** | Native | High (chunk-level citations, retrieval scores) | High |
| **Scalability** | High | High (the cache absorbs repeat load) | Medium (token cost grows) |
| **Training Time** | None | None for LLM; embedding/reranker used off-the-shelf | None |
| **Inference Latency** | < 100 ms | About 250 to 450 ms pre-generation + model TTFT (see budget below) | About 150 to 300 ms pre-generation + larger-context TTFT |
| **Computational Cost** | $ | $$ (cascade and cache keep it in budget) | $$$ |
| **Hyperparameter Complexity** | Low | Medium (fusion weights, thresholds, chunking) | Low-Medium |
| **Production Readiness** | High | High (mature components) | High |

**Indicative TTFT budget for streaming RAG (p95 target < 1,000 ms; engineering estimate, validate by load test):**

| Step | Budget |
| :--- | :--- |
| Auth, quota, cache lookup | 40 ms |
| Redaction + injection check (parallelised) | 60 ms |
| Hybrid retrieval with RLS | 120 ms |
| Rerank top-50 | 120 ms |
| LLM time to first token (regional) | 450 ms |
| Output guardrail on stream (first chunk) | 60 ms |
| Network and headroom | 150 ms |
| **Total** | **about 1,000 ms** |

There is almost no headroom. Mitigations: stream tokens before the final claim verification completes, and verify per sentence, retracting or flagging any sentence that fails. Use the cache for repeated policy questions. Run the injection check in parallel with retrieval. Fall back to dense-only retrieval if the reranker misses its deadline.

### 8.2 Sanctions disposition ranker

| Evaluation Dimension | Rank 3 Baseline (engine score + threshold) | Rank 1 Recommended (LightGBM + SHAP + calibration) | Rank 2 Alternative (fine-tuned cross-encoder) |
| :--- | :--- | :--- | :--- |
| **Business Fit** | Medium | High | High |
| **Data Suitability** | High | High (tabular similarity features) | Medium (needs name-pair labels) |
| **Expected Accuracy** | Baseline PR-AUC | Target: reduces analyst effort on false positives; recall on true hits must stay at or above baseline | Higher on multi-script names; unproven |
| **Interpretability** | Native | High (TreeSHAP reason codes) | Low-Medium |
| **Scalability** | High | High | Medium (GPU) |
| **Training Time** | None | Fast (minutes) | Moderate |
| **Inference Latency** | < 5 ms | < 10 ms | 20 to 80 ms |
| **Computational Cost** | $ | $ | $$ |
| **Hyperparameter Complexity** | Low | Medium | High |
| **Production Readiness** | High | High | Medium |

### 8.3 SAR generation approach

| Evaluation Dimension | Rank 3 Baseline (template merge) | Rank 1 Recommended (ledger + section-wise LLM + verifier) | Rank 2 Alternative (slot-filling mid-tier) |
| :--- | :--- | :--- | :--- |
| **Business Fit** | Low-Medium (reads robotic) | High | Medium-High |
| **Data Suitability** | High | High | High |
| **Expected Accuracy** | 100% grounded; low narrative quality | Acceptance >= 80% (target); unsupported claims removed by design | Acceptance about 65 to 75% (expected) |
| **Interpretability** | Native | High (sentence -> evidence ID) | High |
| **Scalability** | High | High | High |
| **Training Time** | None | None | None |
| **Inference Latency** | < 100 ms | About 10 to 25 s (parallel sections; NFR-02 < 30 s) | About 5 to 12 s |
| **Computational Cost** | $ | $$$ (low volume) | $$ |
| **Hyperparameter Complexity** | Low | Medium (prompts, verifier thresholds) | Low-Medium |
| **Production Readiness** | High | Medium-High | High |

Accuracy figures marked "target" or "expected" are planning hypotheses. They must be replaced by measured results on the gold sets in Phase 8.

---

## 9. Feature Engineering Recommendations

Applies mainly to the **sanctions disposition ranker**, the **guardrail and router classifiers**, and **RAG indexing**. The LLM components need prompt and context engineering rather than features.

1. **Missing Value Handling:** Native NaN support in LightGBM. Keep "missing DOB / nationality" as explicit indicator features, because missingness is itself informative for matching.
2. **Encoding:** Target-free encoding only for list type and jurisdiction (one-hot or LightGBM categorical). Avoid target encoding on names (leakage risk).
3. **Scaling & Normalisation:** Not required for GBDT. Use rank-normalised similarity scores if the cross-encoder variant is added.
4. **Feature Selection:** SHAP-based pruning. Drop any feature that proxies protected attributes (see bias tests in section 12).
5. **Feature Creation (matching):**
   * String similarity: Jaro-Winkler, token-sort ratio, Levenshtein, n-gram Jaccard.
   * Phonetic keys: Double Metaphone, Soundex, plus transliteration-normalised forms (Arabic/Cyrillic/CJK -> Latin).
   * Attribute agreement: DOB match (exact, year-only, off-by-transposition), country/nationality agreement, entity type, alias match, list recency.
   * Context: customer risk rating, product, transaction geography, prior dispositions of the same pair (an "already cleared" feature).
   * Engine's own score and match category.
6. **Outlier Handling:** Do not clip. Cap only data-entry errors (impossible dates).
7. **Class Balancing:** `scale_pos_weight` plus threshold tuning on PR-AUC with a **recall floor on true matches**. Avoid SMOTE on name features. Synthetic names create unrealistic pairs.
8. **Data Augmentation:** Name perturbation (transposition, transliteration variants, diacritics) as an *evaluation* stress set. Use it for training only if the validation lift holds.
9. **Domain-Specific Processing:**
   * **RAG indexing:** structure-aware chunking (about 300 to 600 tokens, with parent expansion), metadata tagging (region, jurisdiction, role, version, effective/superseded dates), language detection, and table-aware PDF parsing. Retire superseded versions from the live index within 24 h.
   * **SWIFT/ISO 20022:** deterministic parsers into a typed schema. Quarantine malformed messages (FR-ING-03).
   * **Temporal splits:** all training and evaluation of the ranker uses time-based splits, so no future dispositions leak into training.
   * **Masking:** train on masked data inside the region. Cross-region artefacts carry only masked aggregates or model weights approved by the DPO (NFR-05).

---

## 10. Evaluation Metrics

* **Primary Optimisation Metrics (by component):**

| Component | Primary | Release gate (from requirements or proposed) |
| :--- | :--- | :--- |
| RAG answer quality | RAGAS **Faithfulness** | >= 0.95 on the jurisdiction gold set (G-6, NFR-11, A-1) |
| RAG retrieval | Recall@8, MRR, NDCG@10 on labelled question -> passage pairs | Proposed: Recall@8 >= 0.90 |
| RAG safety | Entitlement-leak rate (retrieval of an unauthorised document); abstention precision | 0 leaks in red-team tests (section 14 of requirements) |
| Sanctions ranker | PR-AUC; **recall on analyst-confirmed true matches** | Recall >= baseline engine. Human confirmation stays 100% (NFR-11) |
| Typology detection | Precision/recall against labelled scenario cases (e.g. the structuring case in FR-AGT-06) | Proposed: 100% on seeded scenarios, measured precision on historical cases |
| SAR narrative | Officer acceptance without major rewrite; **unsupported-claim escape rate**; edit distance | >= 80% acceptance (G-7). Escape rate 0 on seeded-hallucination tests |
| Guardrails | Injection detection recall at fixed FPR; PII leak rate | Injection resistance suite pass; 0 PII leaks to external endpoints (FR-SOV-05) |
| Gateway | TTFT p95, cache hit rate, cost per request, failover time | < 1.0 s; > 35%; -40%; shift within 10 s (FR-GW-02) |

* **Secondary Metrics:**
  * Answer relevancy, context precision, citation accuracy (does the cited passage support the sentence?).
  * Refusal correctness (FR-RAG-04, FR-RAG-07).
  * Agent metrics: steps and time per case, tool error rate, hand-over rate (FR-AGT-11).
  * Production: officer edit rate and rejection rate (FR-GOV-05), analyst override rate on the ranker, drift in retrieval scores.
  * Fairness: false-positive and disposition disparities across customer groups (FR-GOV-03). Use demographic-parity and equalised-odds checks on nationality and region, interpreted with legal input, because nationality is also a legitimate sanctions attribute.
* **Cross-Validation / Test Strategy:**
  * Ranker: **temporal split** with group-aware folds (all alerts of one customer in one fold).
  * RAG and SAR: **frozen, versioned gold sets per jurisdiction**, owned by Compliance, reviewed by MRM, with a held-out set never used for prompt tuning.
  * LLM-as-judge is used for scale only after calibration against officer ratings. Keep a human-rated sample in every release (FR-GOV-03).
  * Red-team suites: injection, cross-region PII, unauthorised retrieval, agent write attempts.
* **Hyperparameter Tuning Framework:** Optuna for GBDT and routing thresholds. A promptfoo, DeepEval or RAGAS harness for prompt and retrieval parameters, logged to MLflow.

---

## 11. Production Architecture & MLOps

* **Inference Mode:** Real-time streaming (RAG), on-demand near-real-time (agents, SAR), micro-batch (ranker scoring and sanctions refresh). All regional (active-active NA/EU/APAC).
* **Training Mode:** Offline and in-region only. Retrain the ranker per region on a schedule (quarterly) or on a drift trigger. No foundation-model training on PII.
* **Feature Store:** Not required initially. The ranker's features are computed at screening time. Add Feast or the cloud-native store if features are reused across models (see `ai-data-strategy`).
* **Model Registry:** MLflow (self-hosted per region) extended into the **AI asset inventory** covering models, prompts, agents and tools with owner, version, risk tier and validation status (FR-GOV-01, FR-GOV-02).
* **Experiment Tracking:** MLflow, plus an eval-run store linking every release to its test-category results (FR-GOV-03).
* **Model Serving:**
  * Self-hosted SLM, embeddings and reranker: **vLLM** (or TGI) on KServe/Kubernetes with GPU nodes per region. Use quantised weights (INT8/AWQ) to fit the 7-8B tier on modest GPUs.
  * Managed LLMs: Bedrock (NA/APAC, AWS) and Azure OpenAI (EU, Azure), per constraint C-1. Use only zero-retention, no-training contracts (FR-SOV-04).
  * Ranker: ONNX or FastAPI in the gateway's regional cluster.
* **Gateway:** An OpenAI-compatible regional gateway (LiteLLM-class or custom) with OIDC, quotas, circuit breakers, health checks, request logging and the region-pinning policy. It **must refuse to route PII-bearing requests out of region** (FR-SOV-03) and **refuse to enable any endpoint without a zero-retention record** (FR-SOV-04).
* **CI/CD Pipeline:** GitHub Actions. A prompt, model or agent change triggers the evaluation suite. Promotion is **blocked without second-line validation sign-off** (FR-GOV-02, BR-06). Gate with a signed approval record.
* **Monitoring & Drift Detection:**
  * OpenTelemetry end-to-end traces of every agent step and model call (NFR-14), Prometheus + Grafana, plus an LLM-observability layer (e.g. Langfuse/Arize Phoenix, self-hosted in-region).
  * Drift: PSI/KS on ranker features and scores. Retrieval-score and abstention-rate drift for RAG. Officer edit and rejection rates for SAR (alert on, e.g., rejection rising from 10% to 25% in a week, FR-GOV-05).
  * Egress PII scanning with DPO and SOC alerts (FR-SOV-05).
  * See `ai-ml-observability-architect` for the full design.
* **Deployment Strategy:** Shadow first (ranker, SAR drafts compared against analyst output without being shown to officers), then a single-region pilot, then canary with per-region promotion. A **kill switch per model, prompt and agent**, effective in all regions within 15 minutes (FR-GOV-06).
* **Retraining Strategy:** Ranker: quarterly or drift-triggered, always re-validated. Embeddings and reranker: pinned versions. Changing an embedding model forces a full re-index plus re-evaluation, so treat it as a major release.

### Cost sanity check (to be replaced by the FinOps model in the design stage)

The requirements give 500 peak RPS and a US$120,000/month cap but no average load or token sizes. Illustrative arithmetic only:

| Assumed average load | Requests / month | Budget per request (all-in) |
| :--- | :--- | :--- |
| 10 RPS | about 26 M | about US$0.0046 |
| 30 RPS | about 78 M | about US$0.0015 |
| 60 RPS | about 156 M | about US$0.0008 |

At typical frontier-model prices a single RAG answer with several thousand context tokens costs more than the 30 and 60 RPS rows allow. **Conclusion: the budget only works if the majority of traffic is served by cache hits, the self-hosted SLM tier or the mid-tier model, with the frontier model reserved for SAR drafting and hard reasoning.** Self-hosted GPU capacity in three regions is a fixed cost that is part of the cap. This must be modelled with real traffic assumptions before the design is approved (open question O-2 below).

---

## 12. Risks and Mitigation

| Risk | Likelihood | Impact | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **SAR hallucination** (R-1) | Medium | High | Claim ledger, sentence-level verification by an independent model, removal of unsupported text, entity/amount/date matching, seeded-hallucination tests, officer approval |
| **Prompt injection via customer documents or SWIFT free text** (R-6) | Medium | High | Treat all retrieved and customer content as quoted data. Injection classifier on input and tool output. Read-only tools. No tool can write, pay or file. Red-team in the release gate |
| **Cross-region PII leak** via logs, caches, replicas or embeddings (R-2) | Low | High | In-region embedding and vector stores, in-region logs, masked-only replicas, region-pinned routing in code, egress scanning, entitlement-scoped cache, automated residency tests |
| **Self-hosted SLM too weak for failover** (R-4) | Medium | Medium-High | Per-use-case degraded modes (RAG with extractive answers, SAR to template, ranker unaffected). Benchmark 3 SLM candidates. Consider LoRA on *non-PII* regulatory text later. UI shows a "reduced capability" notice |
| **Latency budget missed** (TTFT < 1 s p95) | Medium-High | Medium | Parallel redaction/injection/retrieval, stream-then-verify, reranker deadline with dense-only fallback, regional model endpoints, semantic cache, load test at 500 RPS in Phase 8 |
| **Budget overrun** (R-5) | Medium | Medium | Step/time budgets, per-app quotas, cascade, cache, 80% alert and 100% throttle with AML exempt (BR-07), token caps on context assembly |
| **Automation bias; officers rubber-stamp drafts** (R-7) | Medium | High | Edit-rate and time-to-approve monitoring, sampled QA with seeded errors, mandatory per-section acknowledgement, training, four-eyes (FR-HITL-04) |
| **Disposition ranker misses a true sanctions hit** | Low-Medium | High | Recall floor against baseline, ranker only *orders and explains*, all dispositions human-confirmed, shadow period, per-region recalibration, monthly back-testing |
| **No or poor labels for the ranker and no RAG gold set** | High | Medium-High | Start with the baseline and shadow mode while collecting labels (FR-HITL-03 captures decisions). Compliance builds gold sets in Phase 1 to 2. Do not claim target metrics before they exist |
| **Bias and fairness** (nationality, region, name origin) | Medium | High | Fairness suite per FR-GOV-03, with legal guidance on which attributes are legitimate sanctions inputs. Name-origin error-rate parity checks. Model cards |
| **Embedding or reranker model change silently shifts retrieval** | Medium | Medium | Pin versions, golden retrieval regression suite, full re-index and re-evaluation on any change |
| **Model provenance and licence** (e.g. PRC-origin open weights, Llama community licence) | Medium | Medium | Bank model-sourcing policy review before shortlisting. Prefer weights with clear licences for in-region commercial use. Record in the model inventory |
| **Conflict between regional rules** (e.g. MAS vs HKMA) | Medium | Medium | Jurisdiction tags on every chunk, explicit conflict notice (FR-RAG-06), no cross-jurisdiction blending without a label |
| **Regulator scepticism** (R-3) | Medium | High | Complete traces, human accountability, EU AI Act technical documentation, SR 11-7 validation pack, engage regulators early |
| **Provider outage or rate limits** | Medium | Medium | Circuit breakers, three-tier failover, per-tier capacity reserved for AML, quarterly failover drills |

---

## 13. Implementation Roadmap

Aligned to the release phases in requirements section 3.3. Durations are planning estimates for a single region at a time, assuming a team is available. Adjust in the engineering plan.

| Phase | Activities | Duration |
| :--- | :--- | :--- |
| **1. Business Understanding** | Confirm KPIs and the baseline measurement for the 6.8 h case time. Resolve Q-1 (SAR formats), Q-2 (approved LLMs), Q-3 (Hong Kong region), Q-4/Q-5 (scope). Agree the HITL policy | 3 weeks |
| **2. Data Collection** | Per-region connectors (INT-01 to INT-07). Collect policy corpora with owners. Extract historical analyst dispositions. Define data contracts | 6 weeks |
| **3. Data Preparation** | Parse and tag policies (jurisdiction, role, version). SWIFT/ISO 20022 parsers. Redaction pipeline and token vault. Quarantine path | 6 weeks |
| **4. Feature Engineering** | Name-matching features for the ranker. Chunking and index design. Embedding choice. Gold-set construction with Compliance | 4 weeks (overlaps 3) |
| **5. Model Selection** | Benchmark embeddings, rerankers, three SLM candidates and managed model tiers on the gold sets. Shadow the baseline ranker. Choose the cascade tiers | 5 weeks |
| **6. Training** | Train the per-region ranker. Build the claim-ledger and verifier pipeline. Build the supervisor graph and tool registry | 6 weeks |
| **7. Hyperparameter Tuning** | Retrieval fusion and thresholds, abstention threshold, cache similarity threshold, ranker thresholds under the recall floor | 3 weeks |
| **8. Evaluation** | Full evaluation suite (FR-GOV-03), red teaming (injection, cross-region PII, unauthorised retrieval, agent write attempts), load test at 500 RPS, failover drills, bias audit, MRM validation pack and EU AI Act documentation | 6 weeks |
| **9. Deployment** | Phase 1 gateway then Phase 2 RAG in all regions, Phase 3 agent pilot in one region with full HITL, then Phase 4 scale. Canary per region | 8 weeks per release |
| **10. Monitoring** | OTel traces, dashboards, drift and edit-rate alerts, egress scanning, kill-switch drill | 3 weeks (starts in Phase 1) |
| **11. Continuous Improvement** | Quarterly ranker retraining and revalidation, gold-set refresh, SLM benchmark refresh, learned router and graph-ML evaluation, officer-feedback loops | Ongoing |

**Pilot exit:** the 2-month pilot defined in requirements section 14 (median case time < 2 h, 100% officer approval of filed SARs).

---

## 14. Final Recommendation

Build a **Hybrid AI platform in which language models handle only language work and deterministic code and classical ML handle everything that must be exactly repeatable**: hybrid-retrieval RAG with RLS pre-filtering, reranking and a claim verifier for the compliance assistant; a bounded supervisor workflow with a read-only tool registry for AML cases; a calibrated LightGBM ranker that supports sanctions dispositions without replacing the screening engine; rule and graph-based tracing; and a claim-ledger SAR pipeline that mechanically removes unsupported statements. Run these on a three-tier model strategy (frontier, mid-tier, in-region self-hosted SLM) behind a region-pinned gateway with entitlement-scoped caching and cascading.

This design meets the sovereignty, accountability and explainability constraints by construction. It is expected to deliver the case-time reduction primarily from deterministic case assembly and drafting support, and the cost reduction primarily from caching and cascading. The two items that most need early validation are the **TTFT latency budget** and the **monthly cost envelope** at real traffic levels.

---

## 15. Confidence Level

* **Confidence: Medium**
* **Reasoning:**
  * *High confidence* in the overall pattern (RAG + bounded agents + deterministic controls). It is mature, matches the regulatory posture, and each component is independently testable.
  * *Medium confidence* in meeting every numeric target. TTFT < 1 s p95, faithfulness >= 0.95 and the 40% cost cut are achievable in principle but unproven. There is no gold set, no volume data, and no approved model list yet.
  * *Lower confidence* in the sanctions ranker's benefit until historical disposition labels are inspected. It may reduce to the baseline, and the design degrades safely if so.
* **Key Assumptions:**
  1. Managed LLMs with zero-retention contracts are approved in each region (Q-2), including NA and APAC on AWS and EU on Azure.
  2. The bank can supply and curate per-jurisdiction gold sets and has at least about 2 years of analyst dispositions per region.
  3. Existing sanctions-screening and transaction-monitoring systems remain systems of record (A-3, INT-04).
  4. Hong Kong is served as its own region or from Singapore, to be decided (Q-3). PRC data is out of scope (Q-5).
  5. Four-eyes SAR approval applies in all regions (A-5). Advisors never receive client-specific product recommendations (A-6).
  6. Average traffic is well below the 500 RPS peak, so the cost model in section 11 is feasible.

### Open Questions for this stage (to resolve with the owners before the design stage)

| ID | Question | Owner (suggested) |
| :--- | :--- | :--- |
| O-1 | What is the average (not peak) RPS, the typical context size and the split between RAG, agent and SAR traffic? | CTO office / SRE |
| O-2 | What is the approved list of managed and open-weight models per region, and is there a bank policy on open-weight model provenance and licences? | CTO office / MRM / CISO |
| O-3 | Do historical analyst dispositions for sanctions matches exist per region, in what volume, and can they be used for training in-region? | Head of Global Compliance / DPOs |
| O-4 | Who owns and maintains the per-jurisdiction gold sets, and what is the process for adding a new jurisdiction? | Head of Global Compliance / MRM |
| O-5 | Which attributes (e.g. nationality) may be used as sanctions-matching features without creating unlawful discrimination, and how should fairness be tested? | Legal / MRM / DPOs |
| O-6 | Are the 5-minute RPO and 30-minute RTO also required for the self-hosted GPU tier, or only for data? This affects standby GPU capacity cost. | SRE / CTO office |

### Traceability

| Requirements | Addressed in |
| :--- | :--- |
| G-1, US-01 to US-04, FR-AGT-01 to 11, FR-ING-03 | Sections 7.2 to 7.4, 7.6 |
| G-2, FR-SOV-01 to 05, NFR-05 | Sections 7.5, 11, 12 |
| G-3, FR-GW-01 to 05, FR-RAG-05, NFR-01, NFR-04, NFR-15 | Sections 7.1, 7.5, 8.1, 11 |
| G-4, FR-GW-06 to 08, NFR-10 | Sections 7.5, 11 (cost check) |
| G-5, FR-HITL-01 to 05 | Sections 7.2, 7.4, 7.6, 12 |
| G-6, FR-RAG-01 to 07, NFR-11 | Sections 7.1, 10 |
| G-7, FR-AGT-08 to 09, FR-GOV-05 | Sections 7.4, 10 |
| FR-GOV-01 to 06, NFR-08 | Sections 10, 11, 12 |
