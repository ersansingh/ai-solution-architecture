# GlobalBank Sovereign Multi-Region AI Platform (AML Investigation Agents and Compliance RAG): Enterprise AI System Design Document

| Field | Value |
|---|---|
| Version | 0.1 (Draft, pending CISO, DPO and Model Risk Management review) |
| Date | 2026-12-20 |
| Status | Draft for architecture review |
| Pattern | Hybrid: bounded multi-agent workflow + advanced RAG + classical ML + deterministic controls, behind a region-pinned AI gateway |
| Skill | `.agents/skills/ai-system-design-architect` (12-section enterprise standard) |
| Inputs | `docs/globalbank-sovereign-aml-ai-platform-requirements.md` (v0.1), `docs/algorithm-recommendation.md` (v0.1), `docs/business-strategy-roadmap/financial-model-input.json` and `financial-model-output.md` |
| Diagram | `docs/design/architecture.drawio` (13 pages) |
| Next stage | `ai-engineering-implementation-planner` -> `docs/engineering-implementation-plan.md` |

Requirement IDs (G-, US-, FR-, NFR-, BR-, C-, A-, R-, Q-) refer to the requirements document. O- IDs refer to the open questions in the algorithm report. Design decisions are numbered AD-01 onwards (section 13). Where the inputs disagree or leave a gap, the design states the issue and the assumption it uses instead of silently picking a side (see "Design conflicts and gaps").

---

## 1. AI Problem Classification

- **Domain categories**: Decision Automation (bounded AML investigation agents), Knowledge Retrieval (compliance and wealth RAG), Generative AI (SAR narrative drafting), Predictive AI (sanctions match-disposition ranker), Document Intelligence (SWIFT MT/MX and KYC document parsing).
- **AI archetype**: Multi-agent workflow with a deterministic supervisor + Enterprise RAG + calibrated GBDT ranker, served through a sovereign multi-region AI gateway.
- **Risk class**: High-risk under the EU AI Act; in scope of Fed SR 11-7 / OCC model risk management; records under SEC 17a-4 (C-4, NFR-08).
- **Problem summary**: AML analysts spend 6.8 h per case assembling cross-border evidence, screening parties and hand-writing SARs. Advisors cannot reliably find the jurisdiction-correct policy. Customer PII must never leave its region (GDPR Art. 44, MAS TRM, PIPL), every SAR needs four-eyes human approval, and a single LLM provider is an availability risk. Targets: case time < 2 h (G-1), 0 cross-border PII (G-2), 99.99% availability and TTFT < 1 s p95 (G-3), -40% cost per request within US$120,000/month (G-4), 0 SARs without approval (G-5), RAG faithfulness >= 0.95 (G-6), SAR acceptance >= 80% (G-7).

---

## 2. Architecture Pattern Selection & Rationale

**Selected pattern: "LLMs for language only".** Deterministic code and classical ML do everything that must be exactly repeatable; LLMs analyse text, draft narratives and phrase explanations. All of it runs inside one jurisdictional region (a "sovereign cell"), and the only things that cross regions are code, container images, configuration, non-PII model artefacts and masked aggregates.

| Option | Verdict | Reason |
|---|---|---|
| A. Fine-tuned domain LLM | Rejected | Needs PII training data (prohibited, section 3.2 of requirements); policies change within 24 h (FR-ING-04); no version-level citations. LoRA on non-PII regulatory text stays a later option to lift the SLM floor (R-4). |
| B. Autonomous ReAct multi-agent system | Rejected for the supervisor | Unbounded loops break the 50-step / 10-minute budget (A-4), cost control (R-5) and replayable audit. ReAct-style tool choice is allowed inside a sub-agent node. |
| C. Single global platform in one region | Rejected | Violates residency (BR-01, NFR-05) and creates a single point of failure. |
| D. Provider-native guardrails and gateway (Bedrock Guardrails, Azure AI Content Safety only) | Rejected as primary | Locks controls to one provider, which defeats the three-tier failover and the self-hosted floor. Used as defence in depth where approved. |
| **E. Sovereign cells: bounded supervisor + read-only tool registry + hybrid RAG + LightGBM ranker + claim-ledger SAR pipeline + region-pinned gateway (selected)** | Selected | Sovereignty, accountability and explainability hold by construction; every component can be validated separately by MRM; matches the algorithm report's Rank 1 choices (sections 7.1 to 7.6). |

---

## 3. Architecture Reasoning

| Concern | Decision | Why |
|---|---|---|
| Regions and clouds | NA on AWS us-east-1 (DR us-west-2); EU on Azure Germany West Central / Frankfurt (DR North Europe / Ireland); APAC on AWS ap-southeast-1 (Hong Kong pending Q-3). | Given by C-1. Each region is a self-contained sovereign cell. |
| Compute | Amazon EKS (NA, APAC) and Azure AKS (EU), private clusters, 3 AZs, separate system, app and GPU node pools. | One Kubernetes deployment model on two clouds; GitOps parity; GPU pools for the self-hosted tier. |
| Managed LLMs | Claude on Amazon Bedrock in-region (NA, APAC); in EU, Claude via Microsoft Foundry or Azure OpenAI in an EU data zone, whichever passes the zero-retention check (Q-2). Tiering from the financial model: `claude-sonnet-5-5` for RAG and agent steps, `claude-opus-5-5` for SAR drafting, `claude-haiku-5-5` for verifier and guardrail calls. | Zero retention and no training on prompts (FR-SOV-04). `claude-fable-5-2` is excluded because it requires 30-day retention (financial-model note). Prices and approvals are re-checked before procurement. |
| Self-hosted tier | vLLM on KServe, GPU node pool (A10G-class: EC2 g5 / Azure NVadsA10 v5). Serves the 7-8B SLM (candidate chosen by benchmark, O-2), BGE-M3 embeddings, bge-reranker-v2-m3, Prompt-Guard-class injection classifier and the NLI claim verifier. | Embeddings never leave the region; each region can serve core work with no external provider (NFR-15). |
| Retrieval | Hybrid BM25 + dense (RRF) with role/region/jurisdiction filters applied before ranking: Amazon OpenSearch Service (NA, APAC), Azure AI Search (EU). One retrieval interface in the RAG service hides the difference. | Managed, private-endpoint capable, both support hybrid search and security filters. Trade-off: two engines to tune and test; accepted to stay cloud-native in each region (AD-05). |
| Semantic cache | Amazon ElastiCache (Valkey/Redis OSS with vector search) and Azure Cache for Redis Enterprise (RediSearch). Key = embedding + entitlement scope (role, region, jurisdiction set, corpus version). AML case outputs are never cached. | C-3 names Redis; FR-GW-06 forbids cross-entitlement hits. |
| Gateway | Custom OpenAI-compatible gateway (LiteLLM-class core) with an OPA policy sidecar: region pinning, endpoint registry with zero-retention attestation, circuit breakers, quotas, budget guard, cascade router, request log. | The controls must be independent of any one provider and testable by MRM (algorithm report 7.5). |
| Privacy | Presidio-based redaction service (multilingual NER + regex + checksum validators for IBAN, card Luhn, national IDs) in front of every embedding and LLM call; in-region token vault on PostgreSQL with CMK and envelope encryption; re-identification only in the in-region UI for entitled users. | BR-02, FR-SOV-01, FR-SOV-02. |
| Agents | LangGraph-class state machine supervisor with a fixed plan graph, step/time budgets in code, and a typed tool registry whose credentials are read-only. No write tools exist. | BR-04, FR-AGT-01, FR-AGT-02, FR-AGT-11. |
| Data | Per-region object storage (S3 / ADLS Gen2) with Bronze / Silver / Gold zones; Amazon MSK / Azure Event Hubs for alerts and change events; AWS Glue + Step Functions / Azure Data Factory for batch; Aurora PostgreSQL / Azure Database for PostgreSQL for the case store. | Regional landing of all data (FR-ING-01). |
| Records | S3 Object Lock (compliance mode) and Azure immutable blob storage (time-based retention, locked) as WORM audit stores. | FR-AUD-02, SEC 17a-4 (where applicable), NFR-09. |
| Observability | OpenTelemetry collectors per region -> in-region Prometheus/Mimir, Loki, Tempo and Grafana; Langfuse (self-hosted) for LLM traces; only PII-free security events go to the bank SIEM. | NFR-14 and R-2 (logs are a residency risk). |
| Identity | Okta (NA, APAC) and Microsoft Entra ID (EU) as regional IdPs; OIDC with MFA; ABAC claims for role, home region and jurisdiction entitlements; OPA enforces them at the gateway, RAG and case services. | NFR-06, FR-RAG-02. |

---

## 4. AI System Context & Boundary Table

| Context attribute | Specification |
|---|---|
| Business problem | Manual, region-siloed AML investigations (6.8 h/case) and jurisdiction-blind policy lookup under strict data-sovereignty rules |
| Use cases | (1) AML investigation agents with HITL SAR approval; (2) compliance and wealth RAG assistant; (3) sovereign AI gateway shared by both |
| Target users | 100,000 employees eligible (NFR-03); about 15,000 active RAG users (financial model, ASSUMED); AML analysts, MLROs/BSA officers, advisors, bankers, MRM validators, auditors, SREs |
| Load | 500 RPS peak across regions (NFR-03); about 3.78 M RAG queries/month and 12,000 AML cases/month (financial model, ASSUMED); about 300,000 KYC/supporting documents/month |
| Input sources | Transaction-monitoring alerts (INT-01), core banking SQL (INT-02), SWIFT MT103/MT202 and ISO 20022 pacs/camt (INT-03), sanctions/PEP engine (INT-04), KYC/CDD (INT-05), SharePoint policy libraries (INT-07) |
| Output interfaces | Streaming web UI (SSE) for analysts, officers and advisors; approved-SAR export to case management / SAR filing (INT-06); auditor export packages (FR-AUD-03); SIEM events (INT-11) |
| Inference types | Streaming RAG (TTFT < 1 s p95); on-demand agent runs (case + plan < 1 min, budget 10 min); SAR draft < 30 s after assembly; micro-batch ranker scoring |
| Target cloud | Multi-cloud by region: AWS (NA, APAC) + Azure (EU) |
| SLA | 99.99% per regional service; RPO < 5 min, RTO < 30 min (NFR-04) |
| Hard boundaries | No agent write actions; no PII to any model unredacted; no PII-bearing request leaves its region; no SAR export without four-eyes approval; no production change without evaluation + second-line sign-off |
| Out of scope | Automatic SAR filing, alert generation, credit/customer risk scoring, customer-facing chat, PRC data (section 3.2 of requirements) |

---

## 5. Architecture Component Inventory (8 Enterprise Layers)

Every component below is deployed once per region (NA, EU, APAC) unless marked **global**. Global components hold no customer data.

1. **User layer**
   - Analyst Workbench (case view, agent trace, evidence, disposition confirmation) - React SPA, WCAG 2.1 AA (NFR-12).
   - Officer Review Console (SAR diff/edit, four-eyes approval, rationale capture).
   - Advisor / Banker Assistant (streaming chat with citations, client-jurisdiction selector).
   - MRM and Audit Portal (inventory, evaluation results, trace and case export).
   - SRE / FinOps Console (Grafana dashboards, kill-switch control).
2. **Application layer**
   - Regional edge: AWS WAF + ALB (NA, APAC); Azure Application Gateway WAF v2 (EU). Static assets via CDN; API responses are never edge-cached.
   - Home-region routing: user is pinned to the region in their IdP `home_region` claim (not geo-IP); Route 53 / Azure DNS per-region host names.
   - BFF services: Case BFF, Review BFF, Assistant BFF (SSE streaming).
3. **API layer**
   - Kong / APIM-class regional API gateway: OIDC token validation, per-app and per-user quotas (FR-GW-03), request size limits, mTLS to services.
   - Internal service mesh (Istio ambient or Linkerd) with mTLS and SPIFFE identities (NFR-07).
4. **AI / ML layer**
   - **Sovereign AI Gateway**: policy enforcement (OPA), PII redaction call-out, input/output guardrails, semantic cache, cascade router, circuit breakers and failover, budget guard, model endpoint registry (zero-retention attestation), request logger.
   - **RAG service**: query understanding, suitability-request classifier (FR-RAG-07), hybrid retriever with pre-ranking RLS filter, cross-encoder reranker, prompt assembly, streaming generator, sentence-level claim verifier, abstention and jurisdiction-conflict notice (FR-RAG-04, FR-RAG-06).
   - **AML agent runtime**: supervisor state machine; Case Assembly node (deterministic); Sanctions Agent (engine call + LightGBM ranker + LLM explanation); Tracing Agent (per-case NetworkX graph + typology rules + LLM summary); SAR Agent (claim ledger -> section-wise generation -> independent verifier -> unsupported-statement removal); Tool Registry; budget enforcer; hand-over to analyst.
   - **Self-hosted model serving (KServe + vLLM)**: SLM 7-8B, BGE-M3 embeddings, bge-reranker-v2-m3, injection classifier, NLI verifier, LightGBM ranker (ONNX).
   - **Managed LLM endpoints**: Bedrock Claude (NA, APAC) / Foundry or Azure OpenAI (EU), private connectivity (PrivateLink / Private Endpoint).
   - **Evaluation service**: offline suites (RAGAS faithfulness/recall, SAR quality, disposition accuracy, refusal, injection, bias) and online sampling.
5. **Data layer**
   - Object storage zones: Bronze (raw, immutable), Silver (parsed, redacted, tagged), Gold (case views, curated corpus) on S3 / ADLS Gen2.
   - Event streams: Amazon MSK / Azure Event Hubs (alerts, document-change events, audit events).
   - Case store: Aurora PostgreSQL / Azure Database for PostgreSQL Flexible Server (cases, plans, findings, dispositions, decisions, diffs).
   - Token vault: dedicated PostgreSQL instance, CMK, envelope encryption, access only through the Vault service.
   - Search/vector index: OpenSearch Service / Azure AI Search (chunks with region, jurisdiction, role, version, effective/superseded tags).
   - Semantic cache: ElastiCache Valkey / Azure Cache for Redis Enterprise.
   - Read-only source replicas: core banking read replica or CDC copy, SWIFT archive, KYC document store.
   - Model and prompt registry: MLflow (per region) + Git-backed prompt/agent catalogue; AI asset inventory (FR-GOV-01).
   - WORM audit store: S3 Object Lock / immutable Blob; 7-year logs, >= 5 years after case closure (NFR-09, A-7).
6. **Security layer**
   - Okta / Entra ID with MFA; ABAC claims; OPA policy bundles (signed, versioned).
   - KMS / Key Vault Managed HSM with customer-managed keys per region; TLS 1.3 at the edge, mTLS inside.
   - Redaction service (Presidio) and token vault; egress PII scanner on the egress proxy (FR-SOV-05).
   - Guardrails: injection classifier, output content-safety and PII-leak scan, "data-as-data" prompt templates.
   - Secrets Manager / Key Vault; workload identity (IRSA / EKS Pod Identity, Azure Workload Identity); no static keys.
   - Egress control: AWS Network Firewall / Azure Firewall with FQDN allow-lists; no internet route from workload subnets.
   - Audit logger to WORM; SIEM forwarder (PII-free events only).
7. **Infrastructure layer**
   - VPC / VNet per region, 3 AZs, subnets: public (edge only), private app, private GPU, private data, endpoints.
   - EKS / AKS private clusters: system pool, app pool, GPU pool (A10G-class), with cluster autoscaler / Karpenter.
   - PrivateLink / Private Endpoints for Bedrock, Foundry/Azure OpenAI, S3/ADLS, OpenSearch/AI Search, KMS/Key Vault.
   - Direct Connect / ExpressRoute to regional bank data centres (core banking, SWIFT, sanctions engine).
   - **Global control plane (no customer data)**: GitHub (source), container registry with regional replicas, Terraform state per region, ArgoCD per region, feature-flag/kill-switch service, global FinOps roll-up of masked cost metrics.
8. **Operations & observability layer**
   - OpenTelemetry collectors -> Prometheus/Mimir (metrics), Loki (logs), Tempo (traces), Grafana (dashboards) in each region.
   - Langfuse for LLM traces and prompt versions; RAG and agent quality dashboards.
   - Drift and quality monitors: officer edit/rejection rates, abstention rate, retrieval-score drift, ranker PSI (FR-GOV-05).
   - Alertmanager -> PagerDuty / ServiceNow; SLO burn-rate alerts within 2 min (NFR-14).
   - FinOps: cost per request, per use case and per region; budget guard feed.

---

## 6. Interaction Flow & Request Lifecycle

### 6.1 Flow A: Compliance and wealth RAG question (Journey 2, Singapore)

1. Advisor signs in through Okta (APAC); token carries `home_region=apac`, role `advisor`, jurisdiction entitlements `[MAS]`.
2. Browser calls `apac.<bank-domain>` -> WAF -> ALB -> API gateway (token, quota) -> Assistant BFF, which opens an SSE stream.
3. RAG service calls the AI gateway's **pre-processing** in parallel (target 60 ms): redaction, injection check, suitability-request classifier.
4. Gateway checks the **semantic cache** with the entitlement-scoped key (40 ms budget). A hit streams the cached, already-verified answer and ends here.
5. On a miss, the hybrid retriever runs BM25 and BGE-M3 dense search on the APAC index **with filters `region=apac AND jurisdiction IN entitlements AND role IN allowed_roles AND status=current` applied inside the query** (120 ms), fuses by RRF, then reranks the top 50 to about 8 chunks (120 ms; if the reranker misses its deadline, dense-only fusion order is used).
6. If the best reranked score is below the calibrated threshold, the assistant answers "No approved source covers this" (FR-RAG-04).
7. The cascade router picks the tier: SLM for simple factual lookups, `claude-sonnet-5-5` for standard answers, `claude-opus-5-5` only for flagged complex cross-jurisdiction questions. The circuit breaker selects the first healthy in-region endpoint.
8. Tokens stream to the user (model TTFT budget 450 ms). The output guardrail checks the first chunk and then each sentence; the claim verifier (`claude-haiku-5-5` or NLI model) checks each sentence against its cited chunk and retracts or flags failures in the stream.
9. The answer shows the jurisdiction, document name, version and highlighted passage for each citation, and a conflict notice if MAS and HKMA sources disagree (FR-RAG-03, FR-RAG-06).
10. The gateway writes the request record (caller, use case, model, tokens, latency, cost, cache hit, redaction status) to the WORM audit store and metrics to OTel (FR-GW-04, FR-AUD-01).

### 6.2 Flow B: Assisted AML investigation (Journey 1, EU)

1. A transaction-monitoring alert arrives on Event Hubs (EU). The supervisor creates a case and a plan within 1 minute (FR-AGT-01) and starts the step and time budget (50 steps, 10 minutes).
2. **Case Assembly** (no LLM): read-only tools pull the customer profile, accounts, transactions in the alert window, prior alerts and SARs, KYC documents and parsed SWIFT messages into the case store (FR-AGT-03).
3. **Sanctions Agent**: calls the existing screening engine for every party (FR-AGT-04); the LightGBM ranker scores each potential match and returns a calibrated probability and SHAP reason codes; the LLM writes the explanation from features only. Every disposition is queued for analyst confirmation (FR-AGT-05, FR-HITL-02).
4. **Tracing Agent**: builds the per-case transaction graph and runs typology rules (structuring, rapid movement, round-tripping, high-risk jurisdictions); the LLM summarises the flags; every finding cites transaction IDs (FR-AGT-06, FR-AGT-07).
5. **SAR Agent**: builds a claim ledger (typed facts with record IDs), drafts each section of the regional template (FinCEN / NCA / STRO / JFIU, Q-1) with `claude-opus-5-5` in parallel, sends every sentence to an independent verifier (different model tier), removes unsupported sentences and lists them as "unsupported" (FR-AGT-08, FR-AGT-09), then runs a deterministic entity/amount/date match against the ledger. Target < 30 s (NFR-02).
6. All LLM calls go through the EU gateway: redacted tokens only, EU endpoints only, never another region (FR-SOV-03).
7. On budget breach, tool error or missing data, the supervisor stops and hands the case to the analyst with the completed steps (FR-AGT-11).
8. Analyst reviews the case with the full trace (FR-AGT-10), confirms dispositions and edits the draft. Content shows "AI-generated, requires review" until approved (FR-HITL-05).
9. A **different** authorised officer approves, edits or rejects (FR-HITL-01, FR-HITL-04). Every decision is stored with user, time, diff and rationale (FR-HITL-03). Only approved SARs can be exported to case management (INT-06).
10. Case, trace, sources, model and prompt versions, outputs and decisions are written to the EU WORM store (FR-AUD-01, FR-AUD-02).

### 6.3 Flow C: Primary LLM outage (Journey 3, NA)

1. Bedrock `claude-sonnet-5-5` in us-east-1 returns 5xx. After 30 s of errors the gateway's circuit breaker opens and traffic moves to the secondary regional endpoint within 10 s (FR-GW-02).
2. If the secondary also fails, traffic moves to the in-region SLM. Use cases switch to degraded modes: RAG answers with extractive cited passages or SLM synthesis plus a "reduced capability" banner; SAR drafting falls back to the template merge of ledger facts; the ranker is unaffected.
3. The policy engine refuses any endpoint whose region differs from the request's data region. A request with EU data and all EU endpoints down goes to the EU SLM or fails; it is never sent to NA or APAC (FR-SOV-03).
4. SRE is paged; a half-open probe restores the primary.

### 6.4 Flow D: Policy document update (FR-ING-04)

SharePoint change notification -> ingestion job in the document's region -> parse, structure-aware chunking (300 to 600 tokens with parent expansion), tagging (region, jurisdiction, role, version, effective date) -> redaction -> BGE-M3 embedding on the in-region GPU pool -> index upsert -> superseded version marked `status=superseded` and excluded from retrieval -> cache entries for that corpus version invalidated. End-to-end within 24 h; target under 1 h.

### 6.5 Latency budget for streaming RAG (from the algorithm report, validated by load test at 500 RPS)

| Step | Budget |
|---|---|
| Auth, quota, cache lookup | 40 ms |
| Redaction + injection check (parallel) | 60 ms |
| Hybrid retrieval with RLS | 120 ms |
| Rerank top 50 | 120 ms |
| LLM TTFT (in-region endpoint) | 450 ms |
| Output guardrail on first chunk | 60 ms |
| Network and headroom | 150 ms |
| **Total p95** | **about 1,000 ms** |

There is almost no headroom: streaming before final verification, parallel pre-processing and the reranker deadline are design requirements, not optimisations.

---

## 7. Architecture Diagram Views

`architecture.drawio` has 13 pages. Pages 1 to 13 cover the skill's 10 mandatory views and its per-view layout recipes (region detail, data architecture and model serving get their own pages, as in the churn design).

| Page | View | Content |
|---|---|---|
| 1 | Logical Architecture | 8 layers in a sovereign cell; personas; gateway at the centre; global control plane bar |
| 2 | Infrastructure (Multi-Region Sovereign Cells) | NA (AWS), EU (Azure), APAC (AWS) side by side; what may and may not cross regions |
| 3 | Infrastructure (Region Detail, NA / AWS) | VPC, 3 AZs, public/private/GPU/data subnets, EKS pools, endpoints, Direct Connect, DR region |
| 4 | Data Architecture | Sources -> ingestion -> Bronze/Silver/Gold -> processing -> serving stores -> consumers, with governance bar |
| 5 | MLOps / LLMOps CI/CD | Git -> CI -> evaluation suite -> MRM sign-off gate -> registry -> GitOps canary per region -> monitoring loop |
| 6 | Model Serving & AI Gateway | Gateway pipeline: auth, policy, redaction, guardrails, cache, router, breakers, endpoints, KServe/vLLM |
| 7 | Security & Governance | 4 quadrants: identity, policy & compliance, audit, threat; governance dashboard; legend |
| 8 | Monitoring & Operations | Collection, visualisation, alerting, operations rows; AI-quality monitors |
| 9 | Data Lineage & Privacy | Source -> redaction -> token vault -> chunk/embedding -> index -> answer, with region boundaries and audit column |
| 10 | AI Governance, Safety & HITL | Evaluation -> validation gate -> registry stages -> production gate; runtime HITL four-eyes flow; kill switch |
| 11 | Resilience & Multi-Provider Fallback | Per-region failover chain, multi-AZ, in-jurisdiction DR, forbidden cross-region path |
| 12 | Multi-Agent Orchestration & Tools | Supervisor state machine, sub-agents, read-only tool registry, budgets, hand-over, memory/case stores |
| 13 | FinOps & Cost Optimisation | Cache -> cascade tiers with cost annotations, budget guard (80% alert, 100% throttle except AML) |

---

## 8. Draw.io Multi-Page XML File

- File: `apps/globalbank-sovereign-aml-ai-platform/docs/design/architecture.drawio` (13 pages; inventory in `diagram-inventory.md`).
- Conventions followed: bold page titles (`fontSize=24;fontStyle=1`); container recipe (outer rounded rect + coloured header badge + white `shadow=1` cards); `shape=cylinder3` for every store; labelled edges as `edgeLabel` child cells; emoji prefixes; layer colours from `visual_quality_standards.md`; AWS group shapes for cloud / region / VPC / subnet with `parent` nesting on pages 2 and 3; native AWS `resourceIcon` and Azure `img/lib/azure2` icons on infrastructure pages; 15+ components per page.
- **Deviation**: the drawio MCP server was not connected in the session that produced this file, so `search_shapes`, `open_drawio_xml` preview and libavoid re-routing were not run. The XML was generated by script and checked for well-formedness, unique IDs per page, valid `parent`, `source` and `target` references and component counts. Open it in draw.io and run *Arrange > Layout* or re-route edges where connectors cross; icon names for less common services (for example Azure AI Search) should be confirmed with `search_shapes` in the next session.

---

## 9. Infrastructure Architecture Specifications

### 9.1 Regional cells

| Item | NA (AWS) | EU (Azure) | APAC (AWS) |
|---|---|---|---|
| Primary region | us-east-1 | Germany West Central (Frankfurt) | ap-southeast-1 (Singapore) |
| In-jurisdiction DR | us-west-2 (warm standby) | North Europe (Ireland) (warm standby) | Multi-AZ only; second site pending Q-3 / DPO (see conflicts) |
| Network | VPC 10.10.0.0/16 | VNet 10.20.0.0/16 | VPC 10.30.0.0/16 |
| DR network | VPC 10.11.0.0/16 | VNet 10.21.0.0/16 | TBD |
| Kubernetes | EKS 1.3x private, 3 AZs | AKS private, 3 zones | EKS private, 3 AZs |
| GPU pool | g5 (A10G 24 GB), min 5 GPUs | NVadsA10 v5, min 5 GPUs | g5, min 5 GPUs |
| Managed LLM | Bedrock (in-region, PrivateLink) | Foundry / Azure OpenAI EU data zone (Private Endpoint) | Bedrock (in-region, PrivateLink) |
| Search / vector | OpenSearch Service (3 AZ, dedicated masters) | Azure AI Search (S2/S3, 3 replicas) | OpenSearch Service |
| Cache | ElastiCache Valkey cluster mode, Multi-AZ | Azure Cache for Redis Enterprise, zone redundant | ElastiCache Valkey |
| Case store | Aurora PostgreSQL Multi-AZ + Global Database to us-west-2 | PostgreSQL Flexible Server zone-redundant HA + geo-replica to North Europe | Aurora PostgreSQL Multi-AZ |
| Streams | MSK (3 AZ) | Event Hubs Premium (zone redundant) | MSK |
| Object / WORM | S3 + Object Lock (compliance), CRR to us-west-2 | ADLS Gen2 + immutable blob, GRS-pair within EU | S3 + Object Lock |
| Keys | KMS multi-Region keys within US only | Key Vault Managed HSM | KMS (single region) |
| Bank connectivity | Direct Connect (2 x 10 Gbps, diverse) | ExpressRoute (2 circuits) | Direct Connect |

### 9.2 Subnet tiers (per AZ)

| Tier | Purpose | Example (NA AZ-a) |
|---|---|---|
| Public | ALB + WAF, NAT (egress via firewall only) | 10.10.0.0/24 |
| Private app | EKS app nodes (gateway, RAG, agents, BFFs) | 10.10.16.0/20 |
| Private GPU | EKS GPU nodes (vLLM, KServe) | 10.10.64.0/21 |
| Private data | Aurora, OpenSearch, ElastiCache, MSK | 10.10.96.0/22 |
| Endpoints | Interface endpoints: Bedrock, S3, KMS, Secrets Manager, STS, ECR, CloudWatch | 10.10.120.0/24 |

### 9.3 Capacity baseline (from the financial model; to be validated by load test)

- GPU: 16 A10-class GPUs across three regions (11,680 GPU-hours/month), N+1 per region. Per region: SLM 2 (+1 spare), embeddings + reranker 1, guardrail and verifier classifiers 1. Scales out for re-indexing and failover.
- App compute: about US$9,000/month per region base footprint (gateway, orchestration, search, cache, observability), before HA and environment multipliers.
- 500 RPS peak is about 100x the estimated business-hour average (about 5 RPS from 3.78 M queries/month); size the gateway and retrieval tier for 500 RPS with HPA and keep LLM-tier quotas reserved for AML (BR-07).

### 9.4 Cross-region rules (enforced in policy and tested in CI)

| May cross regions | Must never cross regions |
|---|---|
| Source code, container images (signed), Helm charts, OPA bundles, prompt templates without data, model weights (SLM, embeddings, reranker, ranker trained on masked data with DPO approval) | Customer PII/NPI, token-vault mappings, case data, SAR drafts, raw or redacted prompts containing customer context, embeddings of customer documents, cache entries, request logs, agent traces |
| Kill-switch flags, feature flags, masked cost and SLO aggregates | Backups and replicas outside the jurisdiction |

---

## 10. Infrastructure as Code and 11. CI/CD Pipeline

These sections are commented out in the skill. They belong to `ai-implementation-devops` (Terraform in `deploy/globalbank-sovereign-aml-ai-platform/`, workflows in `.github/`). Design-level requirements for that work:

- Terraform modules per cloud with one root per region and environment; state per region; `terraform plan` in CI only, apply after approval.
- Policy-as-code checks in CI: no resource outside the allowed region list, no public endpoints on data services, Object Lock / immutability enabled on audit buckets, CMK on every store.
- Pipeline stages: lint and type-check -> unit tests -> container build, SBOM and signing -> image and IaC scans -> **evaluation suite** for any model, prompt, agent or tool change -> **second-line MRM sign-off** (signed approval record) -> registry promotion -> ArgoCD canary per region -> automated rollback on SLO or quality regression (FR-GOV-02, BR-06).

---

## 12. Operational Model

### 12.1 SLA, SLOs and DR

| Service | SLO | Measure |
|---|---|---|
| Regional platform availability | 99.99% monthly | Synthetic probes per region |
| RAG TTFT | < 1.0 s p95 | OTel span from request to first SSE token |
| SAR draft | < 30 s p95 after assembly | Agent trace |
| Case + plan creation | < 1 min from alert | Agent trace |
| Failover to secondary model | < 10 s after breaker opens | Gateway metrics, quarterly drill |
| Kill switch | Effective in all regions < 15 min | Monthly drill |
| Egress PII alert | < 5 min | Synthetic PII canary |
| RPO / RTO | < 5 min / < 30 min | Continuous replication + quarterly restore test |

- **DR strategy**: multi-AZ active within each region; warm standby in the in-jurisdiction DR region (NA us-west-2, EU North Europe) with database replication, S3 CRR / GRS, GitOps-ready clusters scaled to minimum and GPU pools at zero with pre-pulled images. Failover is a regional runbook, never a cross-jurisdiction redirect.
- **Backup**: PostgreSQL PITR (35 days) plus daily snapshots copied to the DR region in the same jurisdiction; token vault backups encrypted with a separate CMK and restricted break-glass access.
- **Retention**: audit and case records >= 5 years after closure or the strictest regional rule; gateway logs 7 years; policy documents and AI assets life + 7 years (section 7.1 of requirements).

### 12.2 FinOps model

Monthly averages over 36 months from `financial-model-output.md` (include ramp-up; USD):

| Line | Monthly average | In "AI inference" scope? |
|---|---:|---|
| LLM inference, AML agents | 6,664 | Yes |
| LLM inference, RAG assistant (in licences line) | 25,917 | Yes |
| GPU (self-hosted SLM, embeddings, reranker, classifiers) | 16,749 | Yes |
| OCR + embeddings | 2,017 | Yes |
| **AI inference subtotal** | **51,347** | |
| App compute (HA and environment adjusted) | 58,801 | Platform |
| Observability, security, support overhead | 17,501 | Platform |
| Tooling licences (excluding RAG inference) | 50,000 | Platform |
| Storage, vector, egress | 540 | Platform |
| **Platform run cost excluding people** | **178,189** | |
| Run team (14 FTE) | 89,289 | People |

Cost levers designed in: entitlement-scoped semantic cache (> 35% hit target), cascade (SLM for classification, routing and simple answers; Sonnet for standard; Opus only for SAR drafting and flagged complex questions), prompt caching on managed endpoints, token caps on context assembly, per-app and per-user quotas, agent step/time budgets, GPU node scale-down outside business hours in each region's time zone, budget guard (alert at 80%, throttle non-critical at 100%, AML exempt).

**Budget finding**: AI inference (about US$51k/month) fits the US$120,000/month cap with room for growth. Total platform run cost excluding people (about US$178k/month) does not. G-4 / NFR-10 must say which one the cap covers (see conflicts).

### 12.3 Governance

- AI asset inventory for models, prompts, agents and tools with owner, version, purpose, risk tier and validation status; registration without an owner fails (FR-GOV-01).
- Release gate: evaluation suite + second-line MRM sign-off (FR-GOV-02, FR-GOV-03).
- EU AI Act technical documentation generated from the inventory, evaluation runs and architecture records each quarter (FR-GOV-04).
- Production monitors: officer edit and rejection rates, abstention rate, disposition override rate, retrieval drift; alert model owners on breach (FR-GOV-05).
- AI incident process and per-asset kill switch (FR-GOV-06).
- RACI: CTO office (platform), Head of Global Compliance (HITL policy, gold sets), regional MLROs (SAR approval), MRM (validation), CISO (security controls), DPOs (data flows), internal audit (assurance).

---

## 13. Architecture Decisions

| ID | Decision | Alternatives rejected | Consequence |
|---|---|---|---|
| AD-01 | Sovereign cell per jurisdiction; only code, config, non-PII artefacts and masked aggregates cross regions | Global shared platform | Three copies of the stack to operate; residency holds by construction |
| AD-02 | Supervisor is a fixed-graph state machine with budgets in code | Free ReAct planner | Less flexible for novel cases; predictable, testable, auditable |
| AD-03 | Tool registry exposes read-only tools only; credentials are read-only at the source | Write tools behind approval | No agent write path exists to abuse (BR-04) |
| AD-04 | Custom gateway with OPA policy engine and endpoint registry | Provider-native gateway features | Bank owns the control code; provider-independent failover |
| AD-05 | OpenSearch Service (AWS regions) and Azure AI Search (EU) behind one retrieval interface | One self-managed engine on both clouds | Two engines to tune; managed operations and native private endpoints |
| AD-06 | Self-hosted embeddings, reranker, classifiers and SLM on in-region GPUs | Managed embedding APIs | Fixed GPU cost; embeddings never leave the region; NFR-15 floor |
| AD-07 | Claim-ledger SAR pipeline with independent verifier and deterministic entity match | Prompt-only "do not hallucinate" | Higher latency and cost per draft; unsupported statements removed mechanically |
| AD-08 | Users pinned to home region by IdP claim | Geo-DNS routing | Travelling staff still hit their home region; no accidental cross-region processing |
| AD-09 | WORM via S3 Object Lock compliance mode / Azure locked immutability policies | Application-level append-only tables | Deletion impossible before expiry, including by administrators |
| AD-10 | Availability target met per region through multi-AZ + in-jurisdiction DR, not cross-jurisdiction failover | Cross-region active-active failover with PII | Each region needs its own DR site (gap in APAC) |

---

## Design Conflicts and Gaps

| # | Issue | Source | Design position | Owner |
|---|---|---|---|---|
| C1 | NFR-04 says "99.99% multi-region active-active", but BR-01 / NFR-05 forbid PII failover across regions. A region's customer workload cannot fail over to another jurisdiction. | Requirements | Availability is achieved per jurisdiction (multi-AZ + in-jurisdiction DR, AD-10). Cross-region active-active applies only to stateless, PII-free functions. Requirements wording should be updated. | CTO office, DPOs |
| C2 | APAC (Singapore) has no second in-jurisdiction AWS region for DR; Hong Kong as a separate region is undecided. | Q-3, C-1 | Multi-AZ only until DPO decides whether ap-east-1 (Hong Kong) can host Singapore DR or Hong Kong is its own cell. RTO < 30 min for an AZ loss is met; for a full regional loss it is not. | DPO APAC |
| C3 | The US$120,000/month cap is either AI inference (about US$51k, fits) or total platform run cost (about US$178k excluding people, does not fit). | G-4, NFR-10 vs financial model | Design treats the cap as AI inference spend and puts the budget guard on it; total platform cost is reported separately. Needs a decision. | CTO office |
| C4 | The financial model uses an availability multiplier for 99.95%, not 99.99%. | financial-model-input.json note | Infrastructure here is sized for 99.99% per region (3 AZs, warm DR); cost may rise above the model. Re-run the model after design sign-off. | FinOps |
| C5 | NFR-15 asks each region to serve "core workloads" on SLMs only; 5 A10 GPUs per region cannot carry 500 RPS of generative RAG. | NFR-15, financial model | Core workloads during total provider loss = AML agents + degraded RAG (extractive answers, SLM synthesis at reduced quotas). Define "core workloads" formally. | CTO office, Compliance |
| C6 | Claude availability on Azure in an EU data zone with a zero-retention agreement is not confirmed. | Q-2, financial model | EU primary is whichever of Foundry-hosted Claude or Azure OpenAI passes the zero-retention check; the other is secondary; the gateway refuses endpoints without attestation (FR-SOV-04). | CTO office, procurement |
| C7 | Data volumes (cases, documents, users, average RPS) come from the financial model's assumptions, not the requirements. | Algorithm report O-1 | Used as the sizing baseline; must be confirmed before the engineering plan locks capacity. | CTO office, SRE |
| C8 | G-1 says "< 2 h (-65%)" but -65% of 6.8 h is 2.4 h. | Requirements, financial-model note | Design targets < 2 h (the stricter value). | Programme sponsor |
| C9 | SAR template formats per regulator are unknown. | Q-1 | SAR agent loads a template per region from the prompt registry; templates are validated assets. | Head of Global Compliance |
| C10 | Launch target Q4 2026 has passed. | Q-6 | No design impact; phasing follows requirements section 3.3. | Programme sponsor |

## Requirements Traceability

| Requirements | Design sections |
|---|---|
| FR-ING-01 to 04 | 5 (data layer), 6.4, page 4 |
| FR-SOV-01 to 05, NFR-05, BR-01, BR-02 | 3, 5 (security), 6.1 to 6.3, 9.4, pages 6, 9, 11 |
| FR-AGT-01 to 11, BR-04, BR-05 | 5 (AI layer), 6.2, AD-02, AD-03, AD-07, page 12 |
| FR-HITL-01 to 05, BR-03 | 6.2 steps 8 to 9, page 10 |
| FR-RAG-01 to 07, BR-08 | 6.1, 6.5, page 1, page 6 |
| FR-GW-01 to 08, BR-07 | 3, 5 (gateway), 6.3, 12.2, pages 6, 11, 13 |
| FR-GOV-01 to 06 | 10/11, 12.3, page 5, page 10 |
| FR-AUD-01 to 03 | 5 (data, security), 12.1, AD-09, pages 7, 9 |
| NFR-01 to 04, NFR-14, NFR-15 | 6.5, 9, 12.1, pages 3, 8, 11 |
| NFR-06, NFR-07, NFR-08 | 3, 5 (security), page 7 |
| NFR-09, NFR-10, NFR-11 | 12.1, 12.2, 12.3, pages 10, 13 |
