# Draw.io inventory: `architecture.drawio`

Pages: 13

| Page | Components | Edges | Icons | Issues |
|---|---:|---:|---:|---|
| 1. Logical Architecture | 55 | 11 | 0 | 0 |
| 2. Infrastructure (Multi-Region Sovereign Cells) | 38 | 5 | 0 | 0 |
| 3. Infrastructure (Region Detail, NA / AWS) | 43 | 11 | 0 | 0 |
| 4. Data Architecture | 38 | 8 | 0 | 0 |
| 5. MLOps / LLMOps CI-CD Pipeline | 21 | 10 | 0 | 0 |
| 6. Model Serving & Sovereign AI Gateway | 25 | 16 | 0 | 0 |
| 7. Security & Governance | 27 | 6 | 0 | 0 |
| 8. Monitoring & Operations | 24 | 3 | 0 | 0 |
| 9. Data Lineage & Privacy Governance | 24 | 17 | 0 | 0 |
| 10. AI Governance, Safety & HITL | 24 | 18 | 0 | 0 |
| 11. Resilience, HA & Multi-Provider Fallback | 29 | 14 | 0 | 0 |
| 12. Multi-Agent Orchestration & Tool Execution | 25 | 21 | 0 | 0 |
| 13. FinOps & Semantic Cache Cost Optimisation | 35 | 12 | 0 | 0 |

## 1. Logical Architecture (GlobalBank Sovereign AI Platform: Logical Architecture (one sovereign cell per region))

**(ungrouped)**

- AML analyst _(component)_
- Compliance officer / MLRO _(component)_
- Advisor / banker _(component)_
- MRM / auditor _(component)_
- SRE _(component)_
- 🔐 Security: Okta / Entra ID (MFA, ABAC) | KMS / Key Vault CMK | TLS 1.3 + mTLS | Egress firewall + PII scanner | Secrets Manager / Key Vault | Workload identity _(component)_
- 📊 Operations: OpenTelemetry | Prometheus / Mimir, Loki, Tempo, Grafana | Langfuse LLM traces | Drift & edit-rate monitors | Alertmanager -> PagerDuty | Kill switch _(component)_
- 🏗️ Infrastructure per region: VPC / VNet, 3 AZs | EKS / AKS private clusters (app + GPU pools) | PrivateLink / Private Endpoints | Direct Connect / ExpressRoute _(component)_
- 🌐 Global control plane (no customer data): GitHub | signed images | ArgoCD per region | OPA bundles | feature flags / kill switch | masked FinOps roll-up _(component)_
- Hard rules: agents are read-only (BR-04) · no PII to any model unredacted (BR-02) · no PII-bearing request leaves its region (BR-01) · every SAR needs four-eyes approval (BR-03) · no release without evaluation + MRM sign-off (BR-06) _(component)_

**User Layer**

- 🕵️ Analyst Workbench (case, trace, evidence) _(component)_
- ✅ Officer Review Console (diff, four-eyes) _(component)_
- 💬 Advisor Assistant (streaming, citations) _(component)_
- 📑 MRM & Audit Portal _(component)_
- 📊 SRE / FinOps Console _(component)_

**Application Layer**

- 🛡️ WAF + ALB / App Gateway _(component)_
- 🧭 Home-region routing (IdP claim) _(component)_
- 🗂️ Case BFF _(component)_
- ✍️ Review BFF _(component)_
- ⚡ Assistant BFF (SSE) _(component)_

**API Layer**

- 🔐 Regional API gateway (OIDC, MFA) _(component)_
- ⏱️ Quotas & rate limits _(component)_
- 🔒 Service mesh (mTLS) _(component)_
- 🧰 Tool Registry API (read-only) _(component)_
- 📤 Approved-SAR export API _(component)_

**Sovereign AI Gateway**

- 📜 OPA policy: region pin, ZDR endpoint check _(component)_
- 🧽 PII redaction + token vault _(component)_
- 🚧 Input guardrails (injection classifier) _(component)_
- 🗃️ Semantic cache (entitlement-scoped) _(component)_
- 🔀 Cascade router _(component)_
- 🔌 Circuit breakers / failover _(component)_
- 🧪 Output guardrails + PII scan _(component)_
- 💰 Budget guard _(component)_

**AI / ML Services**

- 🧠 Supervisor state machine _(component)_
- 🔎 Sanctions agent + LightGBM ranker _(component)_
- 🕸️ Tracing agent (graph + typology rules) _(component)_
- 📝 SAR agent (claim ledger + verifier) _(component)_
- 📚 RAG service (hybrid + rerank + verify) _(component)_
- 🖥️ KServe / vLLM: SLM, BGE-M3, reranker _(component)_
- ☁️ Managed LLM in-region (Bedrock / Foundry) _(component)_

**Data Layer**

- Case store (PostgreSQL) _(database)_
- Token vault (CMK) _(database)_
- Hybrid index (OpenSearch / AI Search) _(database)_
- Bronze / Silver / Gold lake _(database)_
- Model & prompt registry _(database)_
- WORM audit store _(database)_
- Event bus (MSK / Event Hubs) _(database)_

**Bank Systems (read-only)**

- 🚨 Transaction monitoring (INT-01) _(component)_
- 🏦 Core banking SQL (INT-02) _(component)_
- 💱 SWIFT MT / MX (INT-03) _(component)_
- ⚖️ Sanctions / PEP engine (INT-04) _(component)_
- 🪪 KYC / CDD (INT-05) _(component)_
- 📄 SharePoint policies (INT-07) _(component)_
- 📮 Case mgmt / SAR filing (INT-06) _(component)_
- 🛰️ SIEM / SOC (INT-11) _(component)_

**Connections**

- AML analyst -> 🕵️ Analyst Workbench (case, trace, evidence) [uses]
- Compliance officer / MLRO -> ✅ Officer Review Console (diff, four-eyes) [uses]
- Advisor / banker -> 💬 Advisor Assistant (streaming, citations) [uses]
- MRM / auditor -> 📑 MRM & Audit Portal [uses]
- SRE -> 📊 SRE / FinOps Console [uses]
-  ->  [HTTPS / SSE]
-  ->  [REST]
-  ->  [model calls]
-  ->  [redacted prompts]
-  ->  [read / write]
-  ->  [CDC / connectors (read-only)]

**Components with no connection:** 🛡️ WAF + ALB / App Gateway; 🧭 Home-region routing (IdP claim); 🗂️ Case BFF; ✍️ Review BFF; ⚡ Assistant BFF (SSE); 🔐 Regional API gateway (OIDC, MFA); ⏱️ Quotas & rate limits; 🔒 Service mesh (mTLS); 🧰 Tool Registry API (read-only); 📤 Approved-SAR export API; 📜 OPA policy: region pin, ZDR endpoint check; 🧽 PII redaction + token vault; 🚧 Input guardrails (injection classifier); 🗃️ Semantic cache (entitlement-scoped); 🔀 Cascade router; 🔌 Circuit breakers / failover; 🧪 Output guardrails + PII scan; 💰 Budget guard; 🧠 Supervisor state machine; 🔎 Sanctions agent + LightGBM ranker; 🕸️ Tracing agent (graph + typology rules); 📝 SAR agent (claim ledger + verifier); 📚 RAG service (hybrid + rerank + verify); 🖥️ KServe / vLLM: SLM, BGE-M3, reranker; ☁️ Managed LLM in-region (Bedrock / Foundry); Case store (PostgreSQL); Token vault (CMK); Hybrid index (OpenSearch / AI Search); Bronze / Silver / Gold lake; Model & prompt registry; WORM audit store; Event bus (MSK / Event Hubs); 🚨 Transaction monitoring (INT-01); 🏦 Core banking SQL (INT-02); 💱 SWIFT MT / MX (INT-03); ⚖️ Sanctions / PEP engine (INT-04); 🪪 KYC / CDD (INT-05); 📄 SharePoint policies (INT-07); 📮 Case mgmt / SAR filing (INT-06); 🛰️ SIEM / SOC (INT-11); 🔐 Security: Okta / Entra ID (MFA, ABAC) | KMS / Key Vault CMK | TLS 1.3 + mTLS | Egress firewall + PII scanner | Secrets Manager / Key Vault | Workload identity; 📊 Operations: OpenTelemetry | Prometheus / Mimir, Loki, Tempo, Grafana | Langfuse LLM traces | Drift & edit-rate monitors | Alertmanager -> PagerDuty | Kill switch; 🏗️ Infrastructure per region: VPC / VNet, 3 AZs | EKS / AKS private clusters (app + GPU pools) | PrivateLink / Private Endpoints | Direct Connect / ExpressRoute; 🌐 Global control plane (no customer data): GitHub | signed images | ArgoCD per region | OPA bundles | feature flags / kill switch | masked FinOps roll-up; Hard rules: agents are read-only (BR-04) · no PII to any model unredacted (BR-02) · no PII-bearing request leaves its region (BR-01) · every SAR needs four-eyes approval (BR-03) · no release without evaluation + MRM sign-off (BR-06)

## 2. Infrastructure (Multi-Region Sovereign Cells) (Infrastructure: Three Sovereign Regional Cells on Two Clouds)

**(ungrouped)**

- 🌐 Global control plane (no customer data): GitHub · container registry (regional replicas, signed images) · Terraform per region · ArgoCD per region · kill-switch flags · masked FinOps / SLO roll-up _(component)_
- Cross-region active-active applies only to stateless, PII-free functions. Customer workloads fail over within their jurisdiction (AD-10, conflict C1). _(component)_

**VPC / VNet (3 AZs, private)**

- WAF + ALB _(component)_ `aws:waf`
- EKS (app pool) _(component)_ `aws:eks`
- EC2 g5 GPU pool (vLLM / KServe) _(component)_ `aws:ec2`
- Amazon Bedrock (Claude, in-region) _(component)_ `aws:bedrock`
- OpenSearch Service (hybrid index) _(component)_ `aws:opensearch_service`
- ElastiCache Valkey (semantic cache) _(component)_ `aws:elasticache`
- Aurora PostgreSQL (case store, vault) _(component)_ `aws:aurora`
- S3 + Object Lock (lake, WORM) _(component)_ `aws:s3`
- Amazon MSK _(component)_ `aws:managed_streaming_for_kafka`
- AWS KMS (CMK) _(component)_ `aws:key_management_service`
- PrivateLink endpoints _(component)_ `aws:vpc_endpoints`
- Direct Connect (bank DC) _(component)_ `aws:direct_connect`
- App Gateway WAF v2 _(component)_ `azure2:networking/Application_Gateways`
- AKS (app pool) _(component)_ `azure2:containers/Kubernetes_Services`
- AKS GPU pool NVadsA10 v5 _(component)_ `azure2:compute/Virtual_Machine`
- Foundry / Azure OpenAI (EU data zone) _(component)_ `azure2:ai_machine_learning/Azure_OpenAI`
- Azure AI Search (hybrid index) _(component)_ `azure2:app_services/Search_Services`
- Azure Cache for Redis Enterprise _(component)_ `azure2:databases/Cache_Redis`
- PostgreSQL Flexible (case store, vault) _(component)_ `azure2:databases/Azure_Database_PostgreSQL_Server`
- ADLS Gen2 + immutable blob _(component)_ `azure2:storage/Storage_Accounts`
- Event Hubs Premium _(component)_ `azure2:analytics/Event_Hubs`
- Key Vault Managed HSM _(component)_ `azure2:security/Key_Vaults`
- Private Endpoints _(component)_ `azure2:networking/Private_Link`
- ExpressRoute (bank DC) _(component)_ `azure2:networking/ExpressRoute_Circuits`
- WAF + ALB _(component)_ `aws:waf`
- EKS (app pool) _(component)_ `aws:eks`
- EC2 g5 GPU pool (vLLM / KServe) _(component)_ `aws:ec2`
- Amazon Bedrock (Claude, in-region) _(component)_ `aws:bedrock`
- OpenSearch Service (hybrid index) _(component)_ `aws:opensearch_service`
- ElastiCache Valkey (semantic cache) _(component)_ `aws:elasticache`
- Aurora PostgreSQL (case store, vault) _(component)_ `aws:aurora`
- S3 + Object Lock (lake, WORM) _(component)_ `aws:s3`
- Amazon MSK _(component)_ `aws:managed_streaming_for_kafka`
- AWS KMS (CMK) _(component)_ `aws:key_management_service`
- PrivateLink endpoints _(component)_ `aws:vpc_endpoints`
- Direct Connect (bank DC) _(component)_ `aws:direct_connect`

**Connections**

- 🌐 Global control plane (no customer data): GitHub · container registry (regional replicas, signed images) · Terraform per region · ArgoCD per region · kill-switch flags · masked FinOps / SLO roll-up -> AWS: North America cell [signed images, config, kill-switch flags]
- 🌐 Global control plane (no customer data): GitHub · container registry (regional replicas, signed images) · Terraform per region · ArgoCD per region · kill-switch flags · masked FinOps / SLO roll-up -> Azure: Europe cell [signed images, config, kill-switch flags]
- 🌐 Global control plane (no customer data): GitHub · container registry (regional replicas, signed images) · Terraform per region · ArgoCD per region · kill-switch flags · masked FinOps / SLO roll-up -> AWS: Asia-Pacific cell [signed images, config, kill-switch flags]
- AWS: North America cell --> Azure: Europe cell [❌ PII / prompts / embeddings / logs BLOCKED]
- Azure: Europe cell --> AWS: Asia-Pacific cell [❌ PII / prompts / embeddings / logs BLOCKED]

**Components with no connection:** WAF + ALB; EKS (app pool); EC2 g5 GPU pool (vLLM / KServe); Amazon Bedrock (Claude, in-region); OpenSearch Service (hybrid index); ElastiCache Valkey (semantic cache); Aurora PostgreSQL (case store, vault); S3 + Object Lock (lake, WORM); Amazon MSK; AWS KMS (CMK); PrivateLink endpoints; Direct Connect (bank DC); App Gateway WAF v2; AKS (app pool); AKS GPU pool NVadsA10 v5; Foundry / Azure OpenAI (EU data zone); Azure AI Search (hybrid index); Azure Cache for Redis Enterprise; PostgreSQL Flexible (case store, vault); ADLS Gen2 + immutable blob; Event Hubs Premium; Key Vault Managed HSM; Private Endpoints; ExpressRoute (bank DC); WAF + ALB; EKS (app pool); EC2 g5 GPU pool (vLLM / KServe); Amazon Bedrock (Claude, in-region); OpenSearch Service (hybrid index); ElastiCache Valkey (semantic cache); Aurora PostgreSQL (case store, vault); S3 + Object Lock (lake, WORM); Amazon MSK; AWS KMS (CMK); PrivateLink endpoints; Direct Connect (bank DC); Cross-region active-active applies only to stateless, PII-free functions. Customer workloads fail over within their jurisdiction (AD-10, conflict C1).

**Duplicate labels:** AWS KMS (CMK); Amazon Bedrock (Claude, in-region); Amazon MSK; Aurora PostgreSQL (case store, vault); Direct Connect (bank DC); EC2 g5 GPU pool (vLLM / KServe); EKS (app pool); ElastiCache Valkey (semantic cache); OpenSearch Service (hybrid index); PrivateLink endpoints; S3 + Object Lock (lake, WORM); WAF + ALB

## 3. Infrastructure (Region Detail, NA / AWS) (Infrastructure Detail: NA Cell, AWS us-east-1 (3 AZs) with us-west-2 Warm Standby)

**(ungrouped)**

- Bank users (home_region = na) _(component)_ `aws:client`
- Bank data centre (core banking, SWIFT, sanctions engine) _(component)_ `aws:corporate_data_center`

**Region us-east-1**

- AWS WAF _(component)_ `aws:waf`
- Internet gateway _(component)_ `aws:internet_gateway`
- Bedrock (Claude) via PrivateLink _(component)_ `aws:bedrock`
- S3 + Object Lock (gateway endpoint) _(component)_ `aws:s3`
- KMS (CMK) _(component)_ `aws:key_management_service`
- Secrets Manager _(component)_ `aws:secrets_manager`
- ECR (signed images) _(component)_ `aws:ecr`
- CloudWatch (infra only) _(component)_ `aws:cloudwatch`

**Public 10.10.0.0/24**

- ALB _(component)_ `aws:elastic_load_balancing`
- NAT -> Network Firewall _(component)_ `aws:nat_gateway`

**Private app 10.10.16.0/20**

- EKS app nodes (gateway, RAG, agents) _(component)_ `aws:eks`
- Security groups _(component)_ `aws:security_group`

**Private GPU 10.10.64.0/21**

- g5 GPU nodes (vLLM / KServe) _(component)_ `aws:ec2`
- KServe autoscaler _(component)_ `aws:eks`

**Private data 10.10.96.0/22**

- Aurora writer _(component)_ `aws:aurora`
- OpenSearch node _(component)_ `aws:opensearch_service`
- ElastiCache _(component)_ `aws:elasticache`
- MSK broker _(component)_ `aws:managed_streaming_for_kafka`

**Public 10.10.1.0/24**

- NAT -> Network Firewall _(component)_ `aws:nat_gateway`

**Private app 10.10.32.0/20**

- EKS app nodes (gateway, RAG, agents) _(component)_ `aws:eks`
- Security groups _(component)_ `aws:security_group`

**Private GPU 10.10.72.0/21**

- g5 GPU nodes (vLLM / KServe) _(component)_ `aws:ec2`

**Private data 10.10.100.0/22**

- Aurora reader _(component)_ `aws:aurora`
- OpenSearch node _(component)_ `aws:opensearch_service`
- ElastiCache _(component)_ `aws:elasticache`
- MSK broker _(component)_ `aws:managed_streaming_for_kafka`

**Public 10.10.2.0/24**

- NAT -> Network Firewall _(component)_ `aws:nat_gateway`

**Private app 10.10.48.0/20**

- EKS app nodes (gateway, RAG, agents) _(component)_ `aws:eks`
- Security groups _(component)_ `aws:security_group`

**Private GPU 10.10.80.0/21**

- g5 GPU nodes (vLLM / KServe) _(component)_ `aws:ec2`

**Private data 10.10.104.0/22**

- Aurora reader _(component)_ `aws:aurora`
- OpenSearch node _(component)_ `aws:opensearch_service`
- ElastiCache _(component)_ `aws:elasticache`
- MSK broker _(component)_ `aws:managed_streaming_for_kafka`

**AWS Cloud**

- Direct Connect (2 x 10 Gbps) _(component)_ `aws:direct_connect`
- Transit Gateway _(component)_ `aws:transit_gateway`

**Region us-west-2: warm standby (same jurisdiction)**

- Aurora Global DB secondary _(component)_ `aws:aurora`
- S3 CRR replica (Object Lock) _(component)_ `aws:s3`
- EKS (min size, GitOps-ready) _(component)_ `aws:eks`
- GPU pool at 0 (pre-pulled images) _(component)_ `aws:ec2`
- Bedrock us-west-2 (secondary tier) _(component)_ `aws:bedrock`

**Connections**

- Bank users (home_region = na) -> AWS WAF [HTTPS (TLS 1.3)]
- AWS WAF -> ALB [filtered]
- ALB -> EKS app nodes (gateway, RAG, agents) [to ingress]
- EKS app nodes (gateway, RAG, agents) -> g5 GPU nodes (vLLM / KServe) [gRPC (mTLS)]
- EKS app nodes (gateway, RAG, agents) -> Bedrock (Claude) via PrivateLink [PrivateLink (redacted prompts)]
- EKS app nodes (gateway, RAG, agents) -> OpenSearch node [hybrid query + RLS filter]
- Bank data centre (core banking, SWIFT, sanctions engine) -> Direct Connect (2 x 10 Gbps) [private]
- Direct Connect (2 x 10 Gbps) -> Transit Gateway [BGP]
- Transit Gateway -> VPC 10.10.0.0/16 (no internet route from workload subnets) [read-only connectors]
- Aurora writer --> Aurora Global DB secondary [replication < 5 min (RPO)]
- S3 + Object Lock (gateway endpoint) --> S3 CRR replica (Object Lock) [CRR]

**Components with no connection:** Internet gateway; NAT -> Network Firewall; Security groups; KServe autoscaler; OpenSearch node; ElastiCache; MSK broker; NAT -> Network Firewall; Security groups; g5 GPU nodes (vLLM / KServe); Aurora reader; OpenSearch node; ElastiCache; MSK broker; NAT -> Network Firewall; Security groups; g5 GPU nodes (vLLM / KServe); Aurora reader; ElastiCache; MSK broker; KMS (CMK); Secrets Manager; ECR (signed images); CloudWatch (infra only); EKS (min size, GitOps-ready); GPU pool at 0 (pre-pulled images); Bedrock us-west-2 (secondary tier)

**Duplicate labels:** Aurora reader; EKS app nodes (gateway, RAG, agents); ElastiCache; MSK broker; NAT -> Network Firewall; OpenSearch node; Security groups; g5 GPU nodes (vLLM / KServe)

## 4. Data Architecture (Data Architecture (per region): Sources -> Ingestion -> Lake -> Serving Stores -> Consumers)

**Sources (read-only)**

- 🚨 TM alerts (INT-01) _(component)_
- 🏦 Core banking SQL (read replica / CDC) _(component)_
- 💱 SWIFT MT103 / MT202, ISO 20022 pacs / camt _(component)_
- 🪪 KYC / CDD records + documents _(component)_
- ⚖️ Sanctions engine results _(component)_
- 📄 SharePoint policy libraries _(component)_
- ✅ HITL decisions (labels for ranker) _(component)_

**Ingestion**

- MSK / Event Hubs (alerts, change events) _(database)_
- 🔄 CDC / batch (Glue / Data Factory) _(component)_
- 🧾 SWIFT / ISO 20022 parser (deterministic) _(component)_
- 🚫 Quarantine (malformed messages) _(component)_
- 📥 Document loader + OCR (table-aware PDF) _(component)_
- 🔔 SharePoint change feed (< 24 h) _(component)_

**Lake (S3 / ADLS Gen2), regional**

- 🥉 Bronze: raw, immutable, source metadata _(database)_
- 🥈 Silver: parsed, redacted, tagged (region, jurisdiction, role, class, version) _(database)_
- 🥇 Gold: case views, curated policy corpus, ranker features _(database)_
- 🧽 Redaction + tokenisation (Presidio) -> token vault _(component)_

**Processing (in-region GPU)**

- ✂️ Structure-aware chunking (300-600 tok, parent) _(component)_
- 🔢 BGE-M3 embeddings _(component)_
- 🧮 Name-match features (Jaro-Winkler, phonetic) _(component)_
- 🕸️ Per-case transaction graph _(component)_
- ✔️ Data quality checks (schema, completeness) _(component)_
- 🗑️ Supersede old versions _(component)_

**Serving Stores**

- Hybrid index (BM25 + dense) OpenSearch / AI Search _(database)_
- Case store (PostgreSQL) _(database)_
- Token vault (restricted) _(database)_
- Semantic cache (Redis) _(database)_
- MLflow + prompt registry _(database)_
- WORM audit (Object Lock / immutable blob) _(database)_

**Consumers**

- 📚 RAG service _(component)_
- 🧠 AML agents _(component)_
- 📈 Ranker training (in-region, masked) _(component)_
- 🖥️ Analyst / officer UI (re-identify in-region) _(component)_
- 📑 Auditor export _(component)_
- 📊 KPI reports _(component)_

**(ungrouped)**

- 🧭 Governance: tags on every record and chunk (region, jurisdiction, classification, roles) · lineage source -> chunk -> answer · retention: AML >= 5 y after closure, logs 7 y · data contracts per source _(component)_
- 📊 Data monitoring: freshness (policy owner alerts _(component)_
- Assumed volumes (financial model): 12,000 cases / month, 300,000 KYC documents / month, 500 GB initial policy corpus per platform, 60-month retention. Confirm before capacity lock (conflict C7). _(component)_

**Connections**

-  ->  [events, CDC, files]
-  -> 🥉 Bronze: raw, immutable, source metadata [land raw]
- 🥉 Bronze: raw, immutable, source metadata -> 🥈 Silver: parsed, redacted, tagged (region, jurisdiction, role, class, version) [parse + redact]
- 🥈 Silver: parsed, redacted, tagged (region, jurisdiction, role, class, version) -> 🥇 Gold: case views, curated policy corpus, ranker features [curate]
- 🥇 Gold: case views, curated policy corpus, ranker features ->  [corpus + features]
-  ->  [index / upsert]
-  ->  [query (RLS)]
- 🧾 SWIFT / ISO 20022 parser (deterministic) --> 🚫 Quarantine (malformed messages) [parse error]

**Components with no connection:** 🚨 TM alerts (INT-01); 🏦 Core banking SQL (read replica / CDC); 💱 SWIFT MT103 / MT202, ISO 20022 pacs / camt; 🪪 KYC / CDD records + documents; ⚖️ Sanctions engine results; 📄 SharePoint policy libraries; ✅ HITL decisions (labels for ranker); MSK / Event Hubs (alerts, change events); 🔄 CDC / batch (Glue / Data Factory); 📥 Document loader + OCR (table-aware PDF); 🔔 SharePoint change feed (< 24 h); 🧽 Redaction + tokenisation (Presidio) -> token vault; ✂️ Structure-aware chunking (300-600 tok, parent); 🔢 BGE-M3 embeddings; 🧮 Name-match features (Jaro-Winkler, phonetic); 🕸️ Per-case transaction graph; ✔️ Data quality checks (schema, completeness); 🗑️ Supersede old versions; Hybrid index (BM25 + dense) OpenSearch / AI Search; Case store (PostgreSQL); Token vault (restricted); Semantic cache (Redis); MLflow + prompt registry; WORM audit (Object Lock / immutable blob); 📚 RAG service; 🧠 AML agents; 📈 Ranker training (in-region, masked); 🖥️ Analyst / officer UI (re-identify in-region); 📑 Auditor export; 📊 KPI reports; 🧭 Governance: tags on every record and chunk (region, jurisdiction, classification, roles) · lineage source -> chunk -> answer · retention: AML >= 5 y after closure, logs 7 y · data contracts per source; 📊 Data monitoring: freshness (policy owner alerts; Assumed volumes (financial model): 12,000 cases / month, 300,000 KYC documents / month, 500 GB initial policy corpus per platform, 60-month retention. Confirm before capacity lock (conflict C7).

## 5. MLOps / LLMOps CI-CD Pipeline (MLOps / LLMOps: Every Model, Prompt, Agent and Tool Change Passes Evaluation and Second-Line Sign-off)

**1. Source**

- 🐙 GitHub monorepo _(component)_
- 🔀 PR + CODEOWNERS _(component)_
- 📝 Prompt / agent / tool catalogue (YAML) _(component)_

**2. CI**

- 🧹 Lint, types, unit tests _(component)_
- 📦 Build, SBOM, sign _(component)_
- 🔍 Image + IaC scans, region policy check _(component)_

**3. Evaluation suite**

- 📚 RAG faithfulness / recall (jurisdiction gold sets) _(component)_
- 📝 SAR quality + seeded hallucination tests _(component)_
- 🧨 Injection, cross-region PII, RLS leak, write-tool red team _(component)_
- ⚖️ Bias + disposition accuracy _(component)_

**4. Validate & register**

- 📊 Evaluation report attached to request _(component)_
- MLflow / asset inventory (owner, risk tier) _(database)_

**5. Deploy (per region)**

- 🚀 ArgoCD canary NA / EU / APAC _(component)_
- 👥 Shadow -> pilot -> canary 5/25/100% _(component)_
- ↩️ Auto rollback on SLO or quality regression _(component)_

**6. Monitor**

- 📉 Edit / rejection rate, abstention, PSI _(component)_
- 🔭 Langfuse + Grafana _(component)_
- 🛑 Kill switch < 15 min _(component)_

**(ungrouped)**

- MRM 2nd-line sign-off? _(component)_
- Eval thresholds met? _(component)_
- 🧪 Data pipeline (in-region): gold sets owned by Compliance (versioned, held-out split) · analyst dispositions -> ranker labels (temporal split) · officer accept/edit/reject -> SAR quality labels · masked artefacts only leave a region with DPO approval _(component)_

**Connections**

-  ->  [push / PR]
-  ->  [trigger]
-  -> Eval thresholds met? [results]
-  -> MRM 2nd-line sign-off? [validation request]
- MRM 2nd-line sign-off? ->  [signed approval]
-  ->  [telemetry]
- Eval thresholds met? ->  [pass]
- Eval thresholds met? -->  [fail: block merge]
- MRM 2nd-line sign-off? -->  [reject]
-  -->  [retrain / fix trigger (feedback loop)]

**Components with no connection:** 🐙 GitHub monorepo; 🔀 PR + CODEOWNERS; 📝 Prompt / agent / tool catalogue (YAML); 🧹 Lint, types, unit tests; 📦 Build, SBOM, sign; 🔍 Image + IaC scans, region policy check; 📚 RAG faithfulness / recall (jurisdiction gold sets); 📝 SAR quality + seeded hallucination tests; 🧨 Injection, cross-region PII, RLS leak, write-tool red team; ⚖️ Bias + disposition accuracy; 📊 Evaluation report attached to request; MLflow / asset inventory (owner, risk tier); 🚀 ArgoCD canary NA / EU / APAC; 👥 Shadow -> pilot -> canary 5/25/100%; ↩️ Auto rollback on SLO or quality regression; 📉 Edit / rejection rate, abstention, PSI; 🔭 Langfuse + Grafana; 🛑 Kill switch < 15 min; 🧪 Data pipeline (in-region): gold sets owned by Compliance (versioned, held-out split) · analyst dispositions -> ranker labels (temporal split) · officer accept/edit/reject -> SAR quality labels · masked artefacts only leave a region with DPO approval

## 6. Model Serving & Sovereign AI Gateway (Model Serving: Sovereign AI Gateway Request Pipeline and In-Region Model Tiers)

**(ungrouped)**

- Callers: RAG service, AML agents, BFFs _(component)_ `aws:client`
- Token vault _(database)_
- Redis semantic cache _(database)_
- Endpoint registry (region, ZDR, tier) _(database)_
- WORM request log _(database)_
- Budget ledger _(database)_
- Failover: breaker opens after 30 s of 5xx -> next tier within 10 s (FR-GW-02). The policy step refuses any endpoint outside the data region, so a regional outage degrades or fails in place (FR-SOV-03). _(component)_

**Sovereign AI Gateway (KServe-adjacent, per region)**

- 🔐 1. OIDC auth + app / user quota _(component)_
- 📜 2. OPA: data region == endpoint region? ZDR attestation on file? _(component)_
- 🧽 3. PII redaction (Presidio + checksums) tokens -> vault _(component)_
- 🚧 4. Injection classifier (data-as-data wrapping) _(component)_
- 🗃️ 5. Semantic cache lookup key = embedding + entitlement scope _(component)_
- 🔀 6. Cascade router (use-case quality tier) _(component)_
- 🔌 7. Circuit breaker + health primary -> secondary -> SLM _(component)_
- 🧪 8. Output guardrail, PII-leak scan, verifier hook _(component)_
- 🧾 9. Request log: model, tokens, cost, cache, redaction status _(component)_

**Managed tier (in-region, PrivateLink)**

- ☁️ claude-opus-5-5: SAR drafting, complex cross-jurisdiction _(component)_
- ☁️ claude-sonnet-5-5: RAG + agent steps _(component)_
- ☁️ claude-haiku-5-5: verifier, guardrail _(component)_

**KServe InferenceService (vLLM, GPU pool)**

- 🖥️ SLM 7-8B (floor + cascade tier) _(component)_
- 🔢 BGE-M3 embeddings _(component)_
- 📊 bge-reranker-v2-m3 _(component)_
- 🚧 Prompt-Guard-class classifier _(component)_
- ✔️ NLI claim verifier _(component)_
- 📈 LightGBM ranker (ONNX) _(component)_

**Connections**

- 🔐 1. OIDC auth + app / user quota -> 📜 2. OPA: data region == endpoint region? ZDR attestation on file? [pass]
- 📜 2. OPA: data region == endpoint region? ZDR attestation on file? -> 🧽 3. PII redaction (Presidio + checksums) tokens -> vault [pass]
- 🧽 3. PII redaction (Presidio + checksums) tokens -> vault -> 🚧 4. Injection classifier (data-as-data wrapping) [pass]
- 🚧 4. Injection classifier (data-as-data wrapping) -> 🗃️ 5. Semantic cache lookup key = embedding + entitlement scope [pass]
- 🗃️ 5. Semantic cache lookup key = embedding + entitlement scope -> 🔀 6. Cascade router (use-case quality tier) [pass]
- 🔀 6. Cascade router (use-case quality tier) -> 🔌 7. Circuit breaker + health primary -> secondary -> SLM [pass]
- 🔌 7. Circuit breaker + health primary -> secondary -> SLM -> 🧪 8. Output guardrail, PII-leak scan, verifier hook [pass]
- 🧪 8. Output guardrail, PII-leak scan, verifier hook -> 🧾 9. Request log: model, tokens, cost, cache, redaction status [pass]
- Callers: RAG service, AML agents, BFFs -> 🔐 1. OIDC auth + app / user quota [REST / gRPC (mTLS)]
- 🧽 3. PII redaction (Presidio + checksums) tokens -> vault --> Token vault [token map]
- 🗃️ 5. Semantic cache lookup key = embedding + entitlement scope --> Redis semantic cache [lookup / store]
- 📜 2. OPA: data region == endpoint region? ZDR attestation on file? --> Endpoint registry (region, ZDR, tier) [endpoint facts]
- 🧾 9. Request log: model, tokens, cost, cache, redaction status --> WORM request log [append]
- 🔌 7. Circuit breaker + health primary -> secondary -> SLM ->  [primary / secondary]
- 🔌 7. Circuit breaker + health primary -> secondary -> SLM -->  [SLM floor]
- 🗃️ 5. Semantic cache lookup key = embedding + entitlement scope --> Callers: RAG service, AML agents, BFFs [cache hit (verified answer)]

**Components with no connection:** Budget ledger; ☁️ claude-opus-5-5: SAR drafting, complex cross-jurisdiction; ☁️ claude-sonnet-5-5: RAG + agent steps; ☁️ claude-haiku-5-5: verifier, guardrail; 🖥️ SLM 7-8B (floor + cascade tier); 🔢 BGE-M3 embeddings; 📊 bge-reranker-v2-m3; 🚧 Prompt-Guard-class classifier; ✔️ NLI claim verifier; 📈 LightGBM ranker (ONNX); Failover: breaker opens after 30 s of 5xx -> next tier within 10 s (FR-GW-02). The policy step refuses any endpoint outside the data region, so a regional outage degrades or fails in place (FR-SOV-03).

## 7. Security & Governance (Security & Governance Architecture)

**Identity & Access (top-left)**

- 🔐 Okta (NA, APAC) / Entra ID (EU), MFA _(component)_
- 🏷️ ABAC claims: role, home_region, jurisdictions _(component)_
- 📜 OPA at gateway, RAG, case services _(component)_
- 🪪 Workload identity (IRSA / Azure WI) _(component)_
- 👥 Four-eyes: preparer ≠ approver _(component)_
- 🚨 Break-glass for token vault (logged) _(component)_

**Policy & Compliance (top-right)**

- 🇪🇺 EU AI Act high-risk tech documentation _(component)_
- 🏛️ SR 11-7 / OCC model risk _(component)_
- 🔏 GDPR Art. 44, PDPA, MAS TRM, HKMA _(component)_
- 🗄️ SEC 17a-4 WORM retention _(component)_
- 💳 PCI DSS v4.0 (tokenised PAN) _(component)_
- 📄 Zero-retention contract register _(component)_

**Audit & Monitoring (bottom-left)**

- WORM audit store (Object Lock / immutable) _(database)_
- 🧾 Agent traces, prompts, sources, decisions _(component)_
- 📦 Auditor case export (FR-AUD-03) _(component)_
- 🛰️ SIEM forwarder (PII-free events) _(component)_
- 📋 CloudTrail / Activity Log (control plane) _(component)_
- 📊 Residency report (0 cross-region PII) _(component)_

**Threat Protection (bottom-right)**

- 🛡️ WAF + DDoS _(component)_
- 🚧 Prompt-injection classifier _(component)_
- 🔥 Egress firewall FQDN allow-list _(component)_
- 🔍 Egress PII scanner (alert < 5 min) _(component)_
- 🔒 Read-only tools, no write path _(component)_
- 🔑 CMK per region, TLS 1.3 + mTLS _(component)_

**(ungrouped)**

- 🧭 Governance dashboard: residency, HITL, MRM status, incidents _(component)_
- Employees (regional IdP) _(component)_
- Regulators / auditors _(component)_

**Connections**

-  -->  [enforces]
-  -->  [drives controls]
-  -->  [alerts / events]
-  -> 🧭 Governance dashboard: residency, HITL, MRM status, incidents [feeds]
- Employees (regional IdP) -> 🔐 Okta (NA, APAC) / Entra ID (EU), MFA [SSO + MFA]
- Regulators / auditors -> 📦 Auditor case export (FR-AUD-03) [inspection]

**Components with no connection:** 🏷️ ABAC claims: role, home_region, jurisdictions; 📜 OPA at gateway, RAG, case services; 🪪 Workload identity (IRSA / Azure WI); 👥 Four-eyes: preparer ≠ approver; 🚨 Break-glass for token vault (logged); 🇪🇺 EU AI Act high-risk tech documentation; 🏛️ SR 11-7 / OCC model risk; 🔏 GDPR Art. 44, PDPA, MAS TRM, HKMA; 🗄️ SEC 17a-4 WORM retention; 💳 PCI DSS v4.0 (tokenised PAN); 📄 Zero-retention contract register; WORM audit store (Object Lock / immutable); 🧾 Agent traces, prompts, sources, decisions; 🛰️ SIEM forwarder (PII-free events); 📋 CloudTrail / Activity Log (control plane); 📊 Residency report (0 cross-region PII); 🛡️ WAF + DDoS; 🚧 Prompt-injection classifier; 🔥 Egress firewall FQDN allow-list; 🔍 Egress PII scanner (alert < 5 min); 🔒 Read-only tools, no write path; 🔑 CMK per region, TLS 1.3 + mTLS

## 8. Monitoring & Operations (Observability, Logging & Monitoring (in-region stacks, NFR-14))

**📥 Collection**

- OpenTelemetry SDK + collector (DaemonSet) _(component)_
- Prometheus scrape (GPU DCGM, vLLM) _(component)_
- Langfuse SDK (LLM spans, prompts) _(component)_
- Gateway request log (tokens, cost, cache) _(component)_
- Audit events -> WORM _(component)_
- Synthetic probes + PII canary _(component)_

**📊 Storage & Visualisation**

- Mimir (metrics) _(component)_
- Loki (logs) _(component)_
- Tempo (traces: API -> agent -> LLM -> index) _(component)_
- Grafana: regional health, TTFT, cost _(component)_
- AI quality dashboard: faithfulness, edit rate _(component)_
- FinOps dashboard _(component)_

**🚨 Alerting**

- SLO burn-rate (< 2 min to alert) _(component)_
- Drift: PSI, abstention, retrieval score _(component)_
- Officer rejection 10% -> 25% alert _(component)_
- Egress PII alert -> DPO + SOC _(component)_
- Budget 80% / 100% _(component)_
- Breaker open / failover event _(component)_

**🛠️ Operations**

- PagerDuty on-call (per region) _(component)_
- ServiceNow incident + AI incident report _(component)_
- Runbooks: failover, re-index, restore _(component)_
- Kill switch console (< 15 min) _(component)_
- Quarterly failover & restore drills _(component)_
- Post-incident review -> MRM _(component)_

**Connections**

-  ->  [store & index]
-  ->  [rules & thresholds]
-  ->  [page / ticket]

**Components with no connection:** OpenTelemetry SDK + collector (DaemonSet); Prometheus scrape (GPU DCGM, vLLM); Langfuse SDK (LLM spans, prompts); Gateway request log (tokens, cost, cache); Audit events -> WORM; Synthetic probes + PII canary; Mimir (metrics); Loki (logs); Tempo (traces: API -> agent -> LLM -> index); Grafana: regional health, TTFT, cost; AI quality dashboard: faithfulness, edit rate; FinOps dashboard; SLO burn-rate (< 2 min to alert); Drift: PSI, abstention, retrieval score; Officer rejection 10% -> 25% alert; Egress PII alert -> DPO + SOC; Budget 80% / 100%; Breaker open / failover event; PagerDuty on-call (per region); ServiceNow incident + AI incident report; Runbooks: failover, re-index, restore; Kill switch console (< 15 min); Quarterly failover & restore drills; Post-incident review -> MRM

## 9. Data Lineage & Privacy Governance (Data Lineage & Privacy: From Source Record to Answer, Inside One Region)

**(ungrouped)**

- 🇪🇺 EU sovereign boundary (Azure Germany West Central + North Europe DR) _(component)_
- 📄 KYC document (DE customer) _(component)_
- 💱 SWIFT MT103 _(component)_
- 📘 MiFID II policy v7 _(component)_
- 🏷️ Tagging: region=eu, jurisdiction, class (PII / NPI / PCI), roles, version _(component)_
- 🔍 PII detection: multilingual NER + regex + checksums (IBAN, Luhn, national IDs) _(component)_
- 🧽 Tokenise: 'Anna Schmidt' -> , IBAN -> _(component)_
- Token vault (EU only, CMK) _(database)_
- ✂️ Chunk + parent link (chunk_id -> doc_id@version) _(component)_
- 🔢 Embed in-region (BGE-M3) _(component)_
- Hybrid index: chunks with ACL + jurisdiction filters _(database)_
- Case store: facts with record IDs (claim ledger) _(database)_
- 🔎 Retrieval with RLS pre-filter (role, region, jurisdiction, status=current) _(component)_
- 🤖 LLM sees tokens only; answer cites chunk_id + version _(component)_
- 🖥️ In-region UI re-identifies tokens for entitled users only _(component)_
- Tenant / entitlement isolation: index filters + cache key scope + per-role views _(component)_

**Audit trail & lineage (WORM)**

- source doc id + version + hash _(database)_
- redaction spans + engine version _(database)_
- chunk ids + embedding model version _(database)_
- retrieved chunk ids + scores _(database)_
- model, prompt and agent versions _(database)_
- output + verifier results _(database)_
- human decision, diff, rationale _(database)_
- export package hash _(database)_

**Connections**

- 📄 KYC document (DE customer) -> 🏷️ Tagging: region=eu, jurisdiction, class (PII / NPI / PCI), roles, version [ingest]
- 💱 SWIFT MT103 -> 🏷️ Tagging: region=eu, jurisdiction, class (PII / NPI / PCI), roles, version [parse]
- 📘 MiFID II policy v7 -> 🏷️ Tagging: region=eu, jurisdiction, class (PII / NPI / PCI), roles, version [load]
- 🏷️ Tagging: region=eu, jurisdiction, class (PII / NPI / PCI), roles, version -> 🔍 PII detection: multilingual NER + regex + checksums (IBAN, Luhn, national IDs) [classify]
- 🔍 PII detection: multilingual NER + regex + checksums (IBAN, Luhn, national IDs) -> 🧽 Tokenise: 'Anna Schmidt' -> , IBAN -> [spans]
- 🧽 Tokenise: 'Anna Schmidt' -> , IBAN -> -> ✂️ Chunk + parent link (chunk_id -> doc_id@version) [redacted text]
- ✂️ Chunk + parent link (chunk_id -> doc_id@version) -> 🔢 Embed in-region (BGE-M3) [chunks]
- ✂️ Chunk + parent link (chunk_id -> doc_id@version) -> Hybrid index: chunks with ACL + jurisdiction filters [index]
- 🔢 Embed in-region (BGE-M3) -> Hybrid index: chunks with ACL + jurisdiction filters [vectors]
- 🧽 Tokenise: 'Anna Schmidt' -> , IBAN -> -> Case store: facts with record IDs (claim ledger) [facts]
- Hybrid index: chunks with ACL + jurisdiction filters -> 🔎 Retrieval with RLS pre-filter (role, region, jurisdiction, status=current) [query]
- 🔎 Retrieval with RLS pre-filter (role, region, jurisdiction, status=current) -> 🤖 LLM sees tokens only; answer cites chunk_id + version [top-k chunks]
- 🤖 LLM sees tokens only; answer cites chunk_id + version -> 🖥️ In-region UI re-identifies tokens for entitled users only [stream]
- 🧽 Tokenise: 'Anna Schmidt' -> , IBAN -> --> Token vault (EU only, CMK) [token map]
- Token vault (EU only, CMK) --> 🖥️ In-region UI re-identifies tokens for entitled users only [re-identify (entitled)]
- 🤖 LLM sees tokens only; answer cites chunk_id + version --> model, prompt and agent versions [log]
- 🖥️ In-region UI re-identifies tokens for entitled users only --> human decision, diff, rationale [log]

**Components with no connection:** 🇪🇺 EU sovereign boundary (Azure Germany West Central + North Europe DR); Tenant / entitlement isolation: index filters + cache key scope + per-role views; source doc id + version + hash; redaction spans + engine version; chunk ids + embedding model version; retrieved chunk ids + scores; output + verifier results; export package hash

## 10. AI Governance, Safety & HITL (AI Model Governance, Safety & Human-in-the-Loop)

**(ungrouped)**

- 📚 RAGAS faithfulness >= 0.95, Recall@8 >= 0.90 _(component)_
- 📝 SAR acceptance >= 80%, 0 unsupported-claim escapes _(component)_
- 🧨 Red team: injection, cross-region PII, write tools _(component)_
- Thresholds met? _(component)_
- 🏛️ MRM 2nd-line validation (model card, limits) _(component)_
- Signed sign-off? _(component)_
- Experimental _(database)_
- Staging _(database)_
- Candidate (shadow) _(database)_
- Production _(database)_
- Canary SLO + quality OK? _(component)_
- 📄 EU AI Act tech docs (quarterly export) _(component)_
- 🛑 Kill switch per model / prompt / agent (< 15 min) _(component)_
- 📋 Asset inventory: owner, version, risk tier _(component)_
- 🤖 Agent findings + SAR draft 'AI-generated, requires review' _(component)_
- 🕵️ Analyst confirms every disposition, edits draft _(component)_
- Approver ≠ preparer? _(component)_
- ✅ Officer approves / edits / rejects with rationale _(component)_
- Approved? _(component)_
- 📤 Export to case mgmt (officer files) _(component)_
- ↩️ Back to analyst _(component)_
- Decision log: user, time, diff, rationale (WORM) _(database)_
- 📉 Automation-bias monitor: edit rate, time-to-approve, seeded-error QA _(component)_
- Unapproved SAR export is blocked (FR-HITL-01). Sanctions true / needs-review matches always go to a human (FR-AGT-05). Officer rejection rising 10% -> 25% in a week alerts the model owner (FR-GOV-05). _(component)_

**Connections**

- 📝 SAR acceptance >= 80%, 0 unsupported-claim escapes -> Thresholds met? [results]
- Thresholds met? -> 🏛️ MRM 2nd-line validation (model card, limits) [pass]
- 🏛️ MRM 2nd-line validation (model card, limits) -> Signed sign-off? [decision]
- Signed sign-off? -> Candidate (shadow) [approve]
- Candidate (shadow) -> Canary SLO + quality OK? [promote]
- Canary SLO + quality OK? -> Production [pass]
- Thresholds met? --> 🧨 Red team: injection, cross-region PII, write tools [fail]
- Signed sign-off? --> 🏛️ MRM 2nd-line validation (model card, limits) [reject]
- Production --> 🛑 Kill switch per model / prompt / agent (< 15 min) [disable]
- 🤖 Agent findings + SAR draft 'AI-generated, requires review' -> 🕵️ Analyst confirms every disposition, edits draft [review]
- 🕵️ Analyst confirms every disposition, edits draft -> Approver ≠ preparer? [submit]
- Approver ≠ preparer? -> ✅ Officer approves / edits / rejects with rationale [yes]
- ✅ Officer approves / edits / rejects with rationale -> Approved? [decision]
- Approved? -> 📤 Export to case mgmt (officer files) [yes]
- Approved? -> ↩️ Back to analyst [no]
- ✅ Officer approves / edits / rejects with rationale -> Decision log: user, time, diff, rationale (WORM) [record]
- Approver ≠ preparer? --> 🕵️ Analyst confirms every disposition, edits draft [no: refused]
- 📤 Export to case mgmt (officer files) --> 📉 Automation-bias monitor: edit rate, time-to-approve, seeded-error QA [metrics]

**Components with no connection:** 📚 RAGAS faithfulness >= 0.95, Recall@8 >= 0.90; Experimental; Staging; 📄 EU AI Act tech docs (quarterly export); 📋 Asset inventory: owner, version, risk tier; Unapproved SAR export is blocked (FR-HITL-01). Sanctions true / needs-review matches always go to a human (FR-AGT-05). Officer rejection rising 10% -> 25% in a week alerts the model owner (FR-GOV-05).

## 11. Resilience, HA & Multi-Provider Fallback (Resilience: Region-Pinned Failover Chains (99.99% per region, RPO < 5 min, RTO < 30 min))

**(ungrouped)**

- NA (AWS us-east-1) _(component)_
- 🔀 Regional AI gateway (3 AZ, HPA) _(component)_
- ☁️ Tier 1 primary Bedrock claude-sonnet / opus (us-east-1) _(component)_
- ☁️ Tier 2 secondary Bedrock us-west-2 (same US jurisdiction) _(component)_
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) _(component)_
- ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected _(component)_
- Case store multi-AZ _(database)_
- Index 3 AZ _(database)_
- Object + WORM _(database)_
- EU (Azure Frankfurt) _(component)_
- 🔀 Regional AI gateway (3 AZ, HPA) _(component)_
- ☁️ Tier 1 primary Foundry / Azure OpenAI (EU data zone, primary) _(component)_
- ☁️ Tier 2 secondary Second EU endpoint (other provider, Q-2) _(component)_
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) _(component)_
- ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected _(component)_
- Case store multi-AZ _(database)_
- Index 3 AZ _(database)_
- Object + WORM _(database)_
- APAC (AWS Singapore) _(component)_
- 🔀 Regional AI gateway (3 AZ, HPA) _(component)_
- ☁️ Tier 1 primary Bedrock (ap-southeast-1) primary model _(component)_
- ☁️ Tier 2 secondary Bedrock ap-southeast-1 alternate model family _(component)_
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) _(component)_
- ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected _(component)_
- Case store multi-AZ _(database)_
- Index 3 AZ _(database)_
- Object + WORM _(database)_
- 🧰 Patterns: circuit breakers · exponential backoff with jitter · per-tier capacity reserved for AML (BR-07) · request hedging off for SAR · half-open probes · quarterly failover drills per region _(component)_
- Gap C1/C2: 'multi-region active-active' (NFR-04) applies to stateless PII-free functions only. APAC has no in-jurisdiction DR site until Q-3 is decided. _(component)_

**Connections**

- 🔀 Regional AI gateway (3 AZ, HPA) -> ☁️ Tier 1 primary Bedrock claude-sonnet / opus (us-east-1) [healthy]
- ☁️ Tier 1 primary Bedrock claude-sonnet / opus (us-east-1) --> ☁️ Tier 2 secondary Bedrock us-west-2 (same US jurisdiction) [breaker open (30 s 5xx, < 10 s)]
- ☁️ Tier 2 secondary Bedrock us-west-2 (same US jurisdiction) --> 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) [both down]
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) --> ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected [SLM insufficient]
- 🔀 Regional AI gateway (3 AZ, HPA) -> ☁️ Tier 1 primary Foundry / Azure OpenAI (EU data zone, primary) [healthy]
- ☁️ Tier 1 primary Foundry / Azure OpenAI (EU data zone, primary) --> ☁️ Tier 2 secondary Second EU endpoint (other provider, Q-2) [breaker open (30 s 5xx, < 10 s)]
- ☁️ Tier 2 secondary Second EU endpoint (other provider, Q-2) --> 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) [both down]
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) --> ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected [SLM insufficient]
- 🔀 Regional AI gateway (3 AZ, HPA) -> ☁️ Tier 1 primary Bedrock (ap-southeast-1) primary model [healthy]
- ☁️ Tier 1 primary Bedrock (ap-southeast-1) primary model --> ☁️ Tier 2 secondary Bedrock ap-southeast-1 alternate model family [breaker open (30 s 5xx, < 10 s)]
- ☁️ Tier 2 secondary Bedrock ap-southeast-1 alternate model family --> 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) [both down]
- 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs) --> ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected [SLM insufficient]
- NA (AWS us-east-1) --> EU (Azure Frankfurt) [❌ no PII failover across regions]
- EU (Azure Frankfurt) --> APAC (AWS Singapore) [❌ no PII failover across regions]

**Components with no connection:** Case store multi-AZ; Index 3 AZ; Object + WORM; Case store multi-AZ; Index 3 AZ; Object + WORM; Case store multi-AZ; Index 3 AZ; Object + WORM; 🧰 Patterns: circuit breakers · exponential backoff with jitter · per-tier capacity reserved for AML (BR-07) · request hedging off for SAR · half-open probes · quarterly failover drills per region; Gap C1/C2: 'multi-region active-active' (NFR-04) applies to stateless PII-free functions only. APAC has no in-jurisdiction DR site until Q-3 is decided.

**Duplicate labels:** Case store multi-AZ; Index 3 AZ; Object + WORM; ⚠️ Degraded mode: extractive RAG, SAR template merge, ranker unaffected; 🔀 Regional AI gateway (3 AZ, HPA); 🖥️ Tier 3 self-hosted SLM (vLLM, N+1 GPUs)

## 12. Multi-Agent Orchestration & Tool Execution (AML Multi-Agent Orchestration: Bounded Supervisor, Read-Only Tools, Human Hand-over)

**(ungrouped)**

- 🚨 TM alert (Event bus) _(component)_
- Case store: plan, steps, findings, citations _(database)_
- Short-term state (per case, Redis) _(database)_
- Agent trace -> Langfuse + WORM (FR-AGT-10) _(database)_
- 🔀 All LLM calls via regional AI gateway (redacted, in-region) _(component)_
- No long-term vector memory across cases: each case starts from records, so outputs are reproducible and no customer data leaks between cases. _(component)_

**🧠 Supervisor: fixed plan graph (LangGraph-class state machine)**

- 1. Create case + plan (< 1 min) _(component)_
- 2. Assemble case (no LLM) _(component)_
- 3. Sanctions screening _(component)_
- 4. Trace funds + typologies _(component)_
- 5. Draft SAR (by section) _(component)_
- 6. Verify + remove unsupported _(component)_
- 7. Hand to analyst _(component)_
- ⏱️ Budget enforcer: steps, wall-clock, tokens -> on breach / error / missing data go to step 7 (FR-AGT-11) _(component)_

**Sub-agents (LLM only for language work)**

- 🔎 Sanctions agent • engine call per party • LightGBM ranker + SHAP • LLM explains features only _(component)_
- 🕸️ Tracing agent • per-case NetworkX graph • rules: structuring, rapid movement, round-tripping, high-risk jurisdictions • LLM summarises; cites tx IDs _(component)_
- 📝 SAR agent • claim ledger (facts + IDs) • opus drafts each section • haiku / NLI verifier • entity / amount / date match • regional template (Q-1) _(component)_

**🧰 Tool registry (typed, schema-validated, logged)**

- ✅ get_customer_profile (KYC, RO) _(component)_
- ✅ get_accounts / transactions (RO) _(component)_
- ✅ get_swift_messages (RO) _(component)_
- ✅ screen_party (sanctions engine) _(component)_
- ✅ get_prior_alerts_sars (RO) _(component)_
- ✅ get_kyc_documents (RO) _(component)_
- ✅ rag_search_policy (RLS) _(component)_
- ⛔ Not registered (no such tools exist): move funds · close account · file SAR · edit customer · send external message _(component)_

**Connections**

- 1. Create case + plan (< 1 min) -> 2. Assemble case (no LLM) [next]
- 2. Assemble case (no LLM) -> 3. Sanctions screening [next]
- 3. Sanctions screening -> 4. Trace funds + typologies [next]
- 4. Trace funds + typologies -> 5. Draft SAR (by section) [next]
- 5. Draft SAR (by section) -> 6. Verify + remove unsupported [next]
- 6. Verify + remove unsupported -> 7. Hand to analyst [next]
- 🚨 TM alert (Event bus) -> 1. Create case + plan (< 1 min) [alert]
- 3. Sanctions screening --> 🔎 Sanctions agent • engine call per party • LightGBM ranker + SHAP • LLM explains features only [invoke]
- 4. Trace funds + typologies --> 🕸️ Tracing agent • per-case NetworkX graph • rules: structuring, rapid movement, round-tripping, high-risk jurisdictions • LLM summarises; cites tx IDs [invoke]
- 5. Draft SAR (by section) --> 📝 SAR agent • claim ledger (facts + IDs) • opus drafts each section • haiku / NLI verifier • entity / amount / date match • regional template (Q-1) [invoke]
-  ->  [tool calls (read-only creds)]
-  --> Case store: plan, steps, findings, citations [persist]
-  -> 🔀 All LLM calls via regional AI gateway (redacted, in-region) [LLM calls]
- 7. Hand to analyst --> Case store: plan, steps, findings, citations [hand-over package]
- 🔎 Sanctions agent • engine call per party • LightGBM ranker + SHAP • LLM explains features only -> ✅ screen_party (sanctions engine) [screen_party]
- 🕸️ Tracing agent • per-case NetworkX graph • rules: structuring, rapid movement, round-tripping, high-risk jurisdictions • LLM summarises; cites tx IDs -> ✅ get_accounts / transactions (RO) [read tx]
- 📝 SAR agent • claim ledger (facts + IDs) • opus drafts each section • haiku / NLI verifier • entity / amount / date match • regional template (Q-1) -> ✅ get_prior_alerts_sars (RO) [prior SARs]
- 2. Assemble case (no LLM) --> ✅ get_customer_profile (KYC, RO) [assemble (RO)]
- ⏱️ Budget enforcer: steps, wall-clock, tokens -> on breach / error / missing data go to step 7 (FR-AGT-11) --> 7. Hand to analyst [on breach]
-  --> Short-term state (per case, Redis) [state]
-  --> Agent trace -> Langfuse + WORM (FR-AGT-10) [trace]

**Components with no connection:** ✅ get_swift_messages (RO); ✅ get_kyc_documents (RO); ✅ rag_search_policy (RLS); ⛔ Not registered (no such tools exist): move funds · close account · file SAR · edit customer · send external message; No long-term vector memory across cases: each case starts from records, so outputs are reproducible and no customer data leaks between cases.

## 13. FinOps & Semantic Cache Cost Optimisation (FinOps: Cache -> Cascade -> Budget Guard (cap US$120,000 / month, cost per request -40%))

**(ungrouped)**

- 📨 Request (use case, role, region) _(component)_
- Semantic cache hit? (scope match) _(component)_
- 🗃️ Serve cached verified answer ≈ $0, target > 35% of RAG _(component)_
- AML case output? _(component)_
- Cascade router: quality tier? _(component)_
- 🖥️ SLM tier (self-hosted) classification, routing, simple RAG $ fixed GPU _(component)_
- ☁️ claude-sonnet-5-5 standard RAG + agent steps $2 / $10 per MTok _(component)_
- ☁️ claude-opus-5-5 SAR drafting, complex reasoning $4 / $20 per MTok _(component)_
- ☁️ claude-haiku-5-5 / NLI verifier + guardrails _(component)_
- Budget used? _(component)_
- ⚠️ >= 80%: alert CTO + FinOps _(component)_
- ⛔ >= 100%: throttle non-critical; AML always proceeds (BR-07) _(component)_
- ✅ < 80%: serve _(component)_
- Conflict C3: AI inference fits the cap; total platform run cost does not. G-4 / NFR-10 must define the cap's scope. _(component)_

**Monthly cost view (financial model, 36-month averages)**

- LLM inference: AML agents _(component)_
- $6,664 _(component)_
- LLM inference: RAG assistant _(component)_
- $25,917 _(component)_
- GPU (SLM, embeddings, reranker) _(component)_
- $16,749 _(component)_
- OCR + embeddings _(component)_
- $2,017 _(component)_
- AI inference subtotal (vs $120k cap) _(component)_
- $51,347 _(component)_
- App compute + obs + tooling + storage _(component)_
- $126,842 _(component)_
- Platform run cost excl. people _(component)_
- $178,189 _(component)_

**Cost levers**

- 🗃️ Entitlement-scoped semantic cache (> 35% hit) _(component)_
- 🔀 Cascade: SLM first, Opus only for SAR / complex _(component)_
- ♻️ Provider prompt caching on long system prompts _(component)_
- ✂️ Context token caps (top 8 chunks after rerank) _(component)_
- ⏱️ Agent step / time budgets (50 steps, 10 min) _(component)_
- 🌙 GPU scale-down outside regional business hours _(component)_
- 📏 Per-app / per-user quotas, cost per request dashboards _(component)_

**Connections**

- 📨 Request (use case, role, region) -> Semantic cache hit? (scope match) [lookup]
- Semantic cache hit? (scope match) -> 🗃️ Serve cached verified answer ≈ $0, target > 35% of RAG [hit]
- Semantic cache hit? (scope match) -> AML case output? [miss]
- AML case output? -> Cascade router: quality tier? [no / yes: skip cache]
- Cascade router: quality tier? -> 🖥️ SLM tier (self-hosted) classification, routing, simple RAG $ fixed GPU [simple]
- Cascade router: quality tier? -> ☁️ claude-sonnet-5-5 standard RAG + agent steps $2 / $10 per MTok [standard]
- Cascade router: quality tier? -> ☁️ claude-opus-5-5 SAR drafting, complex reasoning $4 / $20 per MTok [complex / SAR]
- ☁️ claude-sonnet-5-5 standard RAG + agent steps $2 / $10 per MTok -> Budget used? [spend]
- Budget used? -> ⚠️ >= 80%: alert CTO + FinOps [>= 80%]
- Budget used? -> ⛔ >= 100%: throttle non-critical; AML always proceeds (BR-07) [>= 100%]
- Budget used? -> ✅ < 80%: serve [< 80%]
- ☁️ claude-opus-5-5 SAR drafting, complex reasoning $4 / $20 per MTok --> ☁️ claude-haiku-5-5 / NLI verifier + guardrails [verify]

**Components with no connection:** LLM inference: AML agents; $6,664; LLM inference: RAG assistant; $25,917; GPU (SLM, embeddings, reranker); $16,749; OCR + embeddings; $2,017; AI inference subtotal (vs $120k cap); $51,347; App compute + obs + tooling + storage; $126,842; Platform run cost excl. people; $178,189; 🗃️ Entitlement-scoped semantic cache (> 35% hit); 🔀 Cascade: SLM first, Opus only for SAR / complex; ♻️ Provider prompt caching on long system prompts; ✂️ Context token caps (top 8 chunks after rerank); ⏱️ Agent step / time budgets (50 steps, 10 min); 🌙 GPU scale-down outside regional business hours; 📏 Per-app / per-user quotas, cost per request dashboards; Conflict C3: AI inference fits the cap; total platform run cost does not. G-4 / NFR-10 must define the cap's scope.
