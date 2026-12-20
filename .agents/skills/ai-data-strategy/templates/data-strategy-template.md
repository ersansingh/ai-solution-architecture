# Data Strategy & Architecture - <Use Case Name>

| Field | Value |
|---|---|
| Use case | `apps/<use-case>/` |
| Inputs read | <requirements, algorithm recommendation, system design - with paths> |
| Status | Decision-grade / Indicative - confirm assumptions before design sign-off |
| Primary platform decision | <one line> |
| Date | <YYYY-MM-DD> |

## 0. Data Readiness

| Parameter | Priority | Value | Status (GIVEN / DERIVED / ASSUMED) | Source / confidence |
|---|---|---|---|---|
| Target cloud(s) | P0 | | | |
| Existing data platform | P0 | | | |
| Sources and modalities | P0 | | | |
| Volume and growth | P0 | | | |
| Freshness / latency | P0 | | | |
| Regulation and residency | P0 | | | |
| Sensitive data classes | P0 | | | |
| AI workload type | P1 | | | |
| ... | | | | |

## 1. Executive Summary

- The decision in 3-5 bullets: platform pattern, table format, AI data layer, governance anchor, first milestone.
- What was rejected and why (one line each).
- Top 3 risks and the assumptions the reader must confirm.

## 2. Data Landscape

### 2.1 Source inventory
| Source | Modality | Volume / growth | Change pattern | Freshness need | Owner | Sensitivity | Residency |
|---|---|---|---|---|---|---|---|

### 2.2 Data products
| Data product | Layer | Owner | Consumers | Contract (schema, SLA, quality thresholds) |
|---|---|---|---|---|

### 2.3 Classification and handling
| Class | Where it appears | Handling rule (mask / tokenize / exclude from embeddings / region lock) |
|---|---|---|

## 3. Platform Pattern Decision

### 3.1 Options considered
### 3.2 Weighted decision matrix
| Criterion | Weight | Option A | Option B | Option C |
|---|---|---|---|---|
| **Weighted total** | 100% | | | |

### 3.3 Decision and ownership boundary
| Component | Ownership (cloud-native / platform vendor / open source / third party) | Operated by |
|---|---|---|

## 4. Target Data Architecture

Diagram (7 bands: Sources -> Ingestion -> Lakehouse storage -> Processing -> AI / ML -> Consumption; Governance & Security and Network & Platform foundation underneath; coloured by ownership). Link `data-architecture.drawio` or embed Mermaid.

### 4.1 Cross-cloud service map (only capabilities in scope)
| Capability | Chosen service | AWS equivalent | Azure equivalent | GCP equivalent | Equivalence level | Note |
|---|---|---|---|---|---|---|

## 5. Ingestion and Integration
| Source | Mode (batch / CDC / stream / file / API) | Service | Landing | Frequency | Entry quality checks |
|---|---|---|---|---|---|

Orchestration, schema registry and data contracts.

## 6. Storage, Lakehouse Layers and Formats

### 6.1 Medallion layers
| Layer | Location | Table format | Retention | Owner | Quality gate to enter | Readers |
|---|---|---|---|---|---|---|
| Bronze | | | | | | |
| Silver | | | | | | |
| Gold | | | | | | |

### 6.2 Table format, file format and catalog decision
Chosen format, engines it must work with (tested), alternatives rejected.

## 7. Processing, Compute and Consumption
Engines per workload, transformation framework, BI / semantic layer, APIs, sharing.

## 8. AI Data Layer
### 8.1 Training data and versioning
### 8.2 Feature store (or why not)
### 8.3 Vector retrieval (chunking, embeddings, index, search type, store choice, quality metrics) (or why not)
### 8.4 Graph (or why not)
### 8.5 AI asset governance (datasets, features, embeddings, prompts, models, outputs)

## 9. Governance, Security and Privacy
| Capability | Service | Scope | How it is verified |
|---|---|---|---|
| Catalog / discovery | | | |
| Lineage | | | |
| Data quality | | | |
| Fine-grained access | | | tested on engines: ... |
| Classification / masking | | | |
| Audit | | | |
| Identity / secrets / keys | | | |
| Network isolation | | | |

Regulation -> control mapping. Operating model and RACI.

## 10. Operations, FinOps and Resilience
Monitoring and data SLOs; cost drivers and billing model per engine; RPO / RTO per data product; IaC and CI/CD promotion gates.

## 11. Roadmap
| Phase | Duration | Workstreams delivered | Exit criteria |
|---|---|---|---|
| Foundation | | | |
| Pilot | | | |
| Scale | | | |
| Optimize | | | |

## 12. Risks
| Risk | Impact | Probability | Mitigation | Owner |
|---|---|---|---|---|

## 13. Architecture Decision Records
### ADR-D01 <title>
Context / Options / Decision / Consequences.

## 14. Open Questions and Vendor Verifications
- <item> - owner - due
