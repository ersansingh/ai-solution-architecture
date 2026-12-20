# Feature Store Guide

Source diagrams: `docs/training/session6 - Data Strategy, Engineering & Governance/3.0.1.FeatureStore_Comparision.png` and `3.1.Multicloud Feature Store.png`.

## What a feature store solves

A feature store is the ML equivalent of a data warehouse for features. It addresses:
- training-serving skew;
- feature reuse across teams;
- online + offline feature consistency;
- real-time feature serving;
- feature governance and lineage.

Components: offline store (training, point-in-time joins), online store (low-latency serving), registry / metadata, transformation pipelines (batch and streaming), materialization jobs.

**Do you need one?** A single batch-scored model with features computed in one SQL job usually does not; a versioned Gold feature table plus point-in-time correct training queries is enough. A feature store earns its cost when there is online inference with freshness needs, several models or teams sharing features, streaming features, or strict training-serving consistency requirements. Say which case applies.

## Landscape (course positioning)

Axes: open source / DIY -> enterprise managed (vertical); platform capability (horizontal).
- Feast: centre - open source, flexible, bring your own infrastructure.
- Tecton: enterprise managed, streaming-first, enterprise grade.
- Hopsworks: high capability, open platform with end-to-end MLOps.
- Databricks Feature Store: lakehouse-native feature store on Databricks.
- Vertex AI Feature Store: managed feature store on Google Cloud.
- Also: SageMaker Feature Store (AWS-managed, online / offline), Snowflake Feature Store.

## High-level comparison

| Capability | Feast | Tecton | Hopsworks | Databricks FS | Vertex AI FS |
|---|---|---|---|---|---|
| Open source | Yes | No | Partial (open core) | No | No |
| Managed SaaS | No | Yes | Available | Yes (managed) | Yes (managed) |
| Online store | Yes | Yes | Yes | Limited | Yes |
| Offline store | BYO (BigQuery, Snowflake, Redshift, ...) | Managed | Managed | Delta Lake | BigQuery |
| Streaming features | Basic | Excellent | Good | Moderate | Moderate |
| Transformation engine | External (Spark, dbt, Flink) | Built-in | Built-in | Spark | Dataflow |
| Monitoring | Basic | Advanced | Advanced | Moderate | Moderate |
| Governance | Limited | Strong | Strong | Strong | Strong |
| Multi-cloud | Excellent | Good | Good | Primarily Databricks | GCP |
| Cost | Lowest | Highest | Medium-high | Medium | Medium |
| Learning curve | Medium | Low | Medium | Low | Low |

Operational complexity (1 low - 10 high, lower is better): Feast 9, Hopsworks 7, Databricks FS 5, Vertex AI FS 4, Tecton 3.
Relative cost (1 lowest - 10 highest): Feast 1, Databricks FS 5, Vertex AI FS 5, Hopsworks 7, Tecton 10.
Feast trades the lowest licence cost for the highest operating effort; Tecton is the reverse. Put both in the total-cost view.

## Architecture philosophy

1. **Feast (modular)**: feature definitions -> Feast registry -> offline store (BigQuery / Snowflake) + online store (Redis / DynamoDB) -> model training and inference. Pros: cloud agnostic, open source, bring your own storage, works with many systems. Cons: you manage infrastructure, no native pipeline orchestration, monitoring and governance need additional tools.
2. **Tecton (streaming-first)**: raw data -> feature pipelines (SQL / Spark / Flink) -> Tecton feature platform -> offline and online store -> models. Pros: fully managed, streaming-first, built-in monitoring and lineage, governance and SLA-backed. Cons: expensive, vendor lock-in, less flexible than Feast.
3. **Hopsworks (end-to-end)**: data sources -> feature engineering -> feature store -> training and serving -> model registry. Pros: end-to-end MLOps, governance, lineage, discovery, model registry. Cons: larger platform footprint, more operational complexity than Feast.
4. **Databricks Feature Store (lakehouse)**: Delta Lake / Unity Catalog -> feature engineering (Spark) -> feature store -> training and serving -> ML models. Pros: native lakehouse integration, strong governance (Unity Catalog), easy sharing. Cons: Databricks-centric, less mature online serving than Tecton.
5. **Vertex AI Feature Store (GCP)**: BigQuery / data sources -> Dataflow transformations -> Vertex AI Feature Store -> training and serving -> Vertex AI models. Pros: BigQuery integration, fully managed, integrated with Vertex AI pipelines. Cons: GCP-centric, limited multi-cloud portability.

## When to choose what

| Choose | If | Typical users |
|---|---|---|
| Feast | You already have Spark / Flink / dbt pipelines; want open-source flexibility; run on multiple clouds; have strong platform engineers; cost matters | Startups, platform teams, multi-cloud orgs |
| Tecton | Real-time ML is business critical (fraud, recommendations, dynamic pricing); need enterprise SLAs; large MLOps teams | FinTech, e-commerce, large enterprises |
| Hopsworks | Want a full MLOps platform; strong governance; heavy compliance | Healthcare, banking, manufacturing |
| Databricks FS | Already on Databricks; want lakehouse-native feature management | Databricks customers, lakehouse teams |
| Vertex AI FS | On Google Cloud; want a managed store with BigQuery integration | GCP customers, data and ML teams |
| SageMaker FS | AWS-centric, SageMaker for training and hosting | AWS ML teams |

Key takeaway from the course: Feast = flexibility and control; Tecton = performance and scale; Hopsworks = governance and MLOps; Databricks and Vertex = cloud-native convenience. For large-scale use cases with strict SLAs (fraud, recommendations), Tecton is the stronger choice despite cost.

## Recommended pattern for modern GenAI + ML platforms

Bronze / Silver / Gold lakehouse -> Feast (feature store) -> ML models (XGBoost, DL) and vector DB (e.g. Pinecone) -> online serving / APIs. Why Feast here: lowest cost, cloud agnostic, works with BigQuery, Snowflake and Delta Lake, easy Redis online serving, strong open-source ecosystem.

## Multicloud feature store pattern (Feast as vendor-neutral control plane)

- **Control plane (cloud-agnostic, Feast)**: feature registry (definitions, schemas, entities), metadata store (offline / online source config), discovery and search, Git-based versioning, access control and governance, lineage (data -> feature -> model), integrations and plugins (Spark, Databricks, Airflow, Kubernetes). Feast API server: gRPC / REST, SDKs (Python, Java, Go), CLI, web UI.
- **Feature compute and materialization (multi-cloud)**: batch (Spark, Databricks, EMR, Dataproc) for scheduled computation; streaming (Flink, Kafka, Kinesis, Event Hubs, Pub/Sub) for real-time features; orchestration (Airflow, Databricks Workflows, Prefect, Cloud Composer) for scheduling, backfills, incremental updates.
- **Cloud-local feature stores**:
  - AWS - offline: S3 (Parquet / Iceberg / Delta), Glue / EMR / Databricks, Athena / Redshift; online: DynamoDB, ElastiCache (Redis), Feast serving.
  - Azure - offline: ADLS Gen2 (Parquet / Delta / Iceberg), Azure Databricks, Synapse; online: Cosmos DB, Azure Cache for Redis, Feast serving.
  - GCP - offline: Cloud Storage (Parquet / Iceberg / Delta), Dataproc / Databricks, BigQuery; online: Bigtable, Memorystore (Redis), Feast serving.
- **Lakehouse per cloud**: Bronze -> Silver -> Gold feeding the offline store.
- **Consumption**: ML training (Databricks, SageMaker, Vertex AI) retrieves features; real-time inference (SageMaker, Azure ML, Vertex AI) via Feast SDK / REST; GenAI / RAG apps use features for context and personalization; BI for feature insights.
- **Cross-cloud capabilities (optional)**: metadata synchronization, feature consistency strategies, backfill and recovery, global discovery via the Feast registry, cross-cloud feature access when required. Keep feature data cloud-local; move metadata, not data, unless a requirement forces it.
- **Governance and operations**: data catalog (Unity Catalog, Glue, Purview, Dataplex), feature observability (Feast, Evidently, Grafana), data quality (Great Expectations, Deequ, Databricks DQ), audit and compliance (GDPR, HIPAA, SOC 2), access control (IAM, Entra ID, Cloud IAM), cost monitoring, CI/CD for features (GitHub Actions, Azure DevOps, Cloud Build), alerting (Prometheus, Grafana, CloudWatch, Cloud Monitoring).
- **Security and infrastructure**: identity (IAM / Entra ID / Cloud IAM), network (VPC / VNet / peering), encryption, secrets (Secrets Manager, Key Vault, Secret Manager), Kubernetes (EKS / AKS / GKE), multi-region and DR, private endpoints, compliance.

## Evaluation checklist for the recommendation

- Point-in-time correct joins tested on a known label set (no leakage).
- Online p99 latency at target QPS measured, not quoted.
- Feature freshness SLA per feature group and how it is monitored.
- Backfill time for a new feature over the full history.
- Feature ownership, versioning, deprecation policy.
- Training-serving skew check (same transformation code or validated parity).
- Total cost including the platform team needed to run it.
