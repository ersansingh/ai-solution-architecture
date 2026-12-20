# Draw.io inventory: `architecture.drawio`

Pages: 12

| Page | Components | Edges | Icons | Issues |
|---|---:|---:|---:|---|
| 1. Logical Architecture | 49 | 15 | 0 | 0 |
| 2. Infrastructure (Azure Overview) | 35 | 6 | 0 | 0 |
| 3. Infrastructure (Region Detail) | 36 | 8 | 0 | 0 |
| 4. Data Architecture | 31 | 5 | 0 | 0 |
| 5. MLOps CI/CD Pipeline | 35 | 6 | 0 | 0 |
| 6. Model Serving | 20 | 8 | 0 | 0 |
| 7. Security & Governance | 28 | 6 | 0 | 0 |
| 8. Monitoring & Operations | 24 | 4 | 0 | 0 |
| 9. Data Governance & Privacy | 20 | 10 | 0 | 0 |
| 10. Model Governance & HITL | 21 | 6 | 0 | 0 |
| 11. Resilience & Fallback | 25 | 6 | 0 | 0 |
| 12. FinOps & Cost Optimization | 23 | 4 | 0 | 0 |

## 1. Logical Architecture (Churn Prediction Platform: Logical Architecture)

**(ungrouped)**

- Customer Success Rep _(component)_
- Marketing Manager _(component)_
- Data Scientist / MLOps _(component)_
- Executive Sponsor _(component)_

**USER & CHANNEL LAYER**

- CRM Sidebar (score + top-5 drivers) _(component)_
- Marketing Platform (daily risk list) _(component)_
- Explainability Dashboard _(component)_
- Executive KPI Dashboard _(component)_
- Model Monitoring Dashboard _(component)_
- Mobile App (offer eligibility) _(component)_

**APPLICATION & API LAYER**

- Front Door + WAF (TLS 1.2+) _(component)_
- API Management (OAuth2, rate limit) _(component)_
- AKS Ingress (mTLS) _(component)_
- Scoring API (KServe transformer) _(component)_
- Campaign List Publisher _(component)_
- Threshold Config (risk bands) _(component)_

**AI / ML LAYER**

- Feature Retrieval (Feast SDK) _(component)_
- LightGBM Predictor (champion) _(component)_
- Probability Calibrator _(component)_
- SHAP Explainer (TreeSHAP) _(component)_
- Driver Translator (business language) _(component)_
- Batch Scoring Job (Spark, 18M / <4h) _(component)_
- Training Pipeline (Azure ML, weekly) _(component)_

**DATA LAYER**

- Event Hubs (usage, digital) _(component)_
- ADLS Bronze (raw) _(database)_
- ADLS Silver (clean) _(database)_
- ADLS Gold (features) _(database)_
- Feast Offline Store _(database)_
- Feast Online Redis _(database)_
- Score Store (Cosmos DB) _(database)_
- MLflow Registry + Artifacts _(database)_

**SOURCE SYSTEMS**

- CRM _(component)_
- Billing _(component)_
- Usage Analytics _(component)_
- Support Platform _(component)_
- Digital Channels _(component)_
- Marketing Platform _(component)_

**SECURITY & GOVERNANCE LAYER**

- Microsoft Entra ID (SSO, RBAC) _(component)_
- Key Vault (CMK, secrets) _(component)_
- Field Masking (sensitive attrs) _(component)_
- Private Link (no public data plane) _(component)_
- Purview (lineage, catalog) _(component)_
- Audit Log (1 year) _(component)_

**OPERATIONS & OBSERVABILITY LAYER**

- Azure Monitor _(component)_
- Prometheus _(component)_
- Grafana _(component)_
- Evidently AI (PSI/KS drift) _(component)_
- Log Analytics _(component)_
- Alerting (5 min SLA) _(component)_

**Connections**

- Usage Analytics -> Event Hubs (usage, digital) [Usage + digital events]
- Event Hubs (usage, digital) -> ADLS Bronze (raw) [Capture]
- ADLS Bronze (raw) -> ADLS Silver (clean) [Clean + dedupe]
- ADLS Silver (clean) -> ADLS Gold (features) [Feature build]
- ADLS Gold (features) -> Feast Offline Store [Materialize]
- Feast Offline Store -> Feast Online Redis [Daily refresh]
- CRM Sidebar (score + top-5 drivers) -> Front Door + WAF (TLS 1.2+) [HTTPS]
- Front Door + WAF (TLS 1.2+) -> API Management (OAuth2, rate limit) [WAF-filtered]
- Scoring API (KServe transformer) -> Feature Retrieval (Feast SDK) [Get features]
- Feature Retrieval (Feast SDK) -> Feast Online Redis [Online lookup]
- Training Pipeline (Azure ML, weekly) -> MLflow Registry + Artifacts [Register model]
- Batch Scoring Job (Spark, 18M / <4h) -> Score Store (Cosmos DB) [Write scores + drivers]
- Campaign List Publisher -> Marketing Platform (daily risk list) [Daily ranked list]
- Evidently AI (PSI/KS drift) --> Alerting (5 min SLA) [Drift alert]
- Microsoft Entra ID (SSO, RBAC) --> API Management (OAuth2, rate limit) [Token validation]

**Components with no connection:** Customer Success Rep; Marketing Manager; Data Scientist / MLOps; Executive Sponsor; Explainability Dashboard; Executive KPI Dashboard; Model Monitoring Dashboard; Mobile App (offer eligibility); AKS Ingress (mTLS); Threshold Config (risk bands); LightGBM Predictor (champion); Probability Calibrator; SHAP Explainer (TreeSHAP); Driver Translator (business language); CRM; Billing; Support Platform; Digital Channels; Marketing Platform; Key Vault (CMK, secrets); Field Masking (sensitive attrs); Private Link (no public data plane); Purview (lineage, catalog); Audit Log (1 year); Azure Monitor; Prometheus; Grafana; Log Analytics

## 2. Infrastructure (Azure Overview) (Infrastructure Architecture: Azure Primary + DR Regions)

**(ungrouped)**

- Terraform IaC | GitHub Actions | Azure Policy & Defender for Cloud | Cost Management _(component)_

**CORPORATE DATA CENTRE**

- CRM Platform _(component)_
- Billing System _(component)_
- Support Platform _(component)_
- Marketing Platform _(component)_
- ExpressRoute Edge Router _(component)_
- Corporate DNS _(component)_

**GLOBAL EDGE**

- Azure Front Door + WAF _(component)_ `azure2:networking/Front_Doors`
- DDoS Protection _(component)_ `azure2:networking/DDoS_Protection_Plans`
- Azure DNS (Traffic failover) _(component)_ `azure2:networking/DNS_Zones`
- Entra ID _(component)_ `azure2:identity/Azure_Active_Directory`
- Azure Policy _(component)_ `azure2:management_governance/Policy`
- Cost Mgmt + Budgets _(component)_ `azure2:management_governance/Monitor`

**PRIMARY: CENTRAL INDIA (ACTIVE)**

- App Gateway WAF v2 _(component)_ `azure2:networking/Application_Gateways`
- AKS Cluster (KServe, Feast) _(component)_ `azure2:containers/Kubernetes_Services`
- Event Hubs _(component)_ `azure2:analytics/Event_Hubs`
- Databricks (Spark ETL) _(component)_ `azure2:analytics/Azure_Databricks`
- Azure ML (training) _(component)_ `azure2:ai_machine_learning/Machine_Learning`
- ADLS Gen2 (lake) _(component)_ `azure2:storage/Storage_Accounts`
- Redis (online features) _(component)_ `azure2:databases/Cache_Redis`
- Cosmos DB (scores) _(component)_ `azure2:databases/Azure_Cosmos_DB`
- Key Vault _(component)_ `azure2:security/Key_Vaults`
- Container Registry _(component)_ `azure2:containers/Container_Registries`
- Azure Monitor _(component)_ `azure2:management_governance/Monitor`
- Log Analytics _(component)_ `azure2:analytics/Log_Analytics_Workspaces`
- Private Link _(component)_ `azure2:networking/Private_Link`
- Azure Firewall _(component)_ `azure2:networking/Firewalls`
- VNet 10.20.0.0/16 _(component)_ `azure2:networking/Virtual_Networks`
- Synapse (KPI marts) _(component)_ `azure2:analytics/Synapse_Analytics`

**DR: SOUTH INDIA (WARM STANDBY)**

- AKS Standby (scaled down) _(component)_ `azure2:containers/Kubernetes_Services`
- ADLS Gen2 (GRS replica) _(component)_ `azure2:storage/Storage_Accounts`
- Cosmos DB (multi-region) _(component)_ `azure2:databases/Azure_Cosmos_DB`
- ACR Geo-replica _(component)_ `azure2:containers/Container_Registries`
- Key Vault (paired) _(component)_ `azure2:security/Key_Vaults`
- Redis (rebuild on failover) _(component)_ `azure2:databases/Cache_Redis`

**Connections**

- ExpressRoute Edge Router -> VNet 10.20.0.0/16 [ExpressRoute (private)]
- Azure Front Door + WAF -> App Gateway WAF v2 [HTTPS (primary)]
- Azure Front Door + WAF --> AKS Standby (scaled down) [Failover origin]
- ADLS Gen2 (lake) --> ADLS Gen2 (GRS replica) [Geo-replication (RPO < 15 min)]
- Cosmos DB (scores) --> Cosmos DB (multi-region) [Multi-region writes]
- Container Registry --> ACR Geo-replica [Image replication]

**Components with no connection:** Terraform IaC | GitHub Actions | Azure Policy & Defender for Cloud | Cost Management; CRM Platform; Billing System; Support Platform; Marketing Platform; Corporate DNS; DDoS Protection; Azure DNS (Traffic failover); Entra ID; Azure Policy; Cost Mgmt + Budgets; AKS Cluster (KServe, Feast); Event Hubs; Databricks (Spark ETL); Azure ML (training); Redis (online features); Key Vault; Azure Monitor; Log Analytics; Private Link; Azure Firewall; Synapse (KPI marts); Key Vault (paired); Redis (rebuild on failover)

## 3. Infrastructure (Region Detail) (Infrastructure Detail: Central India VNet, Zones and Subnet Tiers)

**(ungrouped)**

- Internet / Users _(component)_
- On-Premises CRM / Billing _(component)_

**Public subnet 10.20.0.0/24**

- App Gateway WAF v2 _(component)_ `azure2:networking/Application_Gateways`
- NAT Gateway _(component)_ `azure2:networking/NAT`
- Bastion _(component)_ `azure2:networking/Virtual_Networks`

**Private app subnet 10.20.8.0/22**

- AKS pool: scoring API (on-demand) _(component)_ `azure2:containers/Kubernetes_Services`
- AKS pool: batch (spot) _(component)_ `azure2:compute/VM_Scale_Sets`
- KServe pods (HPA/KEDA) _(component)_ `azure2:containers/Kubernetes_Services`
- Feast server + MLflow _(component)_ `azure2:containers/Kubernetes_Services`

**Data subnet 10.20.20.0/24 (private endpoints)**

- PE: ADLS Gen2 _(component)_ `azure2:storage/Storage_Accounts`
- PE: Redis _(component)_ `azure2:databases/Cache_Redis`
- PE: Cosmos DB _(component)_ `azure2:databases/Azure_Cosmos_DB`
- PE: Key Vault _(component)_ `azure2:security/Key_Vaults`
- PE: Metadata DB _(component)_ `azure2:databases/SQL_Database`
- PE: ACR _(component)_ `azure2:containers/Container_Registries`

**Public subnet 10.20.1.0/24**

- App Gateway WAF v2 _(component)_ `azure2:networking/Application_Gateways`
- NAT Gateway _(component)_ `azure2:networking/NAT`
- Bastion _(component)_ `azure2:networking/Virtual_Networks`

**Private app subnet 10.20.12.0/22**

- AKS pool: scoring API (on-demand) _(component)_ `azure2:containers/Kubernetes_Services`
- AKS pool: batch (spot) _(component)_ `azure2:compute/VM_Scale_Sets`
- KServe pods (HPA/KEDA) _(component)_ `azure2:containers/Kubernetes_Services`
- Feast server + MLflow _(component)_ `azure2:containers/Kubernetes_Services`

**Data subnet 10.20.21.0/24 (private endpoints)**

- PE: ADLS Gen2 _(component)_ `azure2:storage/Storage_Accounts`
- PE: Redis _(component)_ `azure2:databases/Cache_Redis`
- PE: Cosmos DB _(component)_ `azure2:databases/Azure_Cosmos_DB`
- PE: Key Vault _(component)_ `azure2:security/Key_Vaults`
- PE: Metadata DB _(component)_ `azure2:databases/SQL_Database`
- PE: ACR _(component)_ `azure2:containers/Container_Registries`

**Shared network services (hub)**

- ExpressRoute Gateway _(component)_ `azure2:networking/Virtual_Network_Gateways`
- Azure Firewall _(component)_ `azure2:networking/Firewalls`
- Route Tables (UDR) _(component)_ `azure2:networking/Route_Tables`
- NSGs per subnet _(component)_ `azure2:networking/Network_Security_Groups`
- Private DNS Zones _(component)_ `azure2:networking/DNS_Zones`
- DDoS Protection _(component)_ `azure2:networking/DDoS_Protection_Plans`
- Internal LB _(component)_ `azure2:networking/Load_Balancers`
- Log Analytics _(component)_ `azure2:analytics/Log_Analytics_Workspaces`

**Connections**

- Internet / Users -> App Gateway WAF v2 [HTTPS 443]
- Internet / Users -> App Gateway WAF v2 [HTTPS 443]
- On-Premises CRM / Billing -> ExpressRoute Gateway [ExpressRoute]
- App Gateway WAF v2 -> AKS pool: scoring API (on-demand) [Route to pods]
- App Gateway WAF v2 -> AKS pool: scoring API (on-demand) [Route to pods]
- KServe pods (HPA/KEDA) -> PE: Redis [Online features]
- KServe pods (HPA/KEDA) -> PE: Cosmos DB [Score reads/writes]
- PE: ADLS Gen2 --> PE: ADLS Gen2 [ZRS replication]

**Components with no connection:** NAT Gateway; Bastion; AKS pool: batch (spot); Feast server + MLflow; PE: Cosmos DB; PE: Key Vault; PE: Metadata DB; PE: ACR; NAT Gateway; Bastion; AKS pool: batch (spot); Feast server + MLflow; PE: Redis; PE: Key Vault; PE: Metadata DB; PE: ACR; Azure Firewall; Route Tables (UDR); NSGs per subnet; Private DNS Zones; DDoS Protection; Internal LB; Log Analytics

**Duplicate labels:** AKS pool: batch (spot); AKS pool: scoring API (on-demand); App Gateway WAF v2; Bastion; Feast server + MLflow; KServe pods (HPA/KEDA); NAT Gateway; PE: ACR; PE: ADLS Gen2; PE: Cosmos DB; PE: Key Vault; PE: Metadata DB; PE: Redis

## 4. Data Architecture (Data Architecture: Sources to Features to Scores)

**SOURCES**

- CRM _(component)_
- Billing _(component)_
- Usage Analytics _(component)_
- Support / Calls _(component)_
- App & Web Events _(component)_
- Marketing Responses _(component)_

**INGESTION**

- Event Hubs (streams) _(component)_ `azure2:analytics/Event_Hubs`
- Data Factory (daily batch) _(component)_ `azure2:compute/Function_Apps`
- CDC + file drop (billing, CRM) _(component)_
- Schema registry + data contracts _(component)_

**DATA LAKE (ADLS Gen2)**

- Bronze raw, immutable _(database)_
- Silver dedupe, standardize _(database)_
- Gold features + labels _(database)_
- Data quality (expectations) _(component)_

**PROCESSING**

- Databricks Spark ETL _(component)_ `azure2:analytics/Azure_Databricks`
- Dedupe + address standardization _(component)_
- Label builder (BR-01: 90-day rule) _(component)_
- Feature pipelines (point-in-time) _(component)_
- Outlier cap + missing value rules _(component)_

**FEATURE & SCORE SERVING**

- Feast Offline Store _(database)_
- Feast Online Store (Redis) _(database)_
- Score Store (Cosmos DB) _(database)_
- KPI Marts (Synapse) _(database)_

**CONSUMPTION**

- CRM sidebar _(component)_
- Marketing list _(component)_
- KPI dashboards _(component)_
- Training datasets _(component)_
- Drift monitoring _(component)_

**(ungrouped)**

- GOVERNANCE: Purview catalog + lineage | field masking | RBAC | retention (billing 5y, support 3y, digital 2y) | GDPR deletion workflow _(component)_
- MONITORING: feed freshness (alert > 4h) | schema drift | null-rate and distribution checks | pipeline SLAs | cost per TB _(component)_
- ANTI-LEAKAGE: every feature is computed only from data available before the prediction date; Feast point-in-time joins enforce it _(component)_

**Connections**

-  ->  [Stream + batch]
-  ->  [Land raw]
-  ->  [Spark read]
-  ->  [Write features + labels]
-  ->  [Serve]

**Components with no connection:** CRM; Billing; Usage Analytics; Support / Calls; App & Web Events; Marketing Responses; Event Hubs (streams); Data Factory (daily batch); CDC + file drop (billing, CRM); Schema registry + data contracts; Bronze raw, immutable; Silver dedupe, standardize; Gold features + labels; Data quality (expectations); Databricks Spark ETL; Dedupe + address standardization; Label builder (BR-01: 90-day rule); Feature pipelines (point-in-time); Outlier cap + missing value rules; Feast Offline Store; Feast Online Store (Redis); Score Store (Cosmos DB); KPI Marts (Synapse); CRM sidebar; Marketing list; KPI dashboards; Training datasets; Drift monitoring; GOVERNANCE: Purview catalog + lineage | field masking | RBAC | retention (billing 5y, support 3y, digital 2y) | GDPR deletion workflow; MONITORING: feed freshness (alert > 4h) | schema drift | null-rate and distribution checks | pipeline SLAs | cost per TB; ANTI-LEAKAGE: every feature is computed only from data available before the prediction date; Feast point-in-time joins enforce it

## 5. MLOps CI/CD Pipeline (MLOps CI/CD Pipeline: Weekly Retraining with Promotion Gates)

**1. SOURCE**

- GitHub repo (trunk-based) _(component)_
- PR review + branch policy _(component)_
- pre-commit (ruff) _(component)_
- Config + thresholds (versioned) _(component)_

**2. CI BUILD**

- Lint + type check _(component)_
- pytest unit tests _(component)_
- Leakage tests (point-in-time) _(component)_
- Docker build _(component)_
- Trivy image scan _(component)_

**3. TRAINING**

- Azure ML pipeline (weekly + drift) _(component)_
- PIT dataset (Feast) _(component)_
- Optuna tuning _(component)_
- Temporal CV + calibration _(component)_
- MLflow tracking _(component)_

**4. REGISTRY & GATES**

- MLflow Registry _(database)_
- Metric gate _(decision)_
- SHAP explainer present? _(component)_
- Model card + fairness audit _(component)_
- Data science approval _(component)_

**5. DEPLOY (GitOps)**

- ArgoCD sync _(component)_
- Shadow mode _(component)_
- Canary 10% _(component)_
- KServe rollout _(component)_
- Rollback < 15 min _(component)_

**6. MONITOR**

- Evidently (PSI/KS) _(component)_
- Monthly precision/ recall vs outcomes _(component)_
- Prometheus latency, errors _(component)_
- Retrain trigger _(component)_
- Alerts < 5 min _(component)_

**DATA PIPELINE (feeds training)**

- Event Hubs _(component)_ `azure2:analytics/Event_Hubs`
- ADLS Bronze/Silver/Gold _(component)_ `azure2:storage/Storage_Accounts`
- Spark ETL _(component)_ `azure2:analytics/Azure_Databricks`
- Feast materialize _(database)_
- Great Expectations _(component)_
- Training dataset version (DVC tag) _(database)_

**Connections**

-  ->  [Push / PR]
-  ->  [Trigger]
-  ->  [Register]
-  ->  [Promote]
-  ->  [Telemetry]
-  -->  [Drift / degradation >= 3% -> retrain]

**Components with no connection:** GitHub repo (trunk-based); PR review + branch policy; pre-commit (ruff); Config + thresholds (versioned); Lint + type check; pytest unit tests; Leakage tests (point-in-time); Docker build; Trivy image scan; Azure ML pipeline (weekly + drift); PIT dataset (Feast); Optuna tuning; Temporal CV + calibration; MLflow tracking; MLflow Registry; Metric gate; SHAP explainer present?; Model card + fairness audit; Data science approval; ArgoCD sync; Shadow mode; Canary 10%; KServe rollout; Rollback < 15 min; Evidently (PSI/KS); Monthly precision/ recall vs outcomes; Prometheus latency, errors; Retrain trigger; Alerts < 5 min; Event Hubs; ADLS Bronze/Silver/Gold; Spark ETL; Feast materialize; Great Expectations; Training dataset version (DVC tag)

## 6. Model Serving (Model Serving: Real-Time Scoring Path (p95 < 500 ms, 5,000 req/s))

**(ungrouped)**

- CRM Client _(component)_
- API Management OAuth2, rate limit _(component)_ `azure2:integration/API_Management_Services`
- AKS Ingress + LB mTLS _(component)_ `azure2:networking/Load_Balancers`
- Stale-score fallback latest batch score + "stale" flag _(component)_
- CPU node pool (no GPU needed) _(component)_
- SLO: p95 < 500 ms | 99.95% monthly | error budget 21.6 min/month | scoring response includes model version + timestamp _(component)_

**KServe InferenceService**

- Transformer fetch features, validate, 404 on unknown ID _(component)_
- Predictor LightGBM + calibrator (ONNX) _(component)_
- Explainer TreeSHAP top-5, business-language drivers _(component)_
- Shadow / canary router traffic split _(component)_
- Autoscaler HPA + KEDA, min 3 replicas _(component)_
- Circuit breaker + timeouts (300 ms budget) _(component)_

**STATE & FEATURES**

- Feast Online (Redis) _(database)_
- MLflow Registry (model URI) _(database)_
- Score Store (latest batch score) _(database)_

**SECURITY**

- Key Vault _(component)_ `azure2:security/Key_Vaults`
- Entra ID (managed identity) _(component)_ `azure2:identity/Azure_Active_Directory`

**OBSERVABILITY**

- Prometheus latency, errors, QPS _(component)_
- Request + audit log (1 year) _(component)_ `azure2:analytics/Log_Analytics_Workspaces`
- OpenTelemetry traces _(component)_

**Connections**

- CRM Client -> API Management OAuth2, rate limit [REST/gRPC]
- API Management OAuth2, rate limit -> AKS Ingress + LB mTLS [Auth & rate limit]
- AKS Ingress + LB mTLS ->  [Route]
- Transformer fetch features, validate, 404 on unknown ID -> Feast Online (Redis) [Features]
- Predictor LightGBM + calibrator (ONNX) -> MLflow Registry (model URI) [Load model]
- Circuit breaker + timeouts (300 ms budget) --> Score Store (latest batch score) [On failure: last score]
-  ->  [Metrics + logs]
- Score Store (latest batch score) --> Stale-score fallback latest batch score + "stale" flag [Stale flag]

**Components with no connection:** Explainer TreeSHAP top-5, business-language drivers; Shadow / canary router traffic split; Autoscaler HPA + KEDA, min 3 replicas; Key Vault; Entra ID (managed identity); Prometheus latency, errors, QPS; Request + audit log (1 year); OpenTelemetry traces; CPU node pool (no GPU needed); SLO: p95 < 500 ms | 99.95% monthly | error budget 21.6 min/month | scoring response includes model version + timestamp

## 7. Security & Governance (Security & Governance Architecture)

**IDENTITY & ACCESS**

- Entra ID SSO + MFA _(component)_ `azure2:identity/Azure_Active_Directory`
- RBAC roles (Customer Success, Marketing, DS) _(component)_
- Managed identities (no secrets) _(component)_
- Privileged Identity Mgmt (JIT) _(component)_
- Conditional Access _(component)_
- Workload identity (AKS) _(component)_

**POLICY & COMPLIANCE**

- Azure Policy (guardrails) _(component)_
- GDPR workflow (30-day deletion) _(component)_
- Sensitive-field masking _(component)_
- Retention rules _(component)_
- DPO approval (transcripts, Q-5) _(component)_
- ISO 27001 / SOC 2 controls _(component)_

**MONITORING & AUDIT**

- Audit logs (1 year) _(database)_
- Sentinel SIEM _(component)_ `azure2:security/Azure_Sentinel`
- Per-score audit (drivers stored) _(database)_
- Data-access logging _(component)_

**THREAT PROTECTION**

- Front Door WAF (OWASP) _(component)_ `azure2:networking/Front_Doors`
- DDoS Protection _(component)_ `azure2:networking/DDoS_Protection_Plans`
- Azure Firewall _(component)_ `azure2:networking/Firewalls`
- Defender for Cloud + Containers _(component)_
- Image + dependency scanning _(component)_
- Annual pen test _(component)_

**(ungrouped)**

- External attacker _(component)_
- Insider / privileged user _(component)_

**DATA PROTECTION & GOVERNANCE DASHBOARD**

- Key Vault CMK + rotation _(component)_ `azure2:security/Key_Vaults`
- TLS 1.2+ / mTLS _(component)_
- AES-256 at rest _(component)_
- Private Link only _(component)_ `azure2:networking/Private_Link`

**Connections**

-  -->  [enforces]
-  -->  [feeds]
- External attacker -> Front Door WAF (OWASP) [blocked at edge]
- Insider / privileged user -> Privileged Identity Mgmt (JIT) [JIT elevation, audited]
- RBAC roles (Customer Success, Marketing, DS) --> Data-access logging [every request logged]
- Sentinel SIEM --> Defender for Cloud + Containers [triggers alerts]

**Components with no connection:** Entra ID SSO + MFA; Managed identities (no secrets); Conditional Access; Workload identity (AKS); Azure Policy (guardrails); GDPR workflow (30-day deletion); Sensitive-field masking; Retention rules; DPO approval (transcripts, Q-5); ISO 27001 / SOC 2 controls; Audit logs (1 year); Per-score audit (drivers stored); DDoS Protection; Azure Firewall; Image + dependency scanning; Annual pen test; Key Vault CMK + rotation; TLS 1.2+ / mTLS; AES-256 at rest; Private Link only

## 8. Monitoring & Operations (Monitoring & Operations: Collection, Visualization, Alerting, Operations)

**COLLECTION**

- OpenTelemetry collector _(component)_
- Prometheus scrape _(component)_
- Container logs (Log Analytics) _(component)_ `azure2:analytics/Log_Analytics_Workspaces`
- Evidently drift jobs (daily) _(component)_
- Outcome capture (actual churn) _(component)_
- Cost export (Cost Mgmt) _(component)_

**VISUALIZATION**

- Grafana platform SLOs _(component)_
- Model quality dashboard _(component)_
- Drift dashboard (PSI/KS) _(component)_
- Executive KPI (churn, conversion) _(component)_
- Explainability by segment _(component)_
- FinOps dashboard _(component)_

**ALERTING**

- p95 > 500 ms _(component)_
- Error rate > 1% _(component)_
- PSI > 0.2 _(component)_
- Recall drop >= 3% _(component)_
- Feed late > 4 h _(component)_
- Batch > 4 h _(component)_

**OPERATIONS**

- On-call paging _(component)_
- Runbooks (rollback < 15 min) _(component)_
- Retrain pipeline trigger _(component)_
- Incident review _(component)_
- Capacity review (monthly) _(component)_
- Weekly model quality report _(component)_

**Connections**

-  ->  [metrics + logs]
-  ->  [thresholds]
-  ->  [incidents]
- Retrain pipeline trigger --> Outcome capture (actual churn) [new labels, new model]

**Components with no connection:** OpenTelemetry collector; Prometheus scrape; Container logs (Log Analytics); Evidently drift jobs (daily); Cost export (Cost Mgmt); Grafana platform SLOs; Model quality dashboard; Drift dashboard (PSI/KS); Executive KPI (churn, conversion); Explainability by segment; FinOps dashboard; p95 > 500 ms; Error rate > 1%; PSI > 0.2; Recall drop >= 3%; Feed late > 4 h; Batch > 4 h; On-call paging; Runbooks (rollback < 15 min); Incident review; Capacity review (monthly); Weekly model quality report

## 9. Data Governance & Privacy (Data Lineage & Privacy Governance)

**(ungrouped)**

- Raw source data CRM, billing, usage, support _(database)_
- Sensitive-field detection (Purview classification) _(component)_
- Masking / pseudonymization (customer ID tokenised) _(component)_
- Quality + dedupe (master customer record) _(component)_
- Point-in-time features (Feast) _(component)_
- Model + SHAP (versioned) _(component)_
- Score + drivers (Cosmos DB) _(database)_
- Action: CRM / campaign (outcome logged back) _(component)_
- Erasure: a verified GDPR request removes customer rows from lake, feature stores, score store and training snapshots; models are retrained on the next cycle _(component)_

**PRIVACY CONTROLS**

- Field masking by role (default masked) _(component)_
- RBAC + conditional access _(component)_
- Retention schedule (5y / 3y / 2y) _(component)_
- GDPR erasure (30 days) _(component)_
- Consent + purpose checks _(component)_
- DPO review of new features _(component)_

**AUDIT TRAIL**

- Access log (who, what, when) _(database)_
- Score + explanation per request _(database)_
- Model version + data version _(database)_
- Lineage graph (Purview) _(database)_
- Deletion receipts _(database)_

**Connections**

- Raw source data CRM, billing, usage, support -> Sensitive-field detection (Purview classification) [scan]
- Sensitive-field detection (Purview classification) -> Masking / pseudonymization (customer ID tokenised) [tag + mask]
- Masking / pseudonymization (customer ID tokenised) -> Quality + dedupe (master customer record) [clean]
- Quality + dedupe (master customer record) -> Point-in-time features (Feast) [compute]
- Point-in-time features (Feast) -> Model + SHAP (versioned) [train/score]
- Model + SHAP (versioned) -> Score + drivers (Cosmos DB) [persist]
- Score + drivers (Cosmos DB) -> Action: CRM / campaign (outcome logged back) [serve]
- Score + drivers (Cosmos DB) --> Score + explanation per request [store explanation]
- Raw source data CRM, billing, usage, support --> Lineage graph (Purview) [lineage]
- Masking / pseudonymization (customer ID tokenised) --> Field masking by role (default masked) [policy]

**Components with no connection:** RBAC + conditional access; Retention schedule (5y / 3y / 2y); GDPR erasure (30 days); Consent + purpose checks; DPO review of new features; Access log (who, what, when); Model version + data version; Deletion receipts; Erasure: a verified GDPR request removes customer rows from lake, feature stores, score store and training snapshots; models are retrained on the next cycle

## 10. Model Governance & HITL (AI Model Governance, Safety & Human-in-the-Loop Review)

**AUTOMATED EVALUATION**

- Temporal holdout precision, recall, AUC _(component)_
- Calibration (Brier, reliability) _(component)_
- Fairness audit by segment _(component)_
- Leakage + stability checks _(component)_

**(ungrouped)**

- Metric gate P>=85, R>=80, AUC>=0.90 _(decision)_
- Approval gate _(decision)_
- Reject / rework (keep previous model) _(component)_

**HUMAN REVIEW (HITL)**

- Data scientist review _(component)_
- DPO / risk sign-off (fairness, privacy) _(component)_
- Marketing threshold approval _(component)_
- Review queue (borderline models) _(component)_

**MODEL REGISTRY STAGES**

- Experimental _(database)_
- Staging _(database)_
- Candidate (shadow) _(database)_
- Production (champion) _(database)_

**LIVE SAFETY CONTROLS**

- Explainer required for promotion _(component)_
- Rollback < 15 min _(component)_
- Drift + degradation alerts (>= 3%) _(component)_
- Stale-score flag _(component)_
- Score + driver audit _(component)_
- Monthly outcome review _(component)_

**Connections**

-  -> Metric gate P>=85, R>=80, AUC>=0.90 [metrics]
- Metric gate P>=85, R>=80, AUC>=0.90 ->  [pass]
-  -> Approval gate [review done]
- Approval gate ->  [promote]
- Metric gate P>=85, R>=80, AUC>=0.90 --> Reject / rework (keep previous model) [fail]
- Approval gate -->  [reject / rollback]

**Components with no connection:** Temporal holdout precision, recall, AUC; Calibration (Brier, reliability); Fairness audit by segment; Leakage + stability checks; Data scientist review; DPO / risk sign-off (fairness, privacy); Marketing threshold approval; Review queue (borderline models); Experimental; Staging; Candidate (shadow); Production (champion); Explainer required for promotion; Rollback < 15 min; Drift + degradation alerts (>= 3%); Stale-score flag; Score + driver audit; Monthly outcome review

## 11. Resilience & Fallback (Resilience, High Availability & Score Fallback)

**GLOBAL TRAFFIC**

- Front Door health probes _(component)_ `azure2:networking/Front_Doors`
- Azure DNS _(component)_ `azure2:networking/DNS_Zones`

**PRIMARY: CENTRAL INDIA**

- AKS (3 zones) _(component)_ `azure2:containers/Kubernetes_Services`
- Cosmos DB (write region) _(component)_ `azure2:databases/Azure_Cosmos_DB`
- ADLS ZRS _(component)_ `azure2:storage/Storage_Accounts`
- Redis zone- redundant _(component)_ `azure2:databases/Cache_Redis`
- Event Hubs zone-redundant _(component)_ `azure2:analytics/Event_Hubs`
- Key Vault _(component)_ `azure2:security/Key_Vaults`

**SECONDARY: SOUTH INDIA**

- AKS (scaled down) _(component)_ `azure2:containers/Kubernetes_Services`
- Cosmos DB (read/failover) _(component)_ `azure2:databases/Azure_Cosmos_DB`
- ADLS GRS _(component)_ `azure2:storage/Storage_Accounts`
- Redis (rebuilt from Feast) _(component)_ `azure2:databases/Cache_Redis`
- ACR geo-replica _(component)_ `azure2:containers/Container_Registries`
- Key Vault (paired) _(component)_ `azure2:security/Key_Vaults`

**SCORE FALLBACK CHAIN (per request)**

- 1. Live model (KServe, < 500 ms) _(component)_
- 2. Cached batch score + "stale" flag _(component)_
- 3. Last known risk band (customer-level) _(component)_
- 4. Rule-based indicator (contract end, no login) _(component)_
- 5. Graceful message in CRM (no hard error) _(component)_

**RESILIENCE PATTERNS**

- Circuit breaker _(component)_
- Exponential backoff + jitter _(component)_
- Bulkheads (batch vs API pools) _(component)_
- PodDisruptionBudgets + 3 replicas _(component)_
- Idempotent batch retries _(component)_
- DR drill each quarter _(component)_

**Connections**

-  ->  [primary origin]
-  -->  [failover origin]
- Cosmos DB (write region) --> Cosmos DB (read/failover) [multi-region replication]
- ADLS ZRS --> ADLS GRS [geo-replication]
- 1. Live model (KServe, < 500 ms) --> 2. Cached batch score + "stale" flag [on timeout / 5xx]
- 2. Cached batch score + "stale" flag --> 3. Last known risk band (customer-level) [score missing]

**Components with no connection:** Front Door health probes; Azure DNS; AKS (3 zones); Redis zone- redundant; Event Hubs zone-redundant; Key Vault; AKS (scaled down); Redis (rebuilt from Feast); ACR geo-replica; Key Vault (paired); 4. Rule-based indicator (contract end, no login); 5. Graceful message in CRM (no hard error); Circuit breaker; Exponential backoff + jitter; Bulkheads (batch vs API pools); PodDisruptionBudgets + 3 replicas; Idempotent batch retries; DR drill each quarter

## 12. FinOps & Cost Optimization (FinOps & Cost Optimization)

**(ungrouped)**

- Score request / batch job _(component)_
- Fresh batch score? _(decision)_
- Serve stored score (~5 ms, ~zero marginal cost) _(component)_
- Needs live recompute? _(decision)_
- KServe on-demand pool (autoscaled, min 3) _(component)_
- Batch + training on spot nodes (60-70% off) _(component)_
- Storage tiering Hot > Cool > Archive _(component)_

**COST DRIVERS (Year 2 run cost ~USD 406K)**

- Compute (AKS, batch) ~43% _(component)_
- Run team ~37% _(component)_
- Licences & tools ~9% _(component)_
- Observability/security ~10% _(component)_
- Storage + network ~1% _(component)_

**COST CONTROLS**

- Azure Cost Management budgets + alerts _(component)_
- Mandatory tags (app, env, owner) _(component)_
- Reserved instances / savings plan _(component)_
- Scale staging to zero out of hours (KEDA) _(component)_
- Right-size Redis + AKS quarterly _(component)_
- Cost per 1,000 scores KPI _(component)_

**VALUE GUARDRAILS (outside AI TCO)**

- Offer cost per save USD 120 (base) _(component)_
- Break-even save rate 15.9% _(component)_
- Net margin per save USD 69 _(component)_
- Kill switch: offer cost > margin per save _(component)_
- A/B campaign uplift tracking _(component)_

**Connections**

- Score request / batch job -> Fresh batch score? [check]
- Fresh batch score? -> Serve stored score (~5 ms, ~zero marginal cost) [yes]
- Fresh batch score? -> Needs live recompute? [no]
- Needs live recompute? -> KServe on-demand pool (autoscaled, min 3) [yes]

**Components with no connection:** Batch + training on spot nodes (60-70% off); Storage tiering Hot > Cool > Archive; Compute (AKS, batch) ~43%; Run team ~37%; Licences & tools ~9%; Observability/security ~10%; Storage + network ~1%; Azure Cost Management budgets + alerts; Mandatory tags (app, env, owner); Reserved instances / savings plan; Scale staging to zero out of hours (KEDA); Right-size Redis + AKS quarterly; Cost per 1,000 scores KPI; Offer cost per save USD 120 (base); Break-even save rate 15.9%; Net margin per save USD 69; Kill switch: offer cost > margin per save; A/B campaign uplift tracking
