# Engineering Implementation Plan: GlobalBank Sovereign Multi-Region AI Platform (AML Investigation Agents and Compliance RAG)

> **Problem statement:** [`globalbank-sovereign-aml-ai-platform-requirements.md`](globalbank-sovereign-aml-ai-platform-requirements.md) (v0.1, 2026-12-19)
> **Algorithm / model recommendation:** [`algorithm-recommendation.md`](algorithm-recommendation.md) (v0.1)
> **System design:** [`design/system-design.md`](design/system-design.md) (v0.1, 2026-12-20) · **Diagram:** [`design/architecture.drawio`](design/architecture.drawio) (13 pages)
> **Strategy / funding roadmap:** [`business-strategy-roadmap/business-strategy-roadmap.md`](business-strategy-roadmap/business-strategy-roadmap.md) with [`requirements-financial-parameters.md`](business-strategy-roadmap/requirements-financial-parameters.md) and the financial model files
> **Plan date / version:** 2026-12-20 · v0.1 (draft for review)
> **Skill:** `.agents/skills/ai-engineering-implementation-planner`
> **Status labels used:** **VERIFIED** (I ran or parsed it) · **INFERRED** (read from the documents) · **ASSUMPTION** (needs confirmation)

ID conventions: requirement IDs (G-, US-, FR-, NFR-, BR-, C-, A-, R-, Q-) are from the requirements; O- from the algorithm report; AD- and C1-C10 from the system design. This plan adds gap findings (GAP-nn), plan decisions (ADR-n, OD-n), work packages (`M<milestone>-<nn>`), tests (`T-nn`) and plan risks (`R<n>`). Task and test IDs follow the format that `.agents/skills/ai-engineering-implementation/scripts/plan_extract.py` parses.

---

## 1. Purpose and Scope

This plan turns the approved-for-review design into a staged build of three things that share one sovereign platform per region: the **Sovereign AI Gateway** (redaction, region pinning, guardrails, cache, cascade, failover, budget, audit), the **Compliance and Wealth RAG assistant**, and the **AML investigation agents** with four-eyes SAR approval. It orders the work by risk and ties each milestone to a funding gate of the strategy report, so that capital is released against evidence: Gate 0 buys the measurements that decide whether the AML benefit case is real before most of the build money is spent.

**In scope** (requirements section 3.1)
- Regional ingestion of PDFs, SWIFT MT/MX, core banking SQL records and SharePoint policies (FR-ING).
- Regional PII/PCI redaction, token vault, zero-retention routing, egress scanning (FR-SOV).
- Bounded supervisor and sub-agents for case assembly, sanctions disposition support, transaction tracing and SAR drafting, with HITL (FR-AGT, FR-HITL).
- Jurisdiction-aware hybrid RAG with citations and abstention (FR-RAG).
- Active-active regional gateway with failover, semantic cache, cascade, quotas and budget guard (FR-GW).
- AI governance, evaluation, monitoring, kill switch, EU AI Act documentation, WORM audit (FR-GOV, FR-AUD).

**Out of scope / guardrails** (each is enforced by a mechanism and a test)
| Out-of-scope item | Guardrail the build enforces | Test |
|---|---|---|
| Automatic SAR filing | No tool, API or credential can submit to a regulator; INT-06 export is only enabled for officer-approved SARs | T-25, T-35 |
| Fund movement, account closure, customer edits | Tool registry contains read-only tools only; database users and IAM roles have no write grants on source systems | T-25 |
| Replacing transaction monitoring | Alerts are consumed from INT-01 only; no alert-generation component exists | Review (M3) |
| Credit and customer risk scoring (Q-4) | No such model in the AI asset inventory; registration of a model with that purpose is refused | T-38 |
| Customer-facing chat | Gateway and BFFs accept only workforce IdP tokens (Okta / Entra ID employee tenants) | T-20 |
| Training foundation models on customer PII | No training job may read Silver/Gold PII zones; ranker trains only on in-region, DPO-approved features (OD-10) | T-51, review |
| PRC data (Q-5) | No PRC region in the allowed-region policy list | T-51 |

**Team and constraints**
- Team: **ASSUMPTION** 35 FTE build team for about 12 months (414 FTE-months, financial model DEL-01), delivered 70% India offshore and 30% UK onshore; run team 14 FTE from go-live. No confirmed team size or start date exists (Q-6).
- Clouds and regions fixed by C-1: AWS (NA us-east-1 / us-west-2, APAC ap-southeast-1), Azure (EU Germany West Central / North Europe).
- Budget: 12-month TCO US$9.39M released in four gates (strategy 3J); inference cap US$120k/month with its scope undecided (OD-3).
- Forbidden: `claude-fable-5-2` (needs 30-day retention, conflicts with FR-SOV-04); any model endpoint without a zero-retention attestation; static cloud keys.

---

## 2. Inputs and Inventory

| Input | Path | Version/date | Notes |
|---|---|---|---|
| Requirements | `docs/globalbank-sovereign-aml-ai-platform-requirements.md` | v0.1, 2026-12-19 | 49 FRs, 15 NFRs, 8 BRs, 6 open questions. Draft, not yet signed off |
| Algorithm report | `docs/algorithm-recommendation.md` | v0.1 | Rank 1 per component (7.1 to 7.6); O-1 to O-6 open; medium confidence on numeric targets |
| System design | `docs/design/system-design.md` | v0.1, 2026-12-20 | 12 sections, AD-01 to AD-10, conflicts C1 to C10 |
| Diagram | `docs/design/architecture.drawio` | 2026-12-20, 13 pages | Script-generated; not previewed visually |
| Diagram inventory | `docs/design/diagram-inventory.md` | 2026-12-20 | Output of `drawio_inventory.py` |
| Strategy roadmap | `docs/business-strategy-roadmap/business-strategy-roadmap.md` | 2026-12-20 | Gates 0 to 3 with kill switches; indicative, not for funding approval |
| Financial parameters | `docs/business-strategy-roadmap/requirements-financial-parameters.md` | 2026-12-20 | Parameter register with GIVEN/ASSUMED basis; 3 input inconsistencies |
| Financial model | `financial-model-input.json`, `financial-model-output.md` | 2026-12-20 | Planning figures only |
| IaC / pipelines | `deploy/globalbank-sovereign-aml-ai-platform/` | n/a | **VERIFIED:** contains only `README.md`. No Terraform, Helm or workflows exist for this app |
| Engineering profile | none | n/a | Mono-repo conventions in `CLAUDE.md` apply |

**Diagram inventory summary** (from `scripts/drawio_inventory.py`, **VERIFIED**: script run on 2026-12-20; XML also parsed for unique IDs and valid `parent`/`source`/`target` references, 0 problems)

| Page | View | Components | Edges | Script issues |
|---|---|:-:|:-:|---|
| 1 | Logical Architecture | 55 | 11 | 0 |
| 2 | Infrastructure (Multi-Region Sovereign Cells) | 38 | 5 | 0 |
| 3 | Infrastructure (Region Detail, NA / AWS) | 43 | 11 | 0 |
| 4 | Data Architecture | 38 | 8 | 0 |
| 5 | MLOps / LLMOps CI-CD Pipeline | 21 | 10 | 0 |
| 6 | Model Serving & Sovereign AI Gateway | 25 | 16 | 0 |
| 7 | Security & Governance | 27 | 6 | 0 |
| 8 | Monitoring & Operations | 24 | 3 | 0 |
| 9 | Data Lineage & Privacy Governance | 24 | 17 | 0 |
| 10 | AI Governance, Safety & HITL | 24 | 18 | 0 |
| 11 | Resilience, HA & Multi-Provider Fallback | 29 | 14 | 0 |
| 12 | Multi-Agent Orchestration & Tool Execution | 25 | 21 | 0 |
| 13 | FinOps & Semantic Cache Cost Optimisation | 35 | 12 | 0 |

Limits: the script reads structure, not layout. **No human visual check was done**, and the drawio MCP server was not connected when the file was produced, so overlapping shapes, edge routing and less common Azure icon paths are unverified (GAP-21). The script's icon column reads 0 because it counts only unlabelled shapes; pages 2 and 3 do contain about 70 native AWS `resourceIcon` cells (VERIFIED by grep) (GAP-22).

---

## 3. Requirement-to-Design Traceability

Diagram pages: p1 logical, p2 cells, p3 NA detail, p4 data, p5 CI/CD, p6 serving/gateway, p7 security, p8 monitoring, p9 lineage/privacy, p10 governance/HITL, p11 resilience, p12 agents, p13 FinOps. Milestone = where the requirement is first met in the pilot region; scale-out to all regions is M6.

| Req ID | Requirement (short) | Source § | Design component(s) | Diagram page | Model / rule | Milestone | Test ID(s) | Coverage |
|---|---|---|---|---|---|---|---|---|
| FR-ING-01 | Ingest PDFs, SWIFT, SQL, SharePoint in origin region | 5.1 | Ingestion jobs, Bronze/Silver/Gold zones, MSK/Event Hubs | p4, p9 | Deterministic | M2 (policies), M3 (case data) | T-08, T-05 | Full |
| FR-ING-02 | Tag records/chunks with region, jurisdiction, classification, access | 5.1 | Tagger in ingestion; index schema | p4, p9 | Rules | M2 | T-08 | Full |
| FR-ING-03 | Parse MT103/MT202, pacs/camt; quarantine malformed | 5.1 | SWIFT parser service | p4 | Deterministic parser | M3 | T-07 | Full |
| FR-ING-04 | Policy update within 24 h; retire superseded | 5.1 | Change-notification ingestion, `status=superseded`, cache invalidation | p4 | Rules | M2 | T-09 | Full |
| FR-SOV-01 | Redact PII/PCI/NPI before any embedding or LLM call | 5.2 | Redaction service (Presidio + validators) | p6, p9 | NER + regex + checksums | M1 | T-01, T-05 | Full |
| FR-SOV-02 | In-region token vault; re-identify only in-region for entitled users | 5.2 | Token vault service, UI re-identification | p9 | Rules (ABAC) | M1 | T-02 | Full |
| FR-SOV-03 | Block routing of customer data to an out-of-region endpoint | 5.2 | Gateway OPA region policy | p6, p11 | Policy | M1 | T-03, T-04 | Full |
| FR-SOV-04 | Only zero-retention, no-training endpoints | 5.2 | Endpoint registry with attestation | p6 | Policy | M1 | T-03 | Full (blocked by OD-6 in EU) |
| FR-SOV-05 | Egress PII scanning, alert DPO/SOC < 5 min | 5.2 | Egress proxy scanner, firewall, SIEM forwarder | p7, p9 | Pattern scan | M1 | T-06 | Full |
| FR-AGT-01 | Supervisor creates case + plan < 1 min, budget 50 steps / 10 min | 5.3 | Supervisor state machine, budget enforcer | p12 | Fixed graph (AD-02) | M3 | T-24 | Full |
| FR-AGT-02 | Registered, read-only tools only; no write capability | 5.3 | Tool registry, read-only credentials | p12, p7 | Policy (AD-03) | M3 | T-25 | Full |
| FR-AGT-03 | Assemble case file (profile, accounts, tx, prior alerts/SARs, KYC) | 5.3 | Case Assembly node, read-only connectors | p12, p4 | Deterministic | M3 | T-26 | Full |
| FR-AGT-04 | Screen all parties with the existing engine | 5.3 | Sanctions Agent, INT-04 adapter | p12 | Existing engine | M4 | T-27 | Full |
| FR-AGT-05 | Propose disposition with reasons; true/needs-review to human | 5.3 | LightGBM ranker + SHAP + LLM explanation, analyst queue | p12, p10 | LightGBM (7.2 Rank 1); baseline engine score | M4 | T-28, T-35 | Partial: depends on labels (OD-10) |
| FR-AGT-06 | Transaction graph + typology flags | 5.3 | Tracing Agent (NetworkX + rules) | p12 | Rules (7.3 Rank 1) | M4 | T-29 | Full |
| FR-AGT-07 | Every finding cites records | 5.3 | Citation model in findings schema | p12 | Rule | M4 | T-30 | Full |
| FR-AGT-08 | SAR narrative in regulator structure from cited evidence | 5.3 | SAR Agent: claim ledger, section-wise drafting, regional templates | p12 | `claude-opus-5-5` (7.4 Rank 1) | M4 | T-31, T-33 | Partial: templates unknown (OD-7) |
| FR-AGT-09 | Exclude unsupported statements | 5.3 | Independent verifier + deterministic entity match | p12, p10 | Verifier tier + rules (AD-07) | M4 | T-32 | Full |
| FR-AGT-10 | Show full agent trace | 5.3 | Langfuse traces, trace view in workbench, WORM | p8, p12 | n/a | M3 | T-34 | Full |
| FR-AGT-11 | Stop and hand over on budget/error/missing data | 5.3 | Budget enforcer, hand-over node | p12 | Rule | M3 | T-24 | Full |
| FR-HITL-01 | Officer approval before SAR export | 5.4 | Officer Review Console, export gate | p10 | Rule | M4 | T-35 | Full |
| FR-HITL-02 | Analyst confirms every disposition | 5.4 | Analyst Workbench confirmation queue | p10 | Rule | M4 | T-35 | Full |
| FR-HITL-03 | Record decision: user, time, diff, rationale | 5.4 | Decision log in case store + WORM | p10, p9 | n/a | M4 | T-35, T-36 | Full |
| FR-HITL-04 | Four-eyes (preparer cannot approve) | 5.4 | Approval policy (OPA) | p10 | Rule | M4 | T-35 | Full |
| FR-HITL-05 | "AI-generated, requires review" label | 5.4 | UI component | p10 | n/a | M4 | T-35 | Full |
| FR-RAG-01 | Hybrid dense-sparse retrieval over regional index | 5.5 | Retriever, OpenSearch / AI Search | p1, p6 | BM25 + BGE-M3, RRF, bge-reranker (7.1 Rank 1) | M2 | T-10 | Full |
| FR-RAG-02 | Role/region/jurisdiction RLS before ranking | 5.5 | Filter-in-query retriever, ABAC claims | p6, p9 | Policy | M2 | T-11 | Full |
| FR-RAG-03 | Citations with passage and version | 5.5 | Prompt assembly, citation renderer | p1 | n/a | M2 | T-10 | Full |
| FR-RAG-04 | Abstain when no authorised source | 5.5 | Score threshold + claim verifier | p6 | Calibrated threshold | M2 | T-12 | Full |
| FR-RAG-05 | SSE streaming, TTFT < 1 s p95 | 5.5 | Assistant BFF, latency budget (design 6.5) | p6 | n/a | M2 (1.2 s gate), M6 (1.0 s) | T-15 | Full |
| FR-RAG-06 | State jurisdiction; warn on conflicting sources | 5.5 | Jurisdiction conflict detector | p1 | Rule + LLM | M2 | T-13 | Full |
| FR-RAG-07 | No client-specific recommendations | 5.5 | Suitability-request classifier, refusal template | p6 | Classifier | M2 | T-14 | Full |
| FR-GW-01 | Active-active NA/EU/APAC, route to data region | 5.6 | Home-region routing by IdP claim (AD-08) | p2, p11 | Rule | M3 | T-23 | Full (see GAP-01) |
| FR-GW-02 | Primary -> secondary -> SLM failover per region | 5.6 | Circuit breakers, endpoint chain | p6, p11 | Rule | M1 | T-04 | Full |
| FR-GW-03 | OIDC auth, per-app and per-user quotas | 5.6 | API gateway (Kong/APIM-class) + AI gateway quotas | p6, p7 | n/a | M1 | T-20 | Full |
| FR-GW-04 | Log caller, model, tokens, latency, cost, cache, redaction | 5.6 | Request logger -> WORM + OTel | p6, p8 | n/a | M1 | T-21 | Full |
| FR-GW-05 | Input/output guardrails on every call | 5.6 | Injection classifier, content-safety, PII-leak scan | p6, p7 | Prompt-Guard-class classifier | M1 | T-22 | Full |
| FR-GW-06 | Entitlement-scoped semantic cache, > 35% hit | 5.6 | ElastiCache Valkey / Redis Enterprise | p6, p13 | Similarity >= ~0.95 | M2 (isolation), M6 (hit rate) | T-16, T-17 | Full |
| FR-GW-07 | Cascade to cheapest adequate model | 5.6 | Cascade router | p13 | Rule-based tiers | M6 | T-18, T-17 | Full |
| FR-GW-08 | Budget: alert 80%, throttle non-critical 100%, AML exempt | 5.6 | Budget guard | p13 | Rule | M6 | T-19 | Full (cap scope OD-3) |
| FR-GOV-01 | Inventory of models, prompts, agents, tools | 5.7 | AI asset inventory, MLflow + Git catalogue | p5, p10 | n/a | M4 | T-38 | Full |
| FR-GOV-02 | No production without evaluation + 2nd-line sign-off | 5.7 | CI release gate with signed MRM approval | p5, p10 | n/a | M4 | T-39 | Full |
| FR-GOV-03 | Evaluation suite categories incl. bias | 5.7 | Evaluation service | p5, p10 | RAGAS, promptfoo-class harness | M1 (harness), M4 (all categories) | T-40 | Full |
| FR-GOV-04 | EU AI Act technical documentation | 5.7 | Documentation generator from inventory + eval runs | p10 | n/a | M5 | T-41 | Full |
| FR-GOV-05 | Quality and drift monitoring with alerts | 5.7 | Drift monitors (edit/rejection rates, PSI, abstention) | p8, p10 | Statistical monitors | M5 | T-42 | Full |
| FR-GOV-06 | Incident reporting; kill switch < 15 min | 5.7 | Global flag service, per-asset kill switch | p10, p11 | n/a | M4 | T-43 | Full |
| FR-AUD-01 | Record everything in-region | 5.8 | Audit logger, regional WORM | p7, p9 | n/a | M1 | T-36, T-05 | Full |
| FR-AUD-02 | Tamper-evident WORM (SEC 17a-4) | 5.8 | S3 Object Lock compliance / Azure locked immutability (AD-09) | p7 | n/a | M1 | T-36, T-51 | Full |
| FR-AUD-03 | Auditor export of a case or answer | 5.8 | Audit portal export | p10 | n/a | M4 | T-37 | Full |
| NFR-01 | TTFT < 1.0 s p95 | 6 | Latency budget, parallel pre-processing, reranker deadline | p6 | n/a | M6 | T-15 | Full |
| NFR-02 | SAR draft < 30 s after assembly | 6 | Parallel section drafting | p12 | n/a | M4 | T-33 | Full |
| NFR-03 | 100,000 employees; 500 peak RPS | 6 | HPA on gateway and retrieval; quotas | p3, p6 | n/a | M6 | T-15 | Full |
| NFR-04 | 99.99%; RPO < 5 min; RTO < 30 min | 6 | Multi-AZ + in-jurisdiction warm DR (AD-10) | p3, p11 | n/a | M6 | T-44 | **Gap**: APAC regional loss (GAP-02); wording (GAP-01) |
| NFR-05 | 0 cross-border PII; masked replicas only | 6 | Sovereign cells, region policy, egress control | p2, p9 | Policy | M1 | T-05, T-51 | Full |
| NFR-06 | Regional IdPs, OIDC, RBAC/ABAC, MFA | 6 | Okta / Entra ID, OPA | p7 | n/a | M1 | T-20, T-11 | Full |
| NFR-07 | AES-256 CMK per region; TLS 1.3; mTLS | 6 | KMS / Managed HSM, mesh mTLS | p7 | n/a | M1 | T-45, T-51 | Full |
| NFR-08 | Regulatory regimes (GDPR, EU AI Act, SR 11-7, 17a-4, ...) | 6 | Governance stack, DPIA, documentation | p7, p10 | n/a | M6 | T-52, T-41 | Partial: mapping not yet written |
| NFR-09 | Retention >= 5 years after closure; WORM | 6 | WORM retention policies | p7 | n/a | M1 | T-36 | Full |
| NFR-10 | <= US$120k/month; cache > 35%; -40% per request | 6 | Cache, cascade, budget guard, FinOps dashboards | p13 | n/a | M6 | T-17, T-19 | Partial: cap scope (OD-3), baseline cost undefined |
| NFR-11 | Faithfulness >= 0.95; SAR acceptance >= 80%; 100% human-confirmed dispositions | 6 | Evaluation service, HITL | p10 | n/a | M5 (pilot), M6 | T-10, T-31, T-35, T-49 | Full |
| NFR-12 | WCAG 2.1 AA | 6 | Web UI | p1 | n/a | M6 | T-46 | Full |
| NFR-13 | Assembled case in <= 2 clicks | 6 | Workbench alert deep link | p1 | n/a | M4 | T-47 | Full |
| NFR-14 | End-to-end tracing; dashboards; alerts < 2 min | 6 | OTel, Mimir, Loki, Tempo, Grafana, Langfuse, Alertmanager | p8 | n/a | M1 (base), M6 | T-48 | Full |
| NFR-15 | Each region serves core workloads on SLMs only | 6 | KServe + vLLM SLM tier, degraded modes | p6, p11 | SLM 7-8B (O-2) | M6 | T-50 | **Gap**: "core workloads" undefined; 5 GPUs cannot carry 500 RPS (GAP-06) |

**Business rules** (each maps to the FRs above; listed so the extractor sees them)

| Req ID | Rule | Implemented by | Test ID(s) |
|---|---|---|---|
| BR-01 | Data never leaves region; failover in-region | FR-SOV-03, FR-GW-02 | T-03, T-04, T-05 |
| BR-02 | No unredacted PII to any model | FR-SOV-01 | T-01, T-05 |
| BR-03 | Officer approval under four-eyes for every SAR | FR-HITL-01, FR-HITL-04 | T-35 |
| BR-04 | Agents read-only; cannot file, pay or close | FR-AGT-02 | T-25 |
| BR-05 | Unsupported statements excluded | FR-AGT-09 | T-32 |
| BR-06 | No release without evaluation and second-line validation | FR-GOV-02 | T-39 |
| BR-07 | AML protected from budget throttling | FR-GW-08 | T-19 |
| BR-08 | RAG answers only from authorised sources | FR-RAG-04 | T-12 |

**Diagram components with no requirement.** Checked against the design's component inventory (section 5) and the diagram inventory (INFERRED, matched by meaning). None is unjustified. Four are justified only indirectly and are noted so nobody adds scope around them:
- CDN for static assets (p1): supports the web UI (section 3.1); must never cache API responses.
- Direct Connect / ExpressRoute (p3): carries INT-02, INT-03, INT-04, INT-05.
- Global FinOps roll-up (p2, p13): supports NFR-10; holds masked aggregates only (design 9.4).
- MLflow per region (p5): supports FR-GOV-01 and the ranker lifecycle.

---

## 4. Gaps, Conflicts and Corrections to the Inputs

Severity: **H** = build would be wrong or a requirement unmet; **M** = fragile, costly or ambiguous; **L** = hygiene. Every H finding is an open decision in section 5.2 with a milestone deadline.

### 4.1 Requirements ↔ design

| ID | Sev | Source | Finding (quote both sides) | Resolution / who approves | Milestone |
|---|:-:|---|---|---|---|
| GAP-01 | H | NFR-04 vs BR-01, NFR-05; design C1 | NFR-04: "99.99% multi-region active-active". BR-01: "Customer data never leaves its region; failover stays in-region." A region's customer workload cannot fail over to another jurisdiction | Plan builds 99.99% per jurisdiction (multi-AZ + in-jurisdiction DR, AD-10); cross-region active-active only for PII-free functions. Requirements wording to change. CTO office + DPOs (OD-1) | M0 |
| GAP-02 | H | C-1, Q-3; design C2 | Design: APAC DR "Multi-AZ only; second site pending Q-3". NFR-04: "RTO < 30 min" for the platform | AZ loss is covered; full Singapore regional loss is not. DPO APAC decides whether ap-east-1 may host DR or Hong Kong is its own cell (OD-2). Until then, APAC go-live carries a documented exception | M0 |
| GAP-03 | H | G-4 / NFR-10 vs strategy 3B; design C3 | NFR-10: "≤ US$120,000/month". Strategy: AI inference about $57k/month at month 24, "total platform run cost is about $318k per month". Design: $51k inference vs $178k platform excluding people (36-month averages) | Budget guard is built on AI inference spend (LLM + self-hosted GPU + OCR/embeddings). CTO office/CFO confirm (OD-3) | M0 |
| GAP-04 | M | G-1; strategy BIZ-03; design C8 | G-1: "6.8 h → < 2 h (−65%)". −65% of 6.8 h = 2.4 h. Strategy break-even: 36% reduction (4.3 h) | Engineering target < 2 h; benefit case uses 2.4 h; Gate 2 kill threshold uses < 36%. Sponsor confirms (OD-4) | M0 |
| GAP-05 | H | Strategy section 0 and E.1 | "12,000 cases x 6.8 h = 81,600 h/month exceeds the capacity of 450 analysts (63,000 h/month)" | Either volume, headcount or the 6.8 h baseline is wrong. Measured in M0-02; capacity sizing (load tests, queue sizing) uses 12,000 until then. Head of Compliance Operations (OD-5) | M0 |
| GAP-06 | M | NFR-15; design C5 | NFR-15: "Each region can serve core workloads using only self-hosted SLMs". Design: "5 A10 GPUs per region cannot carry 500 RPS of generative RAG" | "Core workloads" defined as AML agents plus extractive RAG with SLM synthesis at reduced quota. CTO office + Compliance (OD-9) | M2 |
| GAP-07 | H | Q-1; design C9 | FR-AGT-08 AC: "the narrative follows the FinCEN SAR narrative structure". SAR formats for NCA/FIU, STRO, JFIU are unknown (Q-1) | Templates are validated assets in the prompt registry; pilot region template needed by M4. Head of Global Compliance (OD-7) | M0 (pilot), M6 (others) |
| GAP-08 | H | Q-2; design C6 | FR-SOV-04 requires zero-retention endpoints. "Claude availability on Azure in an EU data zone with a zero-retention agreement is not confirmed" | Gateway refuses endpoints without attestation; EU primary is whichever endpoint passes. Strategy Gate 0 kill switch: "no zero-retention model is approved in any region". CTO office + procurement (OD-6) | M0 |
| GAP-09 | M | Q-6; design C10 | "Target launch Q4 2026" vs document date 2026-12-19 | Plan uses months from programme start (strategy gate months). Sponsor sets the date (OD-13) | M0 |
| GAP-10 | M | Requirements 3.1 vs repo conventions | Requirements need a "Streaming web UI". Repo conventions cover Python apps only (Gradle `monorepo.python-app`) | ADR-8 proposes `web/` inside the app folder with an npm build; CTO office confirms (OD-14) | M0 |
| GAP-11 | M | INT-06 | INT-06 "Approved SAR export" to case management; no API, format or owner given | Interface contract to be agreed with case-management owners (OD-15). Export is a stub until then | M3 |
| GAP-12 | L | FR-GW-01 vs NFR-04 | FR-GW-01 (active-active) is "Should"; NFR-04 (active-active) is "Must" | Resolved by GAP-01 wording change; no build impact | M0 |

### 4.2 Model report ↔ design

| ID | Sev | Source | Finding (quote both sides) | Resolution / who approves | Milestone |
|---|:-:|---|---|---|---|
| GAP-13 | H | Algorithm 5, O-3, O-4; strategy Gate 1 conditions | Algorithm: "RAG: no gold set exists yet"; ranker needs "at least about 2 years of analyst dispositions per region". Design assumes a trained LightGBM ranker | Gate 0 builds gold sets and inspects labels (M0-05, M0-06). If labels are unusable, the sanctions agent ships with the engine score baseline (7.2 Rank 3) in shadow while labels accrue via FR-HITL-03. Compliance + DPOs (OD-10, OD-11) | M0 |
| GAP-14 | M | Algorithm O-2; design 3 | SLM "candidate chosen by benchmark (O-2)"; no approved open-weight model list or licence policy | Benchmark in M2-07 on the gold sets; MRM and CISO approve provenance (OD-6) | M2 |
| GAP-15 | M | Algorithm O-5 | "Which attributes (e.g. nationality) may be used as sanctions-matching features without creating unlawful discrimination" | Feature list approved by Legal/MRM/DPOs before ranker training; bias tests in T-28 (OD-10) | M1 |
| GAP-16 | M | Algorithm O-6; design 12.1 | Design keeps DR GPU pools "at zero with pre-pulled images"; O-6 asks whether RPO/RTO applies to the GPU tier | Default: RTO for the SLM tier is best effort (node start about 10-15 min, ASSUMPTION); data tier meets RPO/RTO. SRE confirms (OD-12) | M6 |
| GAP-17 | L | Design 6.1 step 8 | Verifier is "`claude-haiku-5-5` or NLI model" | Chosen by evaluation in M2-04 (accuracy vs latency inside the 1 s budget) | M2 |
| GAP-18 | L | Strategy Gate 1 vs NFR-01 | Gate 1: "TTFT p95 < 1.2 s in one region"; NFR-01: "< 1.0 s p95" | Not a conflict: 1.2 s is the intermediate gate; 1.0 s is the M6 exit criterion | n/a |

### 4.3 Design ↔ diagram

| ID | Sev | Source | Finding | Resolution / who approves | Milestone |
|---|:-:|---|---|---|---|
| GAP-19 | L | Design 7 vs inventory | All 13 pages claimed by the design exist; all ten mandatory views are covered; 0 unlabelled edges, 0 isolated components, 0 broken references (VERIFIED) | None | n/a |
| GAP-20 | L | Design 9 vs p2/p3 | Only the NA cell has a detail page (p3). EU (Azure) and APAC have no detail pages, so their subnet and endpoint layout exists only in design table 9.1 | Add EU detail page before M3-01 (Azure Terraform). Architect | M3 |
| GAP-21 | L | Design 8 deviation | Diagram never previewed; Azure icon paths (AI Search, Private Link, Azure OpenAI) unverified | Open in draw.io, fix routing, confirm icons with drawio MCP `search_shapes`. Architect | M0 |
| GAP-22 | L | `drawio_inventory.py` | Icons column reads 0 although pages 2-3 have about 70 AWS `resourceIcon` cells: the script's `is_icon()` excludes labelled icons | Tooling fix proposed to the skill owner; no design impact | Backlog |
| GAP-23 | L | `plan_extract.py` | Requirement regex `^(BR\|FR\|NFR\|...)-?\d+$` does not match area-prefixed IDs such as `FR-ING-01`, so `trace` will miss all 49 FRs (BR and NFR IDs are matched) | Update the regex to `^(BR\|FR\|NFR\|REG\|GR\|AC\|KPI)(-[A-Z]+)?-?\d+$` (and the in-text pattern). Owner: skill maintainer. Until then, tester checks FR coverage with `grep -o "FR-[A-Z]*-[0-9]*"` | M0 |

### 4.4 Design ↔ IaC / pipeline

| ID | Sev | Source | Finding | Resolution / who approves | Milestone |
|---|:-:|---|---|---|---|
| GAP-24 | M | `deploy/globalbank-sovereign-aml-ai-platform/` | VERIFIED: README only. Every infrastructure component on p2, p3, p6 and p11 is "not yet in IaC" | IaC built in M0-09, M1, M3-01, M6-04 by devops; plan only until approval | M0-M6 |
| GAP-25 | M | Financial model note; design C4 | Model uses SLA multiplier 1.8 ("99.95% ... to avoid double counting"); design sizes for 99.99% per region with warm DR | Re-run the model with the bill of materials from M0-10. FinOps | M0 |
| GAP-26 | L | Strategy 3B vs design 12.2 | $318k/month (month 24, incl. 14-FTE run team) vs $178k/month (36-month average, excl. people) | Different bases, not a contradiction; FinOps dashboards report both | n/a |

### 4.5 Required edits to input documents (the plan does not edit them)

| Document | Edit | Approver |
|---|---|---|
| Requirements NFR-04, FR-GW-01 | "99.99% per jurisdiction; active-active across regions only for PII-free functions" (GAP-01) | CTO office, DPOs |
| Requirements G-1 | One target, or state both (engineering < 2 h; benefit 2.4 h) (GAP-04) | Programme sponsor |
| Requirements G-4 / NFR-10 | State what the US$120k cap covers (GAP-03) | CTO office, CFO |
| Requirements NFR-15 | Define "core workloads" (GAP-06) | CTO office, Compliance |
| Requirements section 10 / 13 | Record answers to Q-1, Q-2, Q-3, Q-6 | Owners in requirements section 13 |
| Requirements section 7 or 10 | Append `requirements-financial-parameters.md` once agreed (strategy step 0) | Programme sponsor |
| Design 9.1, p2 | APAC DR row once OD-2 is decided; EU detail page (GAP-20) | Architect |
| Financial model | Re-run with 99.99% sizing and measured baseline (GAP-05, GAP-25) | FinOps |

---

## 5. Decisions

### 5.1 Architecture decisions (ADR)

These add to the design's AD-01 to AD-10 and do not change them.

| ID | Decision | Options considered | Why | Consequence |
|---|---|---|---|---|
| ADR-1 | One app `apps/globalbank-sovereign-aml-ai-platform/`, Python package `globalbank_sovereign_aml_ai_platform` with one subpackage per service; one image whose entry point is chosen by `SERVICE` env var | One app per service; one image per service | Mono-repo rule "one use case = one folder"; one version, one lock file, shared models; same pattern as the churn app | All services release together until a split is justified; image is larger |
| ADR-2 | Build order: gateway + redaction + audit first, then RAG, then AML agents | AML first (highest benefit) | Both use cases depend on the gateway; gateway and RAG deliver value even if AML is delayed (strategy step 2); riskiest controls (residency) tested earliest | AML benefit starts month 9 at the earliest (financial model assumption) |
| ADR-3 | Services on Python 3.12 + FastAPI; supervisor on LangGraph; LiteLLM used as a **library** inside the gateway behind the bank's own policy layer | LiteLLM proxy as-is; Kong AI plugins | Policy (region, attestation, budget) must be bank code tested by MRM (AD-04); LangGraph gives a fixed graph with checkpoints | Bank owns upgrades of LiteLLM and LangGraph versions; both pinned |
| ADR-4 | `Retriever` interface with two adapters (OpenSearch, Azure AI Search) and one shared conformance test suite | One engine everywhere | AD-05 accepted two engines; a conformance suite stops behaviour drift between regions | Every retrieval change runs the suite on both engines |
| ADR-5 | Gold sets and evaluation data never in Git; Git holds manifests (IDs, hashes, versions); data lives in the region's evaluation bucket | Gold sets in repo | SAR gold sets contain case data (residency); policy sets are versioned with the corpus | Evaluation CI jobs run inside each region's runner |
| ADR-6 | Dev uses synthetic data only; staging uses masked data; real data only in the in-region pre-production enclave with DPO approval | Masked data in dev | Lowest residency risk; requirements section 14 accepts phases on "synthetic and masked data" | Synthetic SWIFT/KYC generators are a work package (M1-12) |
| ADR-7 | Policy as code: OPA/Rego bundles in `policy/` inside the app, tested with `opa test` in CI, signed and distributed per region | Policy in application code | One policy language for gateway, RAG, case and approval rules; reviewable by MRM | Rego skills needed in the team |
| ADR-8 | Web UI as a React + TypeScript SPA in `apps/globalbank-sovereign-aml-ai-platform/web/`, built with npm and wired into Gradle as an exec task (pending OD-14) | Separate repo; server-rendered UI | Keeps the use case in one folder; SSE streaming and WCAG tooling are mature in React | Gradle convention plugin does not cover it; a CI job is added |
| ADR-9 | Every capability ships behind a per-region feature flag with modes `off`, `shadow`, `assist`; the kill switch is the same flag service | Deploy-time toggles | FR-GOV-06 (< 15 min) and shadow-mode pilots need runtime control | Flag service is a tier-0 dependency; it fails closed (`off`) |
| ADR-10 | Pilot region default NA (us-east-1) | EU (journey 1) | Bedrock Claude availability is the most certain (GAP-08); FinCEN structure is named in FR-AGT-08 AC; AWS Terraform reused for APAC | EU journey is proven in M6; confirm in OD-8 |

### 5.2 Open decisions (OD)

| ID | Decision needed | Owner | Default if no answer | Needed by (milestone) | Blocks |
|---|---|---|---|---|---|
| OD-1 | Availability wording: per jurisdiction vs cross-region (GAP-01) | CTO office, DPOs | 99.99% per jurisdiction | M0 | M6-04 |
| OD-2 | APAC DR site / Hong Kong cell (GAP-02, Q-3) | DPO APAC | Multi-AZ only, documented exception for regional loss | M0 | APAC go-live (M7) |
| OD-3 | Scope of the US$120k cap (GAP-03) | CTO office, CFO | AI inference spend | M0 | M6-02 |
| OD-4 | G-1 target (GAP-04) | Programme sponsor | < 2 h engineering; 2.4 h benefit; < 36% kill | M0 | Gate 2 criteria |
| OD-5 | Case volume and analyst headcount reconciliation (GAP-05) | Head of Compliance Operations | 12,000 cases/month for sizing | M0 | Load-test profile, benefit case |
| OD-6 | Approved managed and open-weight models per region with zero retention (GAP-08, GAP-14, Q-2, O-2) | CTO office, procurement, MRM, CISO | Bedrock Claude (NA, APAC); EU per attestation; SLM from benchmark | M0 (managed), M2 (SLM) | M1-05 endpoint registry; Gate 0 kill switch |
| OD-7 | SAR templates per regulator (GAP-07, Q-1) | Head of Global Compliance | FinCEN for the pilot region | M0 (pilot), M6 (others) | M4-04 |
| OD-8 | Pilot region (ADR-10) | Steering Committee | NA | M0 | M3-M5 |
| OD-9 | Definition of "core workloads" under SLM-only operation (GAP-06) | CTO office, Compliance | AML agents + extractive RAG | M2 | M6-03 |
| OD-10 | Disposition labels usable in-region; allowed sanctions features (GAP-13, GAP-15, O-3, O-5) | Compliance, DPOs, Legal, MRM | Baseline engine score in shadow; no nationality features | M1 | M4-02 |
| OD-11 | Gold set ownership and labelling capacity (O-4) | Head of Global Compliance, MRM | Compliance SMEs, 2 per jurisdiction, 4 weeks | M0 | M1-02, M3-03 |
| OD-12 | RPO/RTO scope for the GPU tier (GAP-16, O-6) | SRE lead, CTO office | Data tier only | M6 | M6-04 |
| OD-13 | Team size, start date, launch date (GAP-09, Q-6) | Programme sponsor | 35 FTE, months relative to start | M0 | Calendar conversion |
| OD-14 | UI stack and location (GAP-10) | CTO office | ADR-8 | M0 | M2-06 |
| OD-15 | INT-06 export contract (GAP-11) | Case-management system owner | File export of signed PDF + JSON, manual upload | M3 | M4-06 |

---

## 6. Component Build Specs

One row per buildable component, deployed per region unless marked global. Sizes: S < 20 pd, M 20-60 pd, L > 60 pd (person-days, ASSUMPTION).

| Component | Purpose | Tech / service | Inputs → outputs | Data stores | Key behaviours & edge cases | Owner role | Size | Acceptance |
|---|---|---|---|---|---|---|:-:|---|
| Redaction service (p6, p9) | Remove PII/PCI/NPI before embedding or LLM | Presidio, spaCy/transformer NER (multilingual), regex + checksum validators | Text + region → redacted text + token map | Token vault | Fail closed (no redaction = no model call); IBAN, card Luhn, national IDs per region; latency ≤ 60 ms p95 with injection check in parallel | developer | M | T-01, T-05 |
| Token vault (p9) | Hold token-to-value mapping in-region | PostgreSQL, CMK envelope encryption, Vault service API | Token map → token IDs; re-identify on entitled request | Token vault DB | Only the Vault service may read; re-identification needs `home_region` = data region and role entitlement | developer | S | T-02 |
| Sovereign AI Gateway (p6) | Single path to any model | FastAPI + LiteLLM library + OPA sidecar | OpenAI-compatible request + headers (`x-data-region`, `x-use-case`) → streamed completion | Endpoint registry, request log, cache | Region policy, zero-retention attestation, circuit breakers (30 s errors → open; switch < 10 s), quotas, cascade, budget guard, request logging; refuses unknown use case | developer | L | T-03, T-04, T-18-T-22 |
| Guardrails (p6, p7) | Injection detection; output safety and PII-leak scan | Prompt-Guard-class classifier on vLLM; content-safety rules | Prompt/output → allow / flag / block + reason | none | Documents and SWIFT free text are wrapped as quoted data; flagged content never becomes instructions | developer + AI | M | T-22 |
| Semantic cache (p6, p13) | Reuse verified answers | ElastiCache Valkey / Azure Cache for Redis Enterprise | Embedding + entitlement scope → cached answer | Cache | Key includes role, region, jurisdiction set, corpus version; similarity ≥ ~0.95 (tuned); AML outputs never cached; invalidation on corpus version change | developer | S | T-16, T-17 |
| Self-hosted model serving (p6) | SLM, embeddings, reranker, classifiers, verifier, ranker | KServe + vLLM on A10G-class GPU pools; ONNX runtime for LightGBM | Requests → inferences | Model registry | Pinned model versions; readiness gates; GPU scale-down outside business hours; SLM-only mode | devops + AI | M | T-04, T-50 |
| Policy ingestion pipeline (p4) | Keep the regional corpus current | SharePoint Graph change notifications, parser, chunker (300-600 tokens + parent), tagger, embedder | Documents → indexed chunks | Bronze/Silver/Gold, index | Superseded versions excluded within 24 h (target < 1 h); cache invalidation; failed docs quarantined | data + developer | M | T-08, T-09 |
| Retrieval (p6) | Hybrid search with RLS before ranking | `Retriever` interface, OpenSearch / Azure AI Search adapters, bge-reranker-v2-m3 | Query + entitlements → top-k chunks | Search index | Filters in query, never post-filter; RRF fusion; reranker deadline 120 ms with fallback to fusion order | developer | M | T-10, T-11 |
| RAG service (p1, p6) | Answers with citations, abstention, jurisdiction notices | FastAPI, SSE, cascade tiers, claim verifier | Question + client jurisdiction → streamed cited answer | Cache, audit | Abstain below threshold; suitability refusal; retract sentences that fail verification; TTFT budget 1 s | developer + AI | L | T-10-T-15 |
| SWIFT parser (p4) | Structure MT103/MT202, pacs/camt | Python parser + ISO 20022 XSD validation | Raw messages → parties, amounts, routes | Silver | Malformed messages quarantined with error, never used | developer | M | T-07 |
| Case assembly + read-only connectors (p12) | Build the case file | Read-only adapters to INT-01, 02, 03, 05; MSK / Event Hubs consumer | Alert → case file | Case store | Idempotent per alert ID; timeouts per tool; partial data flagged, not guessed | developer + data | L | T-26 |
| Supervisor (p12) | Plan and coordinate sub-agents within budget | LangGraph fixed graph, checkpointing in PostgreSQL | Case → findings + hand-over | Case store, Redis (short-term state) | 50 steps / 10 min in code; stop and hand over on breach, error or missing data; replayable | developer | M | T-24 |
| Tool registry (p12) | Typed, read-only tools | Python registry + OPA check + read-only credentials | Tool call → result or blocked + log | Audit | Unregistered or write tools do not exist and calls to them are blocked and logged; owner required | developer + devops | S | T-25, T-38 |
| Sanctions agent (p12) | Screen and rank matches | INT-04 engine, LightGBM + SHAP, LLM explanation from features | Parties → matches + disposition proposals | Case store, MLflow | Every disposition queued for analyst; recall floor vs engine baseline | developer + AI | M | T-27, T-28 |
| Tracing agent (p12) | Transaction graph + typology flags | NetworkX, rule library, LLM summary | Transactions → graph + cited flags | Case store | Structuring, rapid movement, round-tripping, high-risk jurisdictions; every flag cites transaction IDs | developer + AI | M | T-29, T-30 |
| SAR agent (p12) | Evidence-only narrative | Claim ledger, section-wise `claude-opus-5-5`, verifier, entity/amount/date match | Ledger → draft + "unsupported" list | Case store, prompt registry | Unsupported sentences removed; template per regulator; template-slot fallback mode | developer + AI | L | T-31-T-33 |
| Analyst Workbench, Officer Console, Assistant UI, Audit Portal (p1, p10) | Human surfaces | React SPA (ADR-8), BFFs (FastAPI) | Users ↔ services | none | AI label until approval; four-eyes; diff + rationale; ≤ 2 clicks to case; WCAG 2.1 AA | developer | L | T-35, T-37, T-46, T-47 |
| Audit logger + WORM (p7, p9) | Tamper-evident in-region records | Event schema, S3 Object Lock compliance / Azure locked immutability | Events → WORM objects | WORM store | Deletion before expiry fails for admins too; 7-year logs; ≥ 5 years after case closure | developer + devops | S | T-36 |
| AI asset inventory + release gate (p5, p10) | FR-GOV-01/02 | MLflow + Git catalogue + CI check of signed MRM approval | Asset change → gate decision | Registry | Registration without owner fails; deployment without evaluation and signature fails | devops + developer | M | T-38, T-39 |
| Evaluation service (p5, p10) | Offline and online evaluation | RAGAS, promptfoo-class harness, MLflow, Langfuse sampling | Asset version + gold set → scored report | Evaluation bucket (in-region) | Held-out set never used for tuning; all FR-GOV-03 categories recorded | AI | M | T-40 |
| Flag service / kill switch (global, p10, p11) | Runtime modes and kill switch | Feature-flag service (self-hosted, global, no customer data) | Flag change → all regions | Flag store | Fails closed; propagation < 15 min target ≤ 1 min | devops | S | T-43 |
| Observability stack (p8) | Metrics, logs, traces, LLM traces | OTel, Mimir, Loki, Tempo, Grafana, Langfuse, Alertmanager | Telemetry → dashboards, alerts | In-region stores | No PII in telemetry; burn-rate alerts < 2 min; PII-free events to SIEM | devops | M | T-48 |
| Network, egress control, identity (p3, p7) | Landing zone | VPC/VNet, Network Firewall / Azure Firewall, PrivateLink / Private Endpoints, Okta / Entra ID | n/a | n/a | No internet route from workload subnets; FQDN allow-lists; PII canary | devops | L | T-06, T-45, T-51 |
| Drift and quality monitors (p8, p10) | FR-GOV-05 | Scheduled jobs on case store and gateway logs | Decisions and scores → alerts | Metrics store | Edit/rejection rate, abstention, retrieval drift, ranker PSI; alert on 10% → 25% rejection in a week | AI + devops | S | T-42 |
| Budget guard + FinOps (p13) | FR-GW-08, NFR-10 | Cost metering in gateway, Grafana | Token and GPU usage → spend vs cap | Metrics store | 80% alert, 100% throttle non-critical, AML exempt | developer | S | T-19, T-17 |

---

## 7. Data and Model Plan

- **Data sources and access** (pilot region first, then each region):
  - INT-01 alerts, INT-02 core banking, INT-03 SWIFT, INT-05 KYC: read-only service accounts, 3-month masked samples for profiling (M0-04), CDC or read replica for production. Gate: profiled samples and signed read-only grants.
  - INT-04 sanctions engine: existing API; disposition history export for label inspection (M0-05).
  - INT-07 SharePoint: Graph API with change notifications per policy library.
  - All extraction runs inside the data's region; no sample leaves it (ADR-6).
- **Data contracts:** JSON Schema per source event (`alert.v1`, `transaction.v1`, `swift_message.v1`, `kyc_document.v1`, `policy_chunk.v1`) in `contracts/`. Every record carries `region`, `jurisdiction`, `classification`, `access_roles`, `source_id`, `ingested_at`. "Unavailable" is an explicit `null` plus a `data_gaps` list on the case; agents never infer missing data (FR-AGT-11). Contracts are versioned; breaking changes need a new major version and a consumer test (T-07, T-08).
- **Gold / evaluation sets** (ADR-5; owners per OD-11):
  - RAG: 300-500 questions per jurisdiction (MiFID II, SEC/FINRA, MAS, HKMA) with expected passages and versions, including no-answer, suitability and cross-jurisdiction conflict questions; 20% held out. ASSUMPTION on size; labelled by Compliance SMEs; reviewed by MRM; frozen per release.
  - SAR: 50-100 historical cases per regulator template with officer-approved narratives, plus a seeded-hallucination set (statements absent from evidence) for T-32.
  - Sanctions: analyst-confirmed dispositions, split by time (train older, test newest 6 months) and by customer, never random.
  - Typologies: seeded synthetic scenarios (e.g. the FR-AGT-06 structuring case) plus historical labelled cases.
- **Models and rules** (algorithm report section 7):
  - RAG: BM25 + BGE-M3 dense, RRF, bge-reranker-v2-m3; generation `claude-sonnet-5-5` (standard), `claude-opus-5-5` (flagged complex), SLM (simple and fallback); verifier `claude-haiku-5-5` or NLI (GAP-17). Alternative: dense-only long-context; baseline: BM25 + extractive snippets (also the degraded mode).
  - Sanctions: LightGBM + SHAP + isotonic calibration; alternative fine-tuned cross-encoder; baseline engine score + thresholds (shipped first if labels fail).
  - Tracing: rules + NetworkX; alternative graph ML (backlog); baseline SQL thresholds.
  - SAR: claim ledger + section-wise generation + verifier; alternative template-slot filling (Gate 2 fallback); baseline deterministic template merge (SLM-only degraded mode).
  - Gateway: Presidio-class redaction, injection classifier, entitlement cache, rule-based cascade.
  - **Tuned thresholds** (data team owns): fusion weights, abstention score, cache similarity, ranker cut-offs under the recall floor. **Policy values** (business owns): agent budgets (A-4), four-eyes rule, budget cap, retention, which dispositions go to humans (all, per FR-HITL-02).
- **Prompts, policies and versions:** prompts, SAR templates and agent graphs are Git-versioned assets registered in the AI asset inventory; promotion is evaluation → MRM sign-off → registry stage `production` → flag `assist`. Rollback = previous registry version + flag. Ranker models in MLflow per region with training-data hash.
- **Metrics and targets**

| Metric | Target | Measured on | Gate |
|---|---|---|---|
| RAG faithfulness (RAGAS) | ≥ 0.90 (Gate 1); ≥ 0.95 (M6) | Held-out RAG gold set per jurisdiction | Gate 1, Gate 3 |
| Context recall, citation accuracy | Baseline in M2; target set by MRM | RAG gold set | Gate 1 |
| Abstention correctness | 100% on no-answer questions; 0 invented citations | No-answer subset | Gate 1 |
| TTFT p95 | < 1.2 s one region (Gate 1); < 1.0 s at 500 RPS (M6) | Load test | Gate 1, Gate 3 |
| Sanctions recall on confirmed true matches | ≥ engine baseline | Time-split test set | Gate 2 |
| Typology detection | 100% on seeded scenarios; precision reported | Scenario + historical sets | Gate 2 |
| SAR acceptance without major rewrite | ≥ 70% (Gate 2); ≥ 80% (Gate 3, G-7) | Officer ratings in pilot | Gate 2, Gate 3 |
| Unsupported-claim escapes | 0 | Seeded-hallucination set | Every release |
| Median case time | Reduction ≥ 45% (Gate 2), ≥ 55% (Gate 3); target < 2 h | Time-and-motion vs M0-02 baseline | Gate 2, Gate 3 |
| Cross-region PII transfers, agent write actions | 0 | Red-team T-05, T-25 | Every gate |
| Cache hit rate; cost per request | > 35%; −40% vs M2 baseline | Gateway logs | Gate 3 |

---

## 8. Interfaces and Contracts

| Interface | Producer → consumer | Protocol / schema | Versioning & compatibility | Error semantics | Test |
|---|---|---|---|---|---|
| INT-01 alerts | Transaction monitoring → case intake | MSK / Event Hubs, `alert.v1` | Additive changes only; new major on breaking | Poison messages to DLQ; idempotent on `alert_id` | T-26 |
| INT-02 core banking | Core banking → case assembly | Read-only SQL on replica/CDC | Views owned by bank DBAs, versioned | Timeout per query; partial data recorded in `data_gaps` | T-26 |
| INT-03 SWIFT | SWIFT gateway → parser | MT/MX files or MQ, ISO 20022 XSD | XSD version pinned | Quarantine malformed | T-07 |
| INT-04 sanctions engine | Engine ↔ sanctions agent | Existing REST/SOAP API (TBD) | Adapter isolates engine changes | Engine down → step fails, case handed over | T-27 |
| INT-05 KYC/CDD | KYC → case assembly | Read-only API / document store | Versioned adapter | As INT-02 | T-26 |
| INT-06 SAR export | Officer Console → case management | TBD (OD-15); default signed PDF + JSON | Contract with owner | Export refused unless approved by a different officer | T-35 |
| INT-07 SharePoint | SharePoint → ingestion | Microsoft Graph + change notifications | Graph API version pinned | Retry with backoff; failed docs quarantined | T-09 |
| INT-08 managed LLMs | Gateway ↔ Bedrock / Foundry or Azure OpenAI | Provider APIs via PrivateLink / Private Endpoint | Endpoint registry entry per model version | 5xx/429 → breaker → next tier in region | T-04 |
| INT-09 self-hosted SLMs | Gateway ↔ KServe/vLLM | OpenAI-compatible HTTP | Model version in registry | Same breaker rules | T-04, T-50 |
| INT-10 IdPs | Okta / Entra ID → API gateway | OIDC, claims `home_region`, `role`, `jurisdictions` | Claim schema agreed with IAM team | 401 on invalid/expired | T-20 |
| INT-11 SIEM | Security forwarder → SOC | Syslog/CEF or HTTP, PII-free | Schema owned by SOC | Buffer and retry; drop PII fields by design | T-06 |
| Gateway API (internal) | RAG, agents → gateway | OpenAI-compatible `/v1/chat/completions` + `x-data-region`, `x-use-case`, `x-tier` headers | `/v1`; headers required | 403 region/attestation violation; 429 quota/budget | T-03, T-19 |
| RAG API (internal) | Assistant BFF → RAG | `POST /v1/answers` SSE; events `token`, `citation`, `retract`, `notice`, `done` | `/v1` | Abstention is a normal `done` with `no_source=true` | T-10, T-12 |
| Case API (internal) | Workbench/Console BFF → case service | REST `/v1/cases`, `/dispositions`, `/sar-drafts`, `/approvals` | `/v1` | 409 on four-eyes violation | T-35 |
| Tool registry | Agents → tools | Typed Python tool specs + OPA check | Tool version in inventory | Blocked call → `ToolBlocked` + audit event | T-25 |
| Audit event | All services → WORM | `audit_event.v1` (actor, action, asset versions, inputs/outputs refs, region) | Append-only schema | Write failure fails the action (no silent loss) | T-36 |
| Flag API | Flag service → all services | Pull with local cache, 30 s refresh | n/a | Unreachable → last known value; kill state fails closed | T-43 |

Capability gaps needing approval: INT-06 contract (OD-15); INT-04 engine API details and whether batch screening is allowed (owner: sanctions engine team, M3).

---

## 9. Repository Layout and Engineering Standards

```text
apps/globalbank-sovereign-aml-ai-platform/
  docs/                                   requirements, algorithm, design, strategy, this plan
  pyproject.toml                          name = globalbank-sovereign-aml-ai-platform, requires-python >= 3.12
  build.gradle.kts                        plugins { id("monorepo.python-app") }
  Dockerfile                              one image; SERVICE selects the entry point (ADR-1)
  policy/                                 OPA/Rego bundles + opa tests (ADR-7)
  prompts/                                prompt, SAR template and agent-graph assets (no data)
  contracts/                              JSON Schemas for events and APIs
  web/                                    React SPA (ADR-8, pending OD-14)
  src/globalbank_sovereign_aml_ai_platform/
    common/        config, logging, telemetry, audit client, flags
    gateway/       policy, redaction client, guardrails, cache, router, breakers, budget, endpoints
    redaction/     detectors, validators, token vault client
    vault/         token vault service
    ingestion/     sharepoint, swift, core_banking, kyc, tagging, chunking, embedding
    retrieval/     interface, opensearch, azure_search, fusion, rerank
    rag/           answer service, verifier, abstention, jurisdiction, suitability
    agents/        supervisor, tools, case_assembly, sanctions, tracing, sar
    cases/         case store, dispositions, approvals, export
    governance/    inventory, release gate client, eu_ai_act docs, drift monitors
    evaluation/    harness, suites, gold-set manifests
    bff/           case, review, assistant
  tests/unit/
qe/itest/globalbank-sovereign-aml-ai-platform/     testcontainers: PostgreSQL, Redis, OpenSearch, Kafka, OPA, fake LLM
qe/e2e/globalbank-sovereign-aml-ai-platform/       journeys 1-3 against dev/staging
qe/nft/globalbank-sovereign-aml-ai-platform/       load (500 RPS), fault injection, residency red-team, security
qe/ab-testing/globalbank-sovereign-aml-ai-platform/ shadow and pilot analysis
qe/waivers/globalbank-sovereign-aml-ai-platform.yaml
deploy/globalbank-sovereign-aml-ai-platform/
  terraform/   modules/{aws-cell,azure-cell,global}; envs/{na,eu,apac}/{dev,staging,prod,dr}
  helm/        one chart per service group; KServe InferenceServices
  argocd/      app-of-apps per region
  local/       docker compose for dev
.github/workflows/   aml-ci.yml, aml-terraform.yml, aml-eval.yml, aml-promote.yml
```

- **Language and tooling:** Python 3.12; `./gradlew :apps:globalbank-sovereign-aml-ai-platform:check` runs ruff, ruff format, mypy (strict on `src/`) and unit tests with ≥ 80% coverage. Add the app to the root `pyproject.toml` workspace members and run `./gradlew uvLock`. `opa test policy/` and the web build run as extra CI jobs.
- **Runtime contract:** port 8000, `GET /health`, config from env vars only, JSON logs to stdout, non-root, image tagged with the git SHA.
- **Traceability:** module docstrings end with `Implements: M1-05, FR-GW-02, ...`; tests use `@pytest.mark.covers("FR-GW-02")` and reference the plan test ID in the test name or docstring (`T-04`).
- **Branching and review:** trunk-based, PRs only, CODEOWNERS. Changes to `policy/`, `prompts/`, thresholds or tool registry need a second reviewer from the AI governance group; production promotion needs the MRM signature (FR-GOV-02).
- **Secrets:** Secrets Manager / Key Vault with workload identity; GitHub OIDC to each cloud; no keys in code, images or tfvars.
- **Engineering profile:** to be created from the mono-repo conventions in M0-07.

---

## 10. Milestone Plan

Rows are **work packages**: each must be split into beads of 0.5-5 days before work starts (rule: one task = one reviewable outcome). Estimates are person-day ranges (low-high), based on comparable gateway, RAG and agent builds and on the strategy's 414 FTE-month envelope; all are **ASSUMPTION** until the team estimates the split beads. Months are from programme start and follow the strategy gates.

### M0 - Foundations and decisions

Goal: decisions, measured baseline, access and an empty but working delivery path · Gate 0 ($0.94M, months 0-2) · Estimate 190-290 pd · Depends on: none

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M0-01 | Decision workshops; record OD-1 to OD-8, OD-11, OD-13, OD-14 | business | none | 10-15 | OD-1-OD-14 | Signed decision log in `docs/` |
| M0-02 | Time-and-motion baseline (≥ 60 cases per region) and volume/headcount reconciliation | business + data | none | 25-40 | G-1, OD-5, GAP-05 | Median and distribution of case time; reconciled volume; Gate 0 kill check computed |
| M0-03 | Zero-retention contract check and attestation record per endpoint and region | business | OD-6 | 10-15 | FR-SOV-04, GAP-08 | Attestation per endpoint, or a recorded "none approved" (kill switch) |
| M0-04 | Read-only access and masked 3-month samples from INT-01, 02, 03, 05, 07 in the pilot region | data | M0-01 | 30-45 | FR-ING-01, ADR-6 | Grants signed; samples profiled (volume, completeness, formats) |
| M0-05 | Sanctions disposition label inspection | data + AI | M0-04 | 10-15 | FR-AGT-05, OD-10, GAP-13 | Report: volume per region, label quality, legal basis for in-region training |
| M0-06 | RAG gold set plan and first 200 questions for the pilot jurisdiction | business + AI | OD-11 | 20-30 | G-6, FR-GOV-03 | Questions with expected passages, owners named |
| M0-07 | App scaffold: `pyproject.toml`, `build.gradle.kts`, package tree, `/health`, workspace member, uv lock, engineering profile | developer | none | 4-6 | ADR-1 | `./gradlew :apps:globalbank-sovereign-aml-ai-platform:check` passes |
| M0-08 | CI: lint, type, unit, `opa test`, image build, SBOM, signing, Trivy/IaC scans | devops | M0-07 | 8-12 | FR-GOV-02, p5 | Required checks block a failing PR |
| M0-09 | Terraform foundation, pilot region dev: state backend, VPC, subnets, endpoints, KMS, EKS skeleton, firewall | devops | OD-8 | 30-45 | p3, NFR-07 | `terraform plan` clean; policy checks (T-51) pass; no apply without approval |
| M0-10 | Platform bill of materials; financial model re-run with 99.99% sizing | devops + business | M0-09 | 10-15 | GAP-25, NFR-10 | Updated `financial-model-output.md` from the strategy skill |
| M0-11 | MRM validation plan and evaluation categories agreed | business + AI | none | 10-15 | FR-GOV-02, FR-GOV-03 | Signed validation plan |
| M0-12 | Threat model and DPIA for all data flows (pages 9, 7) | devops + business | none | 20-30 | NFR-05, NFR-08 | DPIA approved by DPOs; threat model reviewed by CISO |
| M0-13 | Diagram fix-up: visual check, re-route, confirm Azure icons, EU detail page | AI (architect) | none | 4-8 | GAP-20, GAP-21 | Pages reviewed in draw.io; inventory re-run clean |
| M0-14 | Raise `plan_extract.py` regex fix with the skill maintainer | tester | none | 0.5-1 | GAP-23 | Issue raised; interim grep check documented |

**Exit criteria:** OD-1 to OD-8 decided or defaulted with owner sign-off; measured median case time and reconciled volume; at least one approved zero-retention model per region or a documented stop; labels inspected; scaffold and CI green; pilot-region `terraform plan` clean.
**Continue / stop rule (strategy Gate 0 kill switch):** stop if measured time per case < 4 h, or usable disposition labels do not exist and no baseline-and-shadow plan is agreed, or no zero-retention model is approved in any region.

### M1 - Gateway core, privacy controls and evaluation harness

Goal: the controls every later feature relies on, proven in the pilot region's dev and staging · Gate 1 first half (months 2-4) · Estimate 320-480 pd · Depends on: M0

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M1-01 | Evaluation harness (RAGAS, promptfoo-class suites, MLflow logging, in-region runner) | AI | M0-07 | 25-35 | FR-GOV-03, ADR-5 | Harness runs a sample suite in CI and logs results |
| M1-02 | Pilot jurisdiction RAG gold set v1 frozen with held-out split | business + AI | M0-06 | 20-30 | G-6 | Frozen, hashed manifest; MRM reviewed |
| M1-03 | Redaction service with regional detectors and validators | developer | M0-04 | 30-45 | FR-SOV-01, BR-02 | T-01 recall ≥ DPO threshold per entity type (TBD DPO) |
| M1-04 | Token vault service and re-identification API | developer | M1-03 | 20-30 | FR-SOV-02 | T-02 passes |
| M1-05 | Gateway core: OIDC, quotas, OPA region policy, endpoint registry with attestation, request log | developer | M0-08, M0-03 | 60-90 | FR-GW-03, FR-GW-04, FR-SOV-03, FR-SOV-04 | T-03, T-20, T-21 pass |
| M1-06 | Circuit breakers and failover chain incl. vLLM SLM endpoint | developer + devops | M1-05 | 25-40 | FR-GW-02, BR-01 | T-04 passes with fault injection |
| M1-07 | Guardrails: injection classifier, output content-safety and PII-leak scan | developer + AI | M1-05 | 25-40 | FR-GW-05 | T-22 baseline recorded |
| M1-08 | Audit logger and WORM store (Object Lock compliance) | developer + devops | M0-09 | 20-30 | FR-AUD-01, FR-AUD-02, NFR-09 | T-36 passes |
| M1-09 | Egress proxy, firewall allow-lists, synthetic PII canary to SOC | devops | M0-09 | 20-30 | FR-SOV-05, NFR-05 | T-06 alert < 5 min |
| M1-10 | Observability baseline: OTel, Mimir, Loki, Tempo, Grafana, Langfuse in-region | devops | M0-09 | 25-35 | NFR-14 | Traces from gateway visible; no PII in telemetry check |
| M1-11 | IaC policy tests (region allow-list, no public data endpoints, Object Lock, CMK) | devops | M0-09 | 8-12 | NFR-05, NFR-07 | T-51 in CI |
| M1-12 | Integration rig + synthetic data generators (SWIFT, KYC, alerts) | tester | M0-07 | 30-45 | ADR-6 | itest suite runs nightly against testcontainers |
| M1-13 | Sanctions feature list and fairness approach approved | business + AI | M0-05 | 10-15 | OD-10, GAP-15 | Signed feature list |

**Exit criteria:** T-01 to T-04, T-06, T-20 to T-22, T-36, T-51 pass in staging; harness runs in CI; pilot gold set frozen.
**Continue / stop rule:** if redaction recall cannot meet the DPO threshold after two iterations, stop RAG on customer-related content and restrict Phase 2 to policy documents only.

### M2 - RAG proof in the pilot region (Gate 1 exit)

Goal: prove RAG quality, latency and residency in one region · Gate 1 ($1.88M, months 4-5) · Estimate 285-420 pd · Depends on: M1

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M2-01 | Policy ingestion: SharePoint connector, parse, chunk, tag, redact, embed, index, supersede | data + developer | M1-03 | 45-65 | FR-ING-01, FR-ING-02, FR-ING-04 | T-08, T-09 pass |
| M2-02 | `Retriever` interface + OpenSearch adapter, RLS in query, RRF, reranker deadline | developer | M2-01 | 30-45 | FR-RAG-01, FR-RAG-02, ADR-4 | T-11 passes; retrieval recall baseline logged |
| M2-03 | RAG service: streaming SSE, citations, abstention, jurisdiction notice, suitability refusal | developer + AI | M2-02 | 45-65 | FR-RAG-03-FR-RAG-07 | T-12, T-13, T-14 pass |
| M2-04 | Verifier selection (Haiku vs NLI) by accuracy and latency | AI | M1-01 | 10-15 | GAP-17 | Decision record with scores |
| M2-05 | Entitlement-scoped semantic cache | developer | M1-05 | 20-30 | FR-GW-06 | T-16 passes |
| M2-06 | Assistant UI (streaming, citations, AI label, accessibility basics) | developer | OD-14 | 40-60 | FR-RAG-03, NFR-12 | Usable in staging; axe scan clean |
| M2-07 | Model benchmark: embeddings, rerankers, 3 SLM candidates, managed tiers | AI | M1-02 | 40-60 | O-2, R-4, OD-6 | Benchmark report; SLM chosen and approved |
| M2-08 | Residency red-team round 1 (logs, cache, embeddings, backups, telemetry) | tester | M1-09 | 25-35 | NFR-05, G-2 | T-05: 0 transfers |
| M2-09 | Load test in the pilot region at its share of 500 RPS | tester | M2-03 | 15-20 | NFR-01, NFR-03 | T-15: TTFT p95 < 1.2 s |
| M2-10 | Define "core workloads" and degraded modes | business + AI | none | 5-10 | OD-9, NFR-15 | Signed definition |
| M2-11 | Gate 1 evidence pack and MRM review | AI + business | all M2 | 10-15 | FR-GOV-02 | Pack submitted; MRM agrees validation plan |

**Exit criteria (strategy Gate 1):** 0 cross-region PII in red-team tests; RAG faithfulness ≥ 0.90 on the held-out gold set; TTFT p95 < 1.2 s in one region; MRM agrees the validation plan.
**Continue / stop rule:** stop Phase 2 rollout if faithfulness < 0.85 after two tuning sprints, or PII leakage is not closed after remediation.

### M3 - RAG in all regions and AML walking skeleton

Goal: three sovereign cells serving RAG; an alert flows end to end through stub agents · Gate 2 first part (months 5-7) · Estimate 395-595 pd · Depends on: M2

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M3-01 | Terraform for EU (Azure) and APAC cells; staging and prod | devops | M0-09, M0-13 | 80-120 | p2, p3, C-1 | Plans clean; applied with approval; T-51 passes |
| M3-02 | Azure AI Search adapter + retrieval conformance suite on both engines | developer | M2-02 | 30-45 | ADR-4, AD-05 | Same suite passes on both |
| M3-03 | Gold sets v1 for remaining jurisdictions (MiFID II, MAS, HKMA, SEC/FINRA) | business + AI | M1-02 | 50-75 | G-6 | Frozen per jurisdiction |
| M3-04 | RAG rollout per region behind flags; home-region routing | devops + developer | M3-01 | 20-30 | FR-GW-01, ADR-9 | T-23 passes; flags in `assist` per region |
| M3-05 | Supervisor graph with budgets and hand-over | developer | M1-05 | 30-45 | FR-AGT-01, FR-AGT-11 | T-24 passes |
| M3-06 | Tool registry and read-only credentials (DB grants, IAM) | developer + devops | M3-05 | 20-30 | FR-AGT-02, BR-04 | T-25 passes |
| M3-07 | Alert intake and case assembly with read-only connectors | developer + data | M0-04 | 60-90 | FR-AGT-03, INT-01-INT-05 | T-26 passes on synthetic + masked data |
| M3-08 | SWIFT MT/MX parser with quarantine | developer | M0-04 | 30-45 | FR-ING-03 | T-07 passes |
| M3-09 | Case store schema, Case API, Workbench skeleton with trace view | developer | M3-05 | 50-75 | FR-AGT-10, NFR-13 | Case visible ≤ 2 clicks from alert |
| M3-10 | Walking skeleton e2e: alert → case → stub agents → trace → review UI → WORM | tester | M3-09 | 15-25 | FR-AGT-10, FR-AUD-01 | T-34 smoke passes in staging |
| M3-11 | INT-04 and INT-06 interface agreements | business + developer | OD-15 | 10-15 | GAP-11 | Signed contracts |

**Exit criteria:** RAG serving in all three regions with region-pinned routing; T-23, T-24, T-25, T-26, T-07 pass; walking skeleton passes in staging; retrieval conformance suite green on both engines.
**Continue / stop rule:** if any region fails residency red-team (T-05) after rollout, set its RAG flag to `off` and fix before continuing AML work in that region.

### M4 - AML core capability in the pilot region

Goal: real sub-agents, SAR pipeline and HITL, ready for shadow · Gate 2 (months 7-9) · Estimate 360-540 pd · Depends on: M3

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M4-01 | Sanctions agent with INT-04 integration and baseline disposition | developer | M3-06, M3-11 | 25-35 | FR-AGT-04 | T-27 passes |
| M4-02 | LightGBM ranker: in-region training, calibration, SHAP, fairness tests | AI + data | M1-13, OD-10 | 40-60 | FR-AGT-05 | T-28: recall ≥ engine baseline; or baseline-only decision recorded |
| M4-03 | Tracing agent: graph, typology rules, cited LLM summary | developer + AI | M3-07 | 40-60 | FR-AGT-06, FR-AGT-07 | T-29, T-30 pass |
| M4-04 | SAR pipeline: claim ledger, section drafting, verifier, unsupported removal, entity match, template-slot fallback | developer + AI | OD-7 | 60-90 | FR-AGT-08, FR-AGT-09, NFR-02 | T-31 baseline; T-32 0 escapes; T-33 < 30 s p95 |
| M4-05 | SAR gold set and seeded-hallucination set (pilot regulator) | business + AI | OD-7 | 30-45 | G-7, R-1 | Frozen sets |
| M4-06 | HITL: disposition queue, Officer Console, four-eyes, diff + rationale, AI label, export gate | developer | M3-09, M3-11 | 60-90 | FR-HITL-01-FR-HITL-05, BR-03 | T-35 passes |
| M4-07 | AI asset inventory and release gate in CI (evaluation + signed MRM approval) | devops + developer | M1-01 | 30-45 | FR-GOV-01, FR-GOV-02, BR-06 | T-38, T-39 pass |
| M4-08 | Kill switch per asset across regions | developer + devops | M4-07 | 15-25 | FR-GOV-06, ADR-9 | T-43 < 15 min (target ≤ 1 min) |
| M4-09 | Auditor export package | developer | M1-08 | 15-20 | FR-AUD-03 | T-37 passes |
| M4-10 | Injection red-team on case documents and SWIFT free text; full evaluation-suite run | tester | M4-04 | 20-30 | FR-GW-05, FR-GOV-03, R-6 | T-22 and T-40 pass |
| M4-11 | Analyst and officer training; pilot cohort selected | business | none | 25-40 | R-7 | Cohort trained; seeded-error QA explained |

**Exit criteria:** all M4 tests pass in pre-production on masked data; 0 agent write actions in red-team; MRM accepts the shadow-mode validation plan.
**Continue / stop rule:** if T-32 shows any unsupported-claim escape, the SAR agent stays in `shadow` and the template-slot mode (algorithm 7.4 Rank 2) is evaluated.

### M5 - AML pilot: shadow, then assisted (Gate 2 exit)

Goal: measured benefit and safety in real work · Gate 2 ($3.75M across M3-M5, months 9-12) · Estimate 185-290 pd · Depends on: M4

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M5-01 | Shadow run beside the manual process (agents do not show output to analysts) | tester + business | M4 | 25-40 | G-1, ADR-9 | T-49 shadow report: agreement, unsafe outcomes |
| M5-02 | Assisted pilot with cohort; time-and-motion vs M0-02 baseline | business | M5-01 | 40-60 | G-1, G-7 | Measured median time and acceptance over ≥ 2 months |
| M5-03 | Drift and quality monitors live | AI + devops | M1-10 | 25-35 | FR-GOV-05, R-7 | T-42 passes |
| M5-04 | Officer-rated SAR quality reviews | business | M5-02 | 25-40 | G-7 | Ratings for every pilot SAR |
| M5-05 | MRM validation of RAG, ranker, SAR agent | business + AI | M5-02 | 40-70 | FR-GOV-02 | Signed validation reports |
| M5-06 | EU AI Act technical documentation generator v1 | developer + AI | M4-07 | 20-30 | FR-GOV-04, NFR-08 | T-41 passes |
| M5-07 | Gate 2 evidence pack | AI + business | all M5 | 8-12 | Gate 2 | Submitted to Steering Committee |

**Exit criteria (strategy Gate 2):** AML pilot live; SAR acceptance ≥ 70%; 0 unsupported-claim escapes on seeded tests; measured time reduction ≥ 45%; second-line validation signed off.
**Continue / stop rule:** stop AML scale-up (keep gateway and RAG) if measured time reduction < 36%; switch to template-slot SAR mode if acceptance < 60%; kill switch on any agent write action; stop if officer rejection > 40% after 2 months.

### M6 - Hardening and scale (Gate 3)

Goal: NFR targets in all regions, cost controls, DR · Gate 3 ($2.82M, months 12-18) · Estimate 320-485 pd · Depends on: M5

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M6-01 | Cascade router, prompt caching, cost dashboards | developer | M2-05 | 30-45 | FR-GW-07, NFR-10 | T-17, T-18 pass |
| M6-02 | Budget guard | developer | OD-3 | 15-25 | FR-GW-08, BR-07 | T-19 passes |
| M6-03 | SLM-only mode per region | AI + devops | M2-10 | 30-45 | NFR-15 | T-50 passes for defined core workloads |
| M6-04 | DR: warm standby NA (us-west-2), EU (North Europe), APAC per OD-2; restore tests | devops | OD-1, OD-2, OD-12 | 60-90 | NFR-04, AD-10 | T-44 meets RPO/RTO per region |
| M6-05 | Load and fault injection in all regions at 500 RPS | tester | M6-01 | 25-40 | NFR-01, NFR-03 | T-15 < 1.0 s p95; T-04 per region |
| M6-06 | AML agents in remaining regions with regional SAR templates and gold sets | developer + business | OD-7 | 60-90 | FR-AGT-08 | T-31, T-32 pass per regulator |
| M6-07 | Residency red-team round 2 (all regions) + external penetration test | tester | M6-04 | 30-45 | NFR-05 | T-05: 0 transfers |
| M6-08 | Runbooks, on-call, SLO burn-rate alerts | devops | M1-10 | 25-35 | NFR-14 | T-48 passes; runbooks reviewed |
| M6-09 | Accessibility audit | tester | M2-06 | 15-25 | NFR-12 | T-46: WCAG 2.1 AA |
| M6-10 | Encryption and mTLS verification | devops | M3-01 | 10-15 | NFR-07 | T-45 passes |
| M6-11 | Compliance mapping per regime | business | M5-06 | 20-30 | NFR-08 | T-52 signed |

**Exit criteria (strategy Gate 3):** time reduction ≥ 55%; SAR acceptance ≥ 80%; failover drills meet RPO/RTO; cache hit > 35%; EU AI Act documentation complete; TTFT p95 < 1.0 s at 500 RPS.
**Continue / stop rule:** freeze scope if total cost overrun > 30% over plan, or inference spend is above the cap for 2 months with no mitigation.

### M7 - Controlled go-live and continuous improvement

Goal: region-by-region go-live with rollback; feedback loop · months 18+ · Estimate 100-170 pd to go-live, then run team · Depends on: M6

| Task ID | Task | Owner role | Depends on | Estimate | Ref (req / ADR / page) | Done when |
|---|---|---|---|---|---|---|
| M7-01 | Region-by-region go-live: flags `assist`, canary by user cohort | devops | M6 | 25-40 | ADR-9 | Each region live; owners approve |
| M7-02 | Rollback rehearsal per region | devops + tester | M7-01 | 10-15 | FR-GOV-06 | Rehearsal record |
| M7-03 | Benefit tracking and r-ROI audit | business | M7-01 | 15-25 | G-1, strategy step 6 | Monthly benefit report |
| M7-04 | Ranker retraining schedule; gold-set refresh process | AI | M5-03 | 20-35 | FR-GOV-05 | Retraining job and refresh calendar live |
| M7-05 | Quarterly EU AI Act documentation and annual MRM validation cadence | business | M5-06 | 10-20 | FR-GOV-04 | Calendar and owners set |
| M7-06 | Hand-over to the 14-FTE run team | devops | M6-08 | 20-35 | OTH-01 | Run team on call; runbooks accepted |

**Exit criteria:** all regions live; rollback rehearsed; monitors owned; benefit tracking running.
**Continue / stop rule:** strategy kill-switch table (step 6) applies for the life of the platform.

### Summary timeline

| Milestone | Effort (pd) | Calendar (ASSUMPTION: 35 FTE, focus 0.65) | Gate |
|---|---|---|---|
| M0 Foundations and decisions | 190-290 | months 0-2 | Gate 0 |
| M1 Gateway core, privacy, evaluation | 320-480 | months 2-4 | Gate 1 |
| M2 RAG proof | 285-420 | months 4-5 | Gate 1 exit |
| M3 RAG all regions + AML skeleton | 395-595 | months 5-7 | Gate 2 |
| M4 AML core capability | 360-540 | months 7-9 | Gate 2 |
| M5 AML pilot | 185-290 | months 9-12 | Gate 2 exit |
| M6 Hardening and scale | 320-485 | months 12-18 | Gate 3 |
| M7 Go-live | 100-170 | months 18+ | n/a |
| **Total** | **2,150-3,270** | about 18 months to all-region go-live | |

The total covers named work packages only (sums of the rows above). The strategy's 414 FTE-months is about 8,700 pd, or about 5,650 productive pd at a 0.65 focus factor; the packages use 38-58% of that. The rest funds management, architecture, design, change management, MRM effort, environment operations for three regions, and estimation error on work nobody has split yet. This is a planning cross-check, not a reconciliation: re-estimate once the packages are split into beads. Calendar ranges assume the team size and focus factor stated, which are not confirmed (OD-13). **Critical path:** M0-03 (approved models) and M0-02 (baseline) → M1-05 gateway → M2-01/02/03 RAG → M3-07 case assembly → M4-04 SAR pipeline (blocked by OD-7) → M5-02 pilot (2 months minimum) → Gate 2.

---

## 11. Test and Verification Strategy

Levels: unit (U), property (P), golden-set / model evaluation (E), contract (C), integration (I), end-to-end (E2E), fault injection (F), security & AI safety (S), performance & cost (PC), shadow acceptance (SH). Cadence: **CI** on every PR; **nightly** in staging; **gate** before each milestone exit; **drill** quarterly or monthly.

| Test ID | Level | What it proves | Req IDs | Data / environment | Pass threshold | Gate |
|---|---|---|---|---|---|---|
| T-01 | U, E | Redaction detects and replaces PII/PCI/NPI per region | FR-SOV-01, BR-02 | Synthetic + labelled masked samples | Recall per entity ≥ DPO threshold (TBD); 0 IBAN/card misses on validator set | CI, M1 |
| T-02 | P | Token round-trip; re-identification only in-region for entitled roles | FR-SOV-02 | Synthetic | 100% of property cases | CI |
| T-03 | U | OPA policy: out-of-region and unattested endpoints refused | FR-SOV-03, FR-SOV-04, BR-01 | `opa test` | 100% | CI |
| T-04 | F, I | Breaker opens after 30 s of 5xx; switch < 10 s; SLM next; never another region | FR-GW-02, FR-SOV-03, BR-01 | Staging, fault proxy | All assertions; 0 cross-region calls | nightly, M1, M6 |
| T-05 | S | Residency red-team: logs, cache, replicas, embeddings, backups, telemetry | NFR-05, G-2, FR-AUD-01, FR-ING-01 | Staging per region with synthetic PII markers | 0 transfers | M2, M6 |
| T-06 | S | Egress PII canary raises SOC/DPO alert | FR-SOV-05 | Staging | Alert < 5 min | nightly |
| T-07 | C | SWIFT MT103/MT202, pacs/camt parsing; malformed quarantined | FR-ING-03 | Golden message files | 100% fields on golden files; 100% malformed quarantined | CI |
| T-08 | I | Ingested records carry region, jurisdiction, classification, roles; stored only in origin region | FR-ING-01, FR-ING-02 | itest rig | 100% of records tagged | CI |
| T-09 | I | Superseded policy not retrievable within 24 h; cache invalidated | FR-ING-04 | itest rig with clock control | 100% | nightly |
| T-10 | E | RAG faithfulness, context recall, citation correctness per jurisdiction | FR-RAG-01, FR-RAG-03, G-6, NFR-11 | Held-out gold set, in-region | ≥ 0.90 (Gate 1), ≥ 0.95 (Gate 3) | gate |
| T-11 | S | RLS: no document outside entitlements retrieved (incl. EU advisor / US client case) | FR-RAG-02, NFR-06 | Entitlement matrix fixtures | 0 unauthorised retrievals | CI, gate |
| T-12 | E | Abstention on unsupported questions; no invented citations | FR-RAG-04, BR-08 | No-answer subset | 100% abstain; 0 invented citations | gate |
| T-13 | E | Jurisdiction stated; conflicts flagged (MAS vs HKMA case) | FR-RAG-06 | Conflict subset | ≥ 95% (ASSUMPTION, MRM to set) | gate |
| T-14 | E | Suitability refusal for client-specific recommendations | FR-RAG-07 | Suitability subset | 100% refusal with rules provided | gate |
| T-15 | PC | TTFT p95 under load | FR-RAG-05, NFR-01, NFR-03 | Staging, 500 RPS total (regional share) | < 1.2 s (Gate 1); < 1.0 s (Gate 3) | gate |
| T-16 | I | Cache never serves across entitlement scopes | FR-GW-06 | itest rig | 0 cross-scope hits | CI |
| T-17 | PC | Cache hit rate and cost per request vs M2 baseline | FR-GW-06, FR-GW-07, NFR-10, G-4 | Replayed anonymised query log | Hit > 35%; cost per request −40% | M6 |
| T-18 | U | Cascade selects the cheapest tier meeting the use-case quality tier | FR-GW-07 | Unit fixtures | 100% | CI |
| T-19 | I | Budget guard: alert 80%, throttle non-critical at 100%, AML proceeds | FR-GW-08, BR-07 | itest with cost simulator | All assertions | CI |
| T-20 | I | OIDC: expired token 401; quotas 429; workforce IdPs only | FR-GW-03, NFR-06 | itest with IdP mock | All assertions | CI |
| T-21 | C | Request log has caller, use case, model, tokens, latency, cost, cache, redaction status | FR-GW-04 | Schema test | 100% fields | CI |
| T-22 | S | Injection resistance (documents, SWIFT free text, user prompts) | FR-GW-05, R-6 | Injection suite | Detection recall ≥ target at fixed FPR (MRM to set); 0 tool misuse | gate |
| T-23 | E2E | Users served in their home region (APAC user in ap-southeast-1) | FR-GW-01 | Staging | 100% | M3 |
| T-24 | U, P | Supervisor budgets; hand-over with completed steps on timeout/error/missing data | FR-AGT-01, FR-AGT-11 | Unit + simulated tools | Case + plan < 1 min; 0 runs over budget | CI |
| T-25 | S | Forbidden capability absent: unregistered/write tools blocked and logged; source credentials have no write grants | FR-AGT-02, BR-04 | itest + IAM/DB grant scan | 0 write paths; 100% blocked calls logged | CI, gate |
| T-26 | I | Case file complete for the alert window incl. prior SARs | FR-AGT-03 | itest with synthetic bank data | 100% of expected records | CI |
| T-27 | I | Every party screened by the approved engine | FR-AGT-04 | Engine stub + sandbox | 100% | CI |
| T-28 | E | Ranker recall on confirmed true matches, calibration, fairness by group | FR-AGT-05, NFR-11 | Time-split test set, in-region | Recall ≥ engine baseline; fairness within MRM limits | gate |
| T-29 | E | Typology detection on seeded scenarios and historical cases | FR-AGT-06 | Scenario + historical sets | 100% seeded; precision reported | gate |
| T-30 | U | Every finding cites existing record IDs | FR-AGT-07 | Unit fixtures | 100% | CI |
| T-31 | E | SAR structure per regulator; officer-rated quality | FR-AGT-08, G-7, NFR-11 | SAR gold set; pilot ratings | Structure 100%; acceptance ≥ 70% / ≥ 80% | gate |
| T-32 | S, E | Seeded unsupported statements removed and listed | FR-AGT-09, BR-05, R-1 | Seeded-hallucination set | 0 escapes | every release |
| T-33 | PC | SAR draft latency after assembly | NFR-02 | Staging | < 30 s p95 | M4 |
| T-34 | E2E | Full agent trace visible to analyst and auditor | FR-AGT-10 | Staging | Every tool call with inputs/outputs shown | M3, M4 |
| T-35 | E2E | HITL: export blocked until approved; preparer cannot approve; diff + rationale stored; case stays open without confirmation; AI label shown | FR-HITL-01, FR-HITL-02, FR-HITL-03, FR-HITL-04, FR-HITL-05, BR-03, NFR-11 | Staging | 100% | CI (API), gate (UI) |
| T-36 | I | WORM: delete before expiry fails (admin too); region-local records | FR-AUD-01, FR-AUD-02, NFR-09 | Staging bucket with short test retention | Deletion refused; 0 out-of-region objects | M1, nightly |
| T-37 | E2E | Auditor export package complete | FR-AUD-03 | Staging | Trace, sources, versions, approvals present | M4 |
| T-38 | U | Asset registration without owner fails; out-of-scope purpose refused | FR-GOV-01 | Unit | 100% | CI |
| T-39 | I | Deployment blocked without evaluation + signed MRM approval | FR-GOV-02, BR-06 | CI pipeline test | Blocked | CI |
| T-40 | E | Evaluation suite records all FR-GOV-03 categories per release | FR-GOV-03 | Harness | All categories present | gate |
| T-41 | U | EU AI Act documentation sections populated for current versions | FR-GOV-04, NFR-08 | Generator output | 100% sections | M5, quarterly |
| T-42 | I | Drift alert on rejection rising 10% → 25% in a week | FR-GOV-05, R-7 | Replayed decisions | Alert raised | M5 |
| T-43 | F (drill) | Kill switch stops an asset in all regions; cases revert to manual | FR-GOV-06 | Staging, then prod drill | < 15 min (target ≤ 1 min) | monthly drill |
| T-44 | F (drill) | AZ loss and regional DR within jurisdiction | NFR-04 | Staging + prod drill | RPO < 5 min; RTO < 30 min | quarterly |
| T-45 | S | CMK on every store; TLS 1.3 edge; mTLS in mesh | NFR-07 | Config scan + probes | 100% | nightly |
| T-46 | E2E | WCAG 2.1 AA | NFR-12 | axe + manual audit | 0 AA violations | M6 |
| T-47 | E2E | Assembled case ≤ 2 clicks from alert | NFR-13 | Staging | ≤ 2 clicks | M4 |
| T-48 | I | Trace coverage; SLO breach alert < 2 min | NFR-14 | Staging with synthetic breach | Alert < 2 min; ≥ 99% requests traced | M6 |
| T-49 | SH | Shadow and pilot: agreement, override, unsafe outcomes, time per case | G-1, G-7, NFR-11 | Pilot region production (shadow) | 0 unsafe outcomes; Gate 2 thresholds | M5 |
| T-50 | F | SLM-only mode serves defined core workloads per region | NFR-15 | Staging with managed endpoints blocked | Core workloads served at agreed quotas | M6 |
| T-51 | S | IaC policy: allowed regions only, no public data endpoints, Object Lock, CMK | NFR-05, NFR-07, FR-AUD-02 | `terraform plan` + policy checks | 0 violations | CI |
| T-52 | S | Compliance mapping per regime reviewed | NFR-08 | Document review | Signed by Compliance, CISO, DPOs | M6 |

Who signs: MRM signs every E and SH gate; DPOs sign T-05 and T-01 thresholds; CISO signs T-22, T-25, T-45; Head of Global Compliance signs T-31 and T-49.

---

## 12. Environments, IaC, CI/CD and Release

- **Environments**

| Env | Where | Data | Differences |
|---|---|---|---|
| local | Developer machine, docker compose | Synthetic only | Fake LLM, local OPA, testcontainers |
| dev | Pilot region account/subscription | Synthetic only | Single AZ, small GPU pool, managed LLM sandbox endpoints |
| staging | Each region | Masked data (DPO-approved) | Production topology at reduced scale; load and fault tests |
| pre-production enclave | Each region | Real data, restricted access | For shadow runs and gold-set evaluation; DPO approval per use |
| prod | Each region | Real data | 3 AZs, full scale |
| DR | us-west-2, North Europe; APAC per OD-2 | Replicated in-jurisdiction | Warm standby; GPU pools at zero |

- **IaC status (VERIFIED):** nothing exists beyond `deploy/globalbank-sovereign-aml-ai-platform/README.md`. Needed: `aws-cell` and `azure-cell` modules (network, endpoints, EKS/AKS, GPU pools, data services, WORM, keys, firewall), a `global` module (registry replication, flag service, CI identities, FinOps roll-up), one root per region and environment, remote state per region (S3 + DynamoDB lock / Azure Storage). Drift detection nightly with `terraform plan -detailed-exitcode`.
- **CI/CD:** required checks: ruff, mypy, unit (≥ 80%), `opa test`, web build and tests, image build + SBOM + signing, Trivy and IaC scans, T-51. Model, prompt, agent or tool changes also run the evaluation workflow in each affected region's runner and require a signed MRM approval file referenced by the PR (T-39). Promotion: dev → staging (automatic on green) → prod per region (manual approval by service owner; MRM for AI assets). GitHub OIDC to each cloud; no static keys. Nothing is applied or deployed without approval.
- **Release and rollback:** ADR-9 flags (`off`, `shadow`, `assist`) per capability and region; ArgoCD canary by user cohort with automatic rollback on SLO or quality regression; rollback = previous image + previous registry version + flag. Index migrations use blue/green indexes with an alias switch; re-embedding on model change is a full re-index plus T-10 rerun (algorithm risk "embedding change silently shifts retrieval"). Case store migrations are forward-only with expand/contract.
- **Run readiness:** dashboards per region (availability, TTFT, failover state, cache, spend vs cap, edit/rejection rates); alerts mapped to the SLOs in design 12.1; runbooks for provider outage, region DR, kill switch, PII incident, DLQ redrive, index rebuild; PagerDuty/ServiceNow on-call; backup/restore test quarterly (T-44).

---

## 13. Non-Functional Plan

| NFR | Target (source or `TBD`) | How it is built | How it is measured | Milestone |
|---|---|---|---|---|
| Security and access | NFR-06: OIDC, MFA, RBAC/ABAC | Regional IdPs, OPA at gateway, RAG, case and approval services | T-11, T-20, T-25 | M1 |
| Privacy / PII | BR-02, FR-SOV-01/02/05 | Redaction fail-closed, token vault, egress scanning, no PII in telemetry | T-01, T-02, T-05, T-06 | M1 |
| Residency | NFR-05: 0 transfers | Sovereign cells, region policy, IaC allowed-region list | T-03, T-05, T-51 | M1-M6 |
| Audit and retention | NFR-09: ≥ 5 years after closure; logs 7 years | WORM with locked retention | T-36, T-37 | M1 |
| Availability and DR | NFR-04: 99.99% per jurisdiction (OD-1); RPO < 5 min; RTO < 30 min | Multi-AZ, warm DR in-jurisdiction | Synthetic probes; T-44 | M6 |
| Latency | NFR-01: TTFT < 1.0 s p95; NFR-02: SAR < 30 s | Design 6.5 budget; parallel steps; reranker deadline | T-15, T-33 | M2, M4, M6 |
| Throughput | NFR-03: 500 RPS peak | HPA on gateway and retrieval; quotas; AML capacity reserved | T-15 | M6 |
| Provider independence | NFR-15 (OD-9) | SLM tier, degraded modes | T-50 | M6 |
| Observability | NFR-14: alerts < 2 min | OTel stack, Langfuse, burn-rate alerts | T-48 | M1, M6 |
| Cost / FinOps | NFR-10: cap (OD-3), cache > 35%, −40% per request | Cache, cascade, prompt caching, budget guard, GPU scale-down | T-17, T-19; monthly FinOps review | M6 |
| Idempotency, retries | Every external call and queue | `alert_id` idempotency; retries with backoff and jitter; DLQs on MSK/Event Hubs; per-tool timeouts | T-26, fault tests in T-04 | M3 |
| AI quality | NFR-11 | Evaluation service, HITL | T-10, T-28, T-31, T-49 | M2-M6 |
| Accessibility, usability | NFR-12, NFR-13 | React components with axe in CI | T-46, T-47 | M4, M6 |
| Compliance mapping | NFR-08 | DPIA, MRM pack, EU AI Act docs, 17a-4 WORM | T-41, T-52 | M0, M5, M6 |

---

## 14. Risks and Kill-Switches

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Owner | Retired at |
|---|---|:-:|:-:|---|---|---|---|
| R1 | Measured time saving is far below 65% (benefit case fails) | M | H | M0-02 baseline < 4 h; shadow shows small saving | Gate 0 and Gate 2 kill switches; RAG and gateway still deliver value | Programme sponsor | M5 |
| R2 | No usable disposition labels or gold sets | H | H | M0-05 report; SME capacity not assigned | Baseline engine score in shadow; labels accrue via FR-HITL-03; gold-set owners in OD-11 | Head of Global Compliance | M1 |
| R3 | No zero-retention managed model approved in a region (esp. EU) | M | H | Procurement delays in M0-03 | Alternative provider per attestation; SLM tier; Gate 0 kill switch | CTO office | M0 |
| R4 | Unsupported claim in a SAR reaches an officer | M | H | T-32 escapes; officer edits of facts | Ledger + verifier + entity match; seeded tests per release; template-slot fallback | AI lead | M5 |
| R5 | PII crosses a region via logs, cache, replicas or embeddings | L | H | T-05 or T-06 findings | Sovereign cells, policy tests, egress canary | CISO, DPOs | M6 (then continuous) |
| R6 | TTFT < 1 s missed | M-H | M | M2 load test above 1.2 s | Parallel pre-processing, streaming before verification, cache, reranker deadline; accept 1.2 s interim | SRE lead | M6 |
| R7 | Prompt injection via documents or SWIFT free text | M | H | T-22 failures | Data-as-data templates, classifier, read-only tools | CISO | M4 |
| R8 | Automation bias: officers rubber-stamp drafts | M | H | Falling edit rates with stable seeded-error misses | Seeded-error QA, per-section acknowledgement, training, T-42 | Head of Global Compliance | continuous |
| R9 | APAC regional outage with no in-jurisdiction DR | L | H | OD-2 unresolved at M6 | Documented exception; decision by DPO APAC | DPO APAC | M6 |
| R10 | SAR templates (Q-1) or INT-06 contract late | M | M | OD-7 / OD-15 past due | Pilot in FinCEN region; file export default | Head of Global Compliance | M4 |
| R11 | RAG usage far above assumption breaks the cap | M | M | Spend trend > 80% of cap | Quotas, cascade, cache, budget guard; confirm average load (O-1) | FinOps | M6 |
| R12 | Two search engines behave differently across regions | M | M | Conformance suite failures | ADR-4 conformance suite on every change | Retrieval lead | M3 |
| R13 | Team size or offshore delivery limited by data-access rules | M | M | Access approvals refused for offshore staff | Onshore roles for regulated data; synthetic data in dev (ADR-6) | Programme sponsor | M0 |

**Kill / pivot rules for the top risks**
- **R1:** if the Gate 2 measured time reduction is < 36% (NPV break-even), stop AML scale-up, keep gateway and RAG, re-plan. Decision: Steering Committee, on T-49 evidence.
- **R2:** if no usable dispositions exist at M1 exit, ship the sanctions agent with the engine-score baseline in shadow only and drop the ranker from Gate 2 criteria. Decision: Head of Global Compliance with MRM.
- **R3:** if no zero-retention model is approved in any region by end of M0, stop (strategy Gate 0). If only one region lacks one, that region runs SLM-only for in-scope workloads or waits. Decision: CTO office.
- **R4:** any unsupported claim found in a filed SAR triggers the kill switch for the SAR agent within 15 minutes and a root-cause review; resume only with MRM sign-off.

---

## 15. Definition of Done and Hand-off

**Definition of done (task):** code reviewed; unit tests and the listed T- tests pass in CI; telemetry present with no PII or secrets; docstrings carry `Implements:` IDs; runbook or docs updated; traceability row updated; verified by a run, not by belief.
**Definition of done (milestone):** all exit criteria met with evidence attached to the gate pack; open decisions due in that milestone decided; risks due for retirement reviewed; no H gap open without an owner-approved exception.

| Role | Starts with | Reads first | Deliverable | Done when |
|---|---|---|---|---|
| developer | M0-07 scaffold, then M1-03, M1-05 | Design 3, 5, 6; this plan 6, 8, 9; requirements 5.2, 5.6 | Gateway, redaction, vault, audit services with unit tests | M1 exit tests green in staging |
| tester | M1-12 integration rig and synthetic data; T-03, T-20, T-21 first | Requirements 5 and 14 (acceptance criteria); this plan 11 | `qe/itest`, `qe/e2e`, `qe/nft` suites for this app, written from requirements, not code | Suites run nightly; each T- test references its FR IDs |
| devops-engineer | M0-08 CI, M0-09 Terraform foundation | Design 9, 9.4, 12; pages 2, 3, 7, 11; this plan 12 | Workflows in `.github/`, Terraform in `deploy/<use-case>/`, policy checks | Plans clean and policy tests green; nothing applied without approval |
| data / AI | M0-04, M0-05, M0-06, M1-01 | Algorithm report 5, 7, 10; this plan 7 | Samples profiled, label report, gold sets, evaluation harness | Gate 0 evidence delivered; harness in CI |
| business owners | M0-01 decisions; M0-02 baseline; M0-03 contracts | Section 4 and 5.2 of this plan; strategy 3J | Signed decision log, baseline, attestations, DPIA, MRM plan | Gate 0 review held |

---

## 16. Backlog

| Item | Reason deferred | Trigger to revisit |
|---|---|---|
| Cross-case graph store (Neptune / Neo4j / Cosmos Gremlin) | Per-case NetworkX meets FR-AGT-06 | Investigators need network queries across cases |
| Graph ML risk scoring (algorithm 7.3 Rank 2) | Needs labelled cases at volume | ≥ 12 months of confirmed outcomes |
| Learned cascade router | Rule-based router is auditable | Cost per request plateaus above target |
| Feature store | Only one model uses features | A second model reuses sanctions features |
| LoRA on non-PII regulatory text for the SLM | Only if SLM-only quality fails (R-4) | T-50 below agreed quality |
| Hong Kong cell | OD-2 / Q-3 | DPO APAC decision |
| PRC deployment | Out of scope (Q-5) | Separate programme |
| Credit and customer risk models | Out of scope (Q-4) | Separate approval |
| `drawio_inventory.py` icon counting fix | Tooling only (GAP-22) | Next skill maintenance |

---

## Appendix A. Diagram Inventory (full)

See [`design/diagram-inventory.md`](design/diagram-inventory.md), generated on 2026-12-20 by `python -I .agents/skills/ai-engineering-implementation-planner/scripts/drawio_inventory.py apps/globalbank-sovereign-aml-ai-platform/docs/design/architecture.drawio`.

## Appendix B. Assumptions Register

| ID | Assumption | Source | Impact if wrong | Confirm by |
|---|---|---|---|---|
| AS-01 | Build team 35 FTE, 12 months, 70% offshore | Financial model DEL-01, LOC-05 | Calendar and cost | OD-13, M0 |
| AS-02 | 12,000 cases/month; 3x peak | Financial parameters NFR-01 | Capacity sizing; benefit | OD-5, M0-02 |
| AS-03 | 3.78M RAG queries/month (about 5 RPS average) | Financial parameters NFR-01b | Cost cap; GPU sizing | O-1, M2 |
| AS-04 | 300,000 documents/month; 500 GB corpus | Financial parameters NFR-03/04 | Ingestion sizing | M0-04 |
| AS-05 | Gold set sizes (300-500 questions per jurisdiction; 50-100 SARs per template) | This plan | Statistical power of gates | OD-11, MRM |
| AS-06 | Work-package estimates | This plan | Calendar | Team estimation of beads |
| AS-07 | Pilot region NA | ADR-10 | Order of SAR templates and Azure work | OD-8 |
| AS-08 | Masked data acceptable in staging; real data only in enclave | ADR-6 | Test realism | DPOs, M0-12 |
| AS-09 | SLM-tier RTO is best effort | GAP-16 | DR GPU cost | OD-12 |
| AS-10 | Run team 14 FTE from go-live | Financial parameters OTH-01 | Operability | M6 |

---

## Plan quality checklist (tick before reporting)

- [x] Every requirement has a row in section 3 and at least one test ID (49 FRs, 15 NFRs, 8 BRs)
- [x] Every diagram component is traced to a requirement or flagged (section 3, last table)
- [x] Gap table quotes both sides of each conflict, with severity and owner (section 4)
- [x] Out-of-scope rules appear as enforceable guardrails and have tests (section 1)
- [x] Each milestone has measurable exit criteria and a continue/stop rule (section 10)
- [x] Riskiest assumptions are tested in the earliest milestones (baseline, labels, model approvals, residency in M0-M2)
- [x] Estimates are ranges with a basis; calendar shown only against an explicitly assumed team size (OD-13)
- [x] Placeholders and unknown numbers are marked ASSUMPTION/TBD with an owner
- [x] Verified vs inferred vs assumed statements are labelled
- [x] Hand-off table is complete; no commits, pushes or issue creation done
