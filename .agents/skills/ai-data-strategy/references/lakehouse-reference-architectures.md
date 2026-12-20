# Lakehouse Reference Architectures

Source diagrams (repo root relative): `docs/training/session6 - Data Strategy, Engineering & Governance/`
- `1.0.Azure-databricks-datalakehouse.png`
- `1.1.GCP-data -lakehouse-architecture.png`
- `1.3.AWS-Native Data Lakehouse Architecture.png`
- `2.0.multicloud-databricks-datalakehouse.png`
- `2.1.multicloud-snowflake-datalakehouse.png`
- `2.2.lakehouse_providers_comparision.png`

All five share one band layout. Reuse it for the use case's diagram:

1. Data sources (any cloud / on-prem): operational DBs, SaaS apps, files and documents, logs and events, IoT, APIs and external feeds.
2. Ingestion and integration (batch, streaming, CDC, orchestration).
3. Lakehouse storage: object storage + open table formats + medallion Bronze -> Silver -> Gold.
4. Processing / compute and data engineering.
5. Analytics and consumption (BI, SQL, apps, APIs, sharing).
6. AI / ML / GenAI (feature store, vector search, model training and serving).
7. Governance, security and operations band; network and platform foundation band; legend colouring components by ownership (cloud-native, platform vendor, open format / open source, third party).

## Contents
- A. AWS-native lakehouse
- B. Azure-native lakehouse with Databricks
- C. GCP-native lakehouse
- D. Multicloud Databricks lakehouse
- E. Multicloud Snowflake lakehouse
- F. Five-provider comparison

---

## A. AWS-native lakehouse ("Secure, Open, Governed, AI/ML Ready, Scalable")

- **Ingestion and orchestration**: Glue (serverless batch ETL/ELT), AppFlow (SaaS), DMS (DB migration and ongoing replication), Kinesis (Data Streams, Firehose), MSK (managed Kafka), EventBridge (event-driven), Step Functions (workflows), MWAA (Airflow, optional).
- **Storage**: Amazon S3. Open table formats: **Apache Iceberg (recommended on AWS; full support in Glue, Athena, EMR, Redshift)**, Delta Lake (compatible, validate), Apache Hudi (compatible, validate; incremental and CDC). File formats: Parquet (columnar, recommended), ORC, Avro (row-based). Medallion in S3: Bronze (landing, all batch and streaming data, immutable, low-cost), Silver (cleansing, standardization, quality checks, enrichment), Gold (business logic aggregations, optimized for analytics and ML, ready for consumption).
- **Processing and analytics** (choose by workload, not all required): Glue (serverless ETL, Spark), EMR (Spark, Hadoop, Trino, Presto, Ray), Athena (serverless SQL on S3: Iceberg, Parquet, ORC), Redshift (warehouse with S3 integration), Lambda, OpenSearch (log analytics, search).
- **AI / ML / GenAI**: SageMaker (development, training, deployment), Bedrock (foundation models), SageMaker Feature Store (online / offline), SageMaker Vector Search (RAG), SageMaker Pipelines (MLOps), Kendra (enterprise search, optional).
- **Consumption**: QuickSight, SQL analytics (Athena, Redshift, Spark SQL), ML / GenAI apps (custom apps, chatbots, RAG), APIs and data sharing.
- **Governance, security, operations**: Lake Formation (governance, fine-grained access), Glue Data Catalog (metadata, schema, lineage), IAM, KMS, Secrets Manager, CloudTrail, Glue Data Quality, lineage via Glue Catalog / Lake Formation, data classification and masking, S3 Object Lock (immutability, retention), CloudWatch, VPC endpoints / PrivateLink, compliance (GDPR, HIPAA, SOC 2).
- **When to choose what**:
  - Glue + Athena + S3 = serverless lakehouse: serverless ad hoc analytics, cost-effective, simple to moderate analytics on S3.
  - Redshift + S3 = high-performance warehouse: enterprise BI, complex queries, high concurrency.
  - EMR (Spark) = custom distributed processing: custom frameworks, libraries, large-scale batch.
  - Kinesis / Managed Flink = real-time pipelines: low-latency streaming.
  - SageMaker / Bedrock = ML and GenAI with AWS integration and security.
  - Databricks or Snowflake on AWS = alternative third-party lakehouse: advanced features, multi-cloud strategy or existing investment; not AWS-native.
- **End-to-end retail example**: POS, web/mobile, clickstream and IoT -> Kinesis (real time) + Glue (batch) + EventBridge / Step Functions -> S3 Bronze / Silver / Gold -> Glue / EMR transform, data quality and enrichment, create Iceberg analytics tables -> Athena ad hoc, Redshift BI -> SageMaker demand forecasting, Bedrock product recommendations -> QuickSight dashboards, APIs and retail data products.

## B. Azure-native lakehouse with Databricks ("clear ownership boundaries: Azure cloud services vs Databricks platform services")

- **Azure ingestion and integration (Azure-native)**: Data Factory (batch ETL/ELT, copy, mapping, pipelines), Event Hubs (high-throughput streaming), IoT Hub (device telemetry), Functions (event-driven), Logic Apps (workflow orchestration), API Management (API ingestion and governance). Landing zone (raw) on ADLS Gen2, all data types.
- **Databricks lakehouse platform (Databricks-managed, running on Azure)**: workspaces deployed on Azure (notebooks, jobs, clusters, SQL warehouses, model serving).
  - Ingestion and processing: Auto Loader (incremental ingestion), Lakeflow Jobs (orchestration), Delta Live Tables / Lakeflow Declarative Pipelines (ETL/ELT, data quality).
  - Engineering and compute: Apache Spark / Photon, Databricks Workflows, Databricks Runtime (Scala, Python, SQL, R).
  - Warehousing and analytics: Databricks SQL, Lakehouse Federation (query external data).
  - AI / ML / GenAI: Mosaic AI (training, tuning, RAG, agents), Feature Store, MLflow (experiments, registry), Vector Search.
- **Storage**: ADLS Gen2 (Azure-native object storage). Open table formats managed by Databricks: Delta Lake / Delta tables (primary in Databricks), Apache Iceberg (compatibility-dependent for selected features / runtimes), Parquet. Bronze (raw) -> Silver (cleansed, conformed) -> Gold (curated, aggregated).
- **Consumption**: Power BI (Azure-native), Databricks SQL dashboards, Genie (natural-language analytics), ML training, model serving (real-time inference), RAG applications, custom apps, API consumers, Delta Sharing / marketplaces.
- **Governance (integrated)**: Entra ID (identity, SSO, RBAC), Purview (enterprise catalog, lineage, compliance) integrated with **Unity Catalog** (Databricks: catalogs, schemas, tables, volumes; fine-grained access; lineage; model and feature governance). Purview and Unity Catalog have complementary responsibilities, not interchangeable ones. Key Vault, Azure Monitor / Log Analytics, Databricks System Tables (platform monitoring, audit logs, usage).
- **Network and infrastructure (Azure-native)**: VNet, Private Endpoints / Private Link, NSG / Firewall / DDoS, encryption at rest and in transit, multi-AZ / DR, Azure Resource Manager.
- **Deployment and ownership**: the Azure subscription is customer-managed (VNet, private endpoints, ADF, Event Hubs, Key Vault, Purview, Monitor, ADLS Gen2, IAM / Azure Policy). Databricks is a separate managed platform on Azure: Databricks owns the SaaS control plane; customer-managed workspaces in the Azure subscription hold clusters, SQL warehouses, jobs, model serving, Unity Catalog, system tables.
- Official reference: https://learn.microsoft.com/en-us/azure/databricks/lakehouse-architecture/reference

## C. GCP-native lakehouse ("Google Cloud services, open lakehouse formats, governed analytics, AI/ML ready")

- **Ingestion and integration**: Pub/Sub (real-time events), Datastream (CDC from databases), Dataflow (batch and streaming, Apache Beam), Storage Transfer Service (bulk to Cloud Storage), BigQuery Data Transfer Service (SaaS and Google sources), Cloud Composer (managed Airflow), APIs and connectors.
- **Storage**: Cloud Storage. Open formats: Apache Iceberg (supported in BigLake and open ecosystem), Parquet, Avro, ORC. **BigLake** = lakehouse catalog and interoperability layer: unified governance, fine-grained access and open lakehouse on Cloud Storage (exact table format and engine support depend on service and configuration). Medallion in Cloud Storage: Bronze (landing, immutable, low-cost), Silver (cleansing, standardized formats, enriched and conformed), Gold (business-ready, aggregations / data marts, optimized for analytics and ML).
- **Compute and data engineering**: BigQuery (serverless SQL analytics and warehousing), Dataflow, Dataproc / Dataproc Serverless (managed Spark, Hadoop), Cloud Run / Cloud Functions, Dataform (SQL transformations, tests, dependencies), Cloud Composer (pipeline orchestration).
- **Analytics and consumption**: BigQuery, Looker (BI, semantic modelling), Looker Studio, Connected Sheets, authorized APIs (data products, external consumption).
- **AI / ML / GenAI**: Vertex AI (training, deployment), Vertex AI Feature Store (online and offline), Vertex AI Vector Search (RAG, semantic search), Vertex AI Model Garden (foundation models incl. Gemini), BigQuery ML.
- **Optional external ecosystem**: Apache Spark (ODBC), Trino (federated query), dbt, Airflow, Databricks (via external tables, Delta Sharing or connectors), partner / ISV applications.
- **Governance, security, operations**: Dataplex Universal Catalog (catalog, metadata, lineage, discovery), Dataplex Data Quality, IAM, policy tags and column-level security (row / column controls), Cloud KMS (CMEK), Secret Manager, Cloud Logging, Cloud Monitoring, VPC Service Controls (exfiltration protection), compliance (GDPR, HIPAA, SOC 2), lineage and impact analysis via Dataplex, cost management.
- **Network and platform**: projects and folders, VPC, Private Service Connect, Cloud Interconnect (hybrid), regional / multi-region deployment, resource management (quotas, policies).

## D. Multicloud Databricks lakehouse

- **Platform principles**: open, secure, governed, interoperable, multi-cloud, collaborative.
- **Ingest**: batch (Lakeflow Connect, Auto Loader, batch files from S3 / ADLS / GCS, COPY INTO, third-party connectors); CDC (Debezium, Informatica / Fivetran, partner connectors); streaming (Kinesis, Event Hubs, Pub/Sub, Kafka); transform and orchestrate (Databricks Workflows, notebook jobs, Delta Live Tables, dbt).
- **Databricks-native capabilities**: data engineering (Lakeflow, Auto Loader, DLT, Spark, notebooks); streaming (Structured Streaming, Kafka integration, Delta streaming tables, real-time analytics); SQL warehousing (Databricks SQL, SQL endpoints, serverless SQL, BI acceleration, query federation); data science and ML (MLflow, Feature Store, model training, evaluation, registry); GenAI / RAG / agents (Mosaic AI, Model Serving, Vector Search, LangChain / tools, agent frameworks); orchestration and collaboration (notebooks, workflows, repos, Databricks Apps).
- **Unity Catalog (centralized governance)**: data governance, fine-grained access control, lineage, catalog and discovery, audit and compliance, cross-cloud sharing (Delta Sharing), open table format management.
- **Storage**: per cloud - S3, ADLS Gen2, Cloud Storage - each holding Delta Lake (native), Iceberg (supported), Hudi (external integration). Delta Sharing between clouds. Parquet is the underlying columnar file format. **Data remains in your cloud storage**; open formats; governed and accessed through Unity Catalog.
- **Consumption**: BI (Power BI, Tableau, Looker, Qlik), data science and ML (notebooks, MLflow, Feature Store), GenAI / RAG apps (model endpoints, vector search, agent apps, copilots, enterprise assistants), data products and APIs (REST, SQL endpoints, Databricks Apps, marketplace), operational apps (alerts, automation).
- **Integrate**: identity (SSO via Entra ID / Okta, IAM roles, service principals), network (Private Link / PSC, VPC peering / VNet, on-prem), governance and compliance (audit logs, data policies, GDPR / HIPAA), CI/CD (GitHub / GitLab, Terraform, Databricks Asset Bundles), orchestration (Databricks Workflows, Airflow, Prefect, n8n).
- **Foundation services across clouds**: security (encryption, VPC, Private Link, secrets), observability (system, data and pipeline, data and model monitoring), reliability and DR (multi-region, backups, HA), cost (autoscaling, serverless, right-sized clusters, usage monitoring and chargeback), platform management (cluster policies, workspaces, dev / test / prod isolation).
- **Key benefits claimed**: unified lakehouse across AWS, Azure, GCP; multiple table formats; data stays in your cloud; unified governance with Unity Catalog; multi-engine interoperability; batch, streaming, ML and GenAI.
- **Caveat**: Hudi integration means query and write support via Spark connectors and compatible runtimes; not a first-class Unity Catalog table format. Validate.

## E. Multicloud Snowflake lakehouse ("AI Data Cloud")

- **Ingest**: batch (Snowpipe, Snowpipe Streaming, Snowflake Connector for Kafka, REST API, third-party connectors such as Informatica / Fivetran); streaming (Kafka, Kinesis, Event Hubs, Pub/Sub, Confluent); CDC (Snowflake database replication, partner connectors); transform and orchestrate (dbt, Spark, Airflow, Glue, Azure Data Factory, Cloud Dataflow).
- **Snowflake-native capabilities**: data engineering (Snowpipe, Streams and Tasks, Dynamic Tables, data APIs, external functions, connectors); warehousing (Snowflake SQL, secure data sharing, materialized views, data marts, hybrid tables, semantic views); data science and ML (Snowflake ML, Cortex AI, model training and inference, feature store, model registry); apps (Streamlit in Snowflake, Native Apps, notebooks, Python / Java / Scala, Snowpark, Marketplace); governance (Horizon Catalog, lineage, access policies, classification, audit and compliance, cross-region sharing).
- **Storage**: per cloud - S3, ADLS Gen2, Cloud Storage - with **Apache Iceberg** tables plus Parquet / ORC / Avro files and Bronze / Silver / Gold. Data sharing across clouds. External ecosystem (optional): Delta Lake (external, via connectors), Apache Hudi (external, compatibility-dependent), Trino, Presto, Spark, Flink.
- **Consumption**: BI (Power BI, Tableau, Looker, Qlik); Cortex AI, Snowflake ML, notebooks; GenAI (Cortex AI, vector search, Snowflake apps: RAG, agents); applications and APIs (REST, GraphQL, Native Apps, external apps, marketplace); sharing and collaboration (secure sharing, clean rooms, marketplace, native apps).
- **Foundation services**: security (cloud-native + Snowflake), observability (Snowflake monitoring + CloudWatch / Azure Monitor / Cloud Monitoring), reliability (multi-region, Time Travel and Fail-safe, backups), cost (auto-scaling compute, right-sized warehouses, usage monitoring, storage lifecycle), platform (warehouse and resource monitors, environment isolation).
- **Key benefits claimed**: unified lakehouse across clouds; open table format support (Iceberg); data can remain in your cloud storage; centralized governance with Horizon; built-in AI/ML with Cortex and Snowflake ML; secure, compliant, enterprise-ready.

## F. Five-provider comparison (as of May 2026; verify by region and edition)

| Criterion | Databricks Data Intelligence Platform | Snowflake AI Data Cloud | Microsoft Fabric (OneLake) | Google BigQuery + BigLake | AWS lakehouse (S3 + Iceberg) |
|---|---|---|---|---|---|
| Core vision | Lakehouse for engineering, analytics and AI on open data | Unify data, apps and AI with governance across clouds | Unified SaaS analytics on OneLake | Serverless warehouse with open lakehouse via BigLake | Composable lakehouse on AWS managed services |
| Foundation | Delta Lake | Iceberg, Parquet, ORC, Avro (Snowflake and external tables) | OneLake + Delta Parquet | BigLake with Iceberg, Parquet, ORC | S3 + Iceberg, Parquet, ORC |
| Compute | Spark (Photon), SQL, Python, Scala, R | Snowflake SQL engine, Snowpark (Python, Java, Scala), Spark-compatible | Distributed SQL, Spark, KQL, real-time | Dremel (serverless): SQL, Python, R | Athena (Trino), Redshift, EMR (Spark), Glue |
| Ingestion | Auto Loader, Structured Streaming, CDC, APIs, files, DBs | Snowpipe, Snowpipe Streaming, Openflow, CDC, APIs | Data Factory pipelines, real-time ingestion, shortcuts | Dataflow, Datastream, Pub/Sub, Storage Transfer | Kinesis, MSK, DMS, Glue, S3 Transfer |
| Engineering | DLT, Workflows, notebooks, jobs | Dynamic Tables, Tasks, Streams, Snowpark, notebooks | Data Factory, Dataflows Gen2, notebooks, Spark | Dataform, Dataflow, Dataproc, notebooks | Glue ETL, EMR, MWAA, Step Functions |
| Warehousing | Databricks SQL, Lakehouse Federation | Warehouses, data marts, materialized views | Warehouse, Lakehouse SQL endpoint | BigQuery (serverless), BI Engine, MVs | Redshift, Athena, QuickSight, Lake Formation governed tables |
| AI / ML | Mosaic AI, MLflow, Feature Store, Model Serving, Vector Search, agent framework | Cortex AI, Cortex Search, Feature Store, Model Registry, Snowpark ML, model serving | Azure ML integration, data science, AutoML, vector search (preview) | BigQuery ML, Vertex AI, vector search, model registry | SageMaker, Bedrock, OpenSearch vector, SageMaker Feature Store |
| Governance | Unity Catalog (fine-grained access, lineage, classification, audit) | Horizon Catalog (open catalog, lineage, governance, sharing) | Purview integration, sensitivity labels, RBAC | Dataplex, Data Catalog, IAM, policy tags, lineage | Lake Formation, Glue Data Catalog |
| Sharing / marketplace | Delta Sharing, clean rooms, marketplace, Data Apps | Secure data sharing, clean rooms, Marketplace | OneLake sharing, apps, marketplace | Analytics Hub, clean rooms, marketplace | Data Exchange, Clean Rooms (preview) |
| Clouds | AWS, Azure, GCP | AWS, Azure, GCP (Snowgrid) | Azure only | Google Cloud only | AWS only |
| Deployment | SaaS, bring your own cloud | SaaS, cross-cloud (Snowgrid) | SaaS, Azure-managed | SaaS, fully serverless, Google-managed | Managed services in customer VPC / account |
| Best for | Data engineering, real-time, complex pipelines, AI/ML, GenAI | Enterprise analytics, SQL workloads, sharing, governed AI | Microsoft-first orgs, BI, self-service | Serverless analytics, fast insights, IoT, web scale, ML | AWS-centric orgs, build-your-own lakehouse |
| Course rating (of 5) | 5 - engineering and streaming, AI/ML and GenAI, open lakehouse | 5 - SQL analytics and performance, governance and sharing, AI/ML with Cortex | 4.5 - Microsoft ecosystem, ease of use, unified SaaS | 4.5 - serverless and scale, cost efficiency, real-time and ML | 4.5 - cloud-native services, flexibility and control, composable |

Use the ratings as the course's opinion, not as a scoring input; score against the use case's own criteria.
