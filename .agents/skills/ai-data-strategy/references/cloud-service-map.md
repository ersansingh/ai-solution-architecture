# Cross-Cloud Data Service Map (AWS / Azure / GCP / open source)

Source: `docs/training/session6 - Data Strategy, Engineering & Governance/AWS_Azure_GCP_Cloud_Services_Reference.pdf`.

This is a broad reference inventory, not an exhaustive catalogue of every SKU, region, preview, API or tier. Cross-cloud mappings are architectural synthesis, not exact feature parity. Verify current product documentation and regional availability before final design or procurement.

**Equivalence levels**
- **Strong conceptual match** - broadly similar role.
- **Partial** - capabilities, operating model, governance or supported workloads differ.
- **Pattern, not product** - an architectural convention, not a vendor service.
- **Open format** - compatibility varies by engine.

**Suggested workflow**: 1) filter by domain; 2) pick the target pattern in the decision guide; 3) verify open formats, identity, lineage and access enforcement; 4) validate regional availability, cost and operational ownership.

## Contents
1. Sources and connectivity
2. Ingestion and integration
3. Storage and lakehouse
4. Processing and compute
5. Analytics and consumption
6. AI / ML / GenAI
7. Governance and catalog
8. Security and identity
9. Operations and platform
10. Engineering ecosystem
11. Architecture patterns
12. Decision guide
13. Formats and core design cautions

---

## 1. Sources and connectivity

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| Relational DBs | RDS, Aurora; Redshift (warehouse) | Azure SQL DB / MI, Azure DB for PostgreSQL / MySQL | Cloud SQL, AlloyDB, Spanner; BigQuery (analytics) | PostgreSQL, MySQL, SQL Server, Oracle | Conceptual | Compare engine, latency, HA, extensions, migration |
| NoSQL / KV / document | DynamoDB, DocumentDB, Keyspaces | Cosmos DB, Table Storage | Firestore, Bigtable | MongoDB, Cassandra, Redis | Conceptual | Model and consistency semantics vary |
| SaaS apps | AppFlow, partner connectors | Data Factory / Fabric Data Factory connectors | Application Integration, Dataflow templates | Fivetran, Airbyte, Informatica, Matillion | Partial | Connector coverage, API quotas, CDC, pricing vary |
| Files / unstructured | S3, Transfer Family, DataSync | Blob Storage, ADLS Gen2, Storage Mover | Cloud Storage, Storage Transfer Service | SFTP, NFS/SMB | Strong | Object storage is the durable landing zone; keep raw data and provenance |
| APIs / external feeds | API Gateway, AppFlow, Data Exchange | API Management, ADF connectors, Logic Apps | Apigee, Application Integration, Cloud Run / Functions | REST/GraphQL, Kafka Connect, Airbyte | Partial | API management is not ETL; use both when needed |

## 2. Ingestion and integration

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| Batch ETL / ELT | Glue, DataSync, AppFlow | Data Factory, Fabric Data Factory, Databricks Lakeflow | Dataflow batch, BigQuery Data Transfer Service, Storage Transfer | Airbyte, Fivetran, Informatica, dbt | Strong | Fabric Data Factory for new Fabric designs; ADF for existing / hybrid |
| CDC / replication | DMS, Glue connectors, zero-ETL integrations | ADF CDC / Copy, Fabric Mirroring | Datastream, Database Migration Service, BigQuery replication | Debezium, Qlik Replicate, Fivetran | Partial | Validate source support, log retention, latency, schema evolution, exactly-once |
| Event streaming / bus | Kinesis Data Streams, Data Firehose, MSK | Event Hubs, Event Grid, Service Bus | Pub/Sub, Eventarc | Kafka, Redpanda | Strong | Event bus, event router and durable stream are distinct patterns |
| IoT | IoT Core, Kinesis, Greengrass | IoT Hub, IoT Operations, Event Hubs | Pub/Sub, Dataflow | MQTT brokers, Kafka | Partial | Device identity, edge connectivity, schema registry, fleet management |
| Event-driven functions | Lambda, EventBridge | Functions, Event Grid, Logic Apps | Cloud Functions, Cloud Run, Eventarc | Knative, OpenFaaS | Strong | Not a substitute for long-running Spark / SQL jobs |
| Bulk transfer | DataSync, Snowball, Transfer Family | Data Box, Storage Mover, AzCopy | Storage Transfer Service, Transfer Appliance | rclone, rsync | Partial | Online vs offline by volume, bandwidth, deadline |
| Orchestration | MWAA (Airflow), Step Functions, Glue Workflows | ADF / Fabric pipelines, Logic Apps, Databricks Workflows | Cloud Composer (Airflow), Workflows | Airflow, Prefect, Dagster, n8n | Strong | Orchestration coordinates jobs; it does not do heavy processing |
| Stream processing | Managed Service for Apache Flink, Glue Streaming | Stream Analytics, Databricks Structured Streaming, Fabric Real-Time Intelligence | Dataflow streaming, Managed Kafka integrations | Flink, Spark Structured Streaming, Kafka Streams | Partial | Choose by event-time semantics, state, latency, language, operating model |
| Data quality / validation | Glue Data Quality, Deequ | Fabric DQ, Databricks expectations | Dataplex data quality, BigQuery DQ scans | Great Expectations, Soda, Deequ | Partial | Version rules; run at ingestion and curated-layer boundaries |
| Schema registry / contracts | Glue Schema Registry | Azure Schema Registry (Event Hubs) | Pub/Sub schemas | Confluent Schema Registry, Apicurio | Partial | Coverage differs for batch files vs streaming events |

## 3. Storage and lakehouse

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| Object storage / data lake | S3, S3 Tables | ADLS Gen2, Blob, OneLake | Cloud Storage | MinIO, Ceph | Strong | Storage and table format are separate choices; object storage is not a transactional table format |
| Unified lakehouse platform | SageMaker lakehouse / Unified Studio; S3 + Glue + Lake Formation + engines | Microsoft Fabric (OneLake, Lakehouse, Warehouse); Azure Databricks | BigLake + BigQuery + Cloud Storage; Dataplex | Databricks, Snowflake, Dremio, Starburst | Partial | AWS composable; Fabric integrated SaaS; Databricks cross-cloud; GCP = BigQuery + BigLake |
| Databricks platform | Databricks on AWS | Azure Databricks | Databricks on Google Cloud | Lakeflow, Delta Lake, Unity Catalog | Cross-cloud product | Integrations and features differ by cloud; data stays in customer storage |
| Warehouse-centric | Redshift | Fabric Warehouse, Synapse dedicated SQL pool | BigQuery | Snowflake, ClickHouse | Partial | Lake access, openness, storage coupling and cost models vary |
| Bronze / raw | S3 raw prefix | ADLS / OneLake raw zone | Cloud Storage raw zone | Delta / Iceberg / Hudi optional at landing | Pattern | Immutable / append-only, source metadata, ingestion timestamp, replay |
| Silver / conformed | S3 + Glue / EMR / Databricks | ADLS / OneLake + Databricks / Fabric / Synapse | Cloud Storage + Dataflow / Dataproc / BigQuery | Delta, Iceberg, Hudi, Parquet | Pattern | Store quality rules, schema versions, lineage with outputs |
| Gold / serving | S3 + Athena / Redshift / QuickSight | OneLake / Fabric Warehouse / Power BI; Databricks SQL | BigQuery / Looker; BigLake | dbt, semantic layers | Pattern | Optimize for consumption and stable contracts, not a copy of Silver |
| Delta Lake | Engine-dependent on AWS | Native in Azure Databricks; Fabric uses Delta/Parquet | Via Databricks and selected integrations | Delta Lake | Open format | Not every engine supports every Delta feature / protocol version |
| Apache Iceberg | Glue Catalog, Athena, EMR, Redshift, S3 Tables | Databricks and selected Fabric integrations | BigLake supports Iceberg; BigQuery engines vary by operation | Iceberg, Polaris-compatible catalogs | Open format | Validate catalog, read/write, DML, maintenance, governance per engine |
| Apache Hudi | EMR / Glue, selected engines | Databricks or self-managed Spark | Dataproc / Spark | Hudi | Open format | Good for incremental / upsert / CDC; test query-engine compatibility |
| Parquet | S3, Athena, Glue, EMR, Redshift Spectrum | ADLS / OneLake, Fabric, Synapse, Databricks | Cloud Storage, BigQuery external tables, Dataproc | Apache Parquet | Open file format | No table-level ACID or catalog semantics on its own |
| Other formats | JSON, Avro, ORC, CSV, Protobuf | same, varies by service | same, varies by service | Avro, ORC, Protobuf | Format-specific | JSON for interchange, Avro / Protobuf for governed events, ORC / Parquet for analytics |
| Catalog / metastore | Glue Data Catalog | Unity Catalog, Purview, Fabric metadata | Dataplex Universal Catalog, BigLake metastore | Hive Metastore, Iceberg REST catalog | Partial | Catalog, lineage system and authorization engine are distinct |
| Federated query | Athena, Redshift Spectrum, SageMaker lakehouse federation | Databricks Lakehouse Federation, Fabric shortcuts, Synapse | BigLake, BigQuery external / federated query | Trino, Presto, Starburst, Dremio | Partial | Performance depends on connector, pushdown, network, auth |

## 4. Processing and compute

| Capability | AWS | Azure | GCP | Open | Level | Caveat |
|---|---|---|---|---|---|---|
| Managed Spark | EMR, Glue Spark | Azure Databricks, Synapse Spark, Fabric Spark | Dataproc, Dataproc Serverless | Spark, Hadoop | Strong | Cluster control, startup latency, serverless differ |
| SQL transformation / ELT | Athena, Redshift, Glue SQL | Fabric SQL, Databricks SQL, Synapse SQL | BigQuery SQL, Dataform | dbt, SQLMesh | Strong | Version-control and test models in CI/CD |
| Beam | Glue / EMR / Flink by workload | Databricks, Stream Analytics, Fabric RTI | Dataflow | Apache Beam | Partial | Dataflow is managed Beam; other clouds use other engines |
| Serverless ad hoc SQL | Athena | Fabric SQL analytics endpoint | BigQuery | Trino, Presto | Strong | Billing differs: scanned bytes, capacity, slots, compute units |
| Containers / custom | ECS, EKS, Batch, Lambda | AKS, Container Apps, Batch, Functions | GKE, Cloud Run Jobs, Batch | Kubernetes, Ray | Partial | Use for custom code; prefer native engines for standard SQL / Spark |

Do not conflate a data warehouse, a Spark runtime and an orchestration engine.

## 5. Analytics and consumption

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| Cloud warehouse | Redshift | Fabric Warehouse, Synapse | BigQuery | Snowflake, ClickHouse | Strong | Capacity and performance models differ |
| BI / semantic | QuickSight | Power BI | Looker, Looker Studio | Tableau, Qlik, Superset | Strong | Licensing, semantic model, Direct Lake / DirectQuery, RLS need design |
| Notebooks | SageMaker Studio / Unified Studio, EMR notebooks | Databricks, Fabric, Azure ML notebooks | Vertex AI Workbench, Colab Enterprise | Jupyter, VS Code | Strong | Control packages, secrets, budgets, promotion |
| Sharing / clean rooms | Data Exchange, Clean Rooms, Redshift sharing | Fabric sharing, OneLake shortcuts, Delta Sharing | Analytics Hub, BigQuery sharing, Clean Rooms | Delta Sharing, Iceberg sharing | Partial | Logical access vs physical copy; identity and egress |
| Data products / marketplace | Data Exchange, SageMaker Catalog / DataZone | Fabric data products, Purview, Azure Marketplace | Analytics Hub, Dataplex | Databricks / Snowflake Marketplace | Partial | Catalog entry != data product; define owner, SLA, quality, contract |

## 6. AI / ML / GenAI

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| ML platform | SageMaker AI | Azure ML; Fabric Data Science | Vertex AI | MLflow, Kubeflow, Ray, Metaflow | Strong | Fabric is analytics-integrated; Azure ML / Vertex / SageMaker give dedicated ML controls |
| Foundation models | Bedrock | Microsoft Foundry / Azure OpenAI | Vertex AI Model Garden / Gemini | Hugging Face, vLLM | Strong | Availability, region, quotas, content controls, private networking differ |
| Model serving | SageMaker endpoints, Bedrock inference | Azure ML online endpoints, Foundry endpoints | Vertex AI endpoints | KServe, Seldon, vLLM, Triton | Strong | Separate model hosting from managed FM APIs |
| Feature store | SageMaker Feature Store | Databricks Feature Engineering; Azure ML / Fabric options | Vertex AI Feature Store | Feast, Tecton, Hopsworks | Partial | Verify online serving, offline store, point-in-time joins, managed status |
| Vector search / RAG | OpenSearch vector engine, Bedrock Knowledge Bases | Azure AI Search, Databricks Vector Search | Vertex AI Vector Search, AlloyDB / Cloud SQL pgvector | Qdrant, Milvus, Weaviate, Pinecone, pgvector | Partial | Vector search may be a DB feature, a search service or a dedicated platform |
| Graph DB | Neptune | Cosmos DB Gremlin API | Spanner Graph; Neo4j on GCP | Neo4j, JanusGraph, TigerGraph | Partial | Complements vector search; not a replacement |
| Agent orchestration | Bedrock Agents, Step Functions, Lambda | Foundry Agent Service, Microsoft Agent Framework, Logic Apps | Vertex AI Agent Builder / ADK, Workflows | LangGraph, LangChain, CrewAI, AutoGen | Partial | Frameworks are not managed platforms; assess observability, state, tool permissions |
| Experiments / registry | SageMaker Experiments / Model Registry, MLflow | Azure ML registry, Databricks / Fabric MLflow | Vertex AI Experiments / Model Registry | MLflow, W&B | Partial | Link model to dataset version, commit, evaluation, approval |
| Evaluation / responsible AI | SageMaker Clarify, Model Monitor | Azure ML RAI dashboard, Foundry evaluations | Vertex AI evaluation / Model Monitoring, Model Armor | Evidently, Arize, WhyLabs, Ragas, DeepEval | Partial | Metrics differ for predictive ML vs LLM / RAG |
| Enterprise search | OpenSearch, Kendra | Azure AI Search | Vertex AI Search | OpenSearch, Elasticsearch, Vespa | Partial | May include ingestion, ranking, permission trimming |

## 7. Governance and catalog

| Capability | AWS | Azure | GCP | Open / third party | Level | Caveat |
|---|---|---|---|---|---|---|
| Enterprise catalog | Glue Data Catalog, DataZone / SageMaker Catalog | Purview, Fabric catalog, Unity Catalog | Dataplex Universal Catalog | OpenMetadata, DataHub, Amundsen | Partial | Catalog, lineage, quality and authorization are distinct capabilities |
| Fine-grained access | Lake Formation + IAM | Unity Catalog; Purview policies; RBAC / ACLs | BigLake / IAM, policy tags, Dataplex | Ranger, Immuta, Privacera | Partial | Test enforcement on every query engine and format |
| Lineage | Glue / DataZone lineage | Purview, Unity Catalog lineage | Dataplex / BigQuery lineage | OpenLineage, Marquez, DataHub | Partial | Coverage is connector / engine dependent; capture pipeline and table lineage |
| Data quality / observability | Glue DQ, CloudWatch | Purview integrations, Azure Monitor, Databricks Lakehouse Monitoring | Dataplex DQ, Cloud Monitoring | Great Expectations, Soda, Monte Carlo, Bigeye | Partial | Technical observability does not replace business quality ownership |
| Privacy / classification / masking | Macie, Lake Formation, Glue classifiers, KMS | Purview sensitivity labels, Defender, ACLs | Sensitive Data Protection, Dataplex, IAM, KMS | Immuta, Privacera, Presidio | Partial | Compliance depends on configuration, contracts, process and evidence |
| Audit logs | CloudTrail, CloudWatch Logs | Activity Log, Azure Monitor, diagnostic settings | Cloud Audit Logs, Cloud Logging | OpenTelemetry, SIEM | Strong | Enable per service; define retention, alerting, access |

## 8. Security and identity

| Capability | AWS | Azure | GCP | Open | Level | Caveat |
|---|---|---|---|---|---|---|
| Identity / SSO | IAM, IAM Identity Center, Cognito | Entra ID, Azure RBAC | Cloud IAM, Cloud Identity | Okta, Keycloak | Strong | Workload identity and short-lived credentials, not long-lived keys |
| Secrets and keys | Secrets Manager, Parameter Store, KMS | Key Vault, Managed HSM | Secret Manager, Cloud KMS | HashiCorp Vault | Strong | Secrets management and key management are different |
| Private networking | VPC, PrivateLink, endpoints, SGs, Network Firewall | VNet, Private Link, NSG, Azure Firewall | VPC, Private Service Connect, Cloud Firewall, VPC Service Controls | WireGuard, service mesh | Strong | Validate private access for every managed and serverless service |
| Encryption / compliance | KMS, S3 encryption, CloudTrail, Config | Key Vault, Azure Policy, Defender for Cloud | Cloud KMS, Org Policy, Security Command Center | Vault, OPA, Kyverno | Strong | Map controls to actual regulations and shared-responsibility boundaries |

## 9. Operations and platform

| Capability | AWS | Azure | GCP | Open | Level | Caveat |
|---|---|---|---|---|---|---|
| Monitoring | CloudWatch, CloudTrail, X-Ray | Azure Monitor, Log Analytics, App Insights | Cloud Monitoring, Logging, Trace | Prometheus, Grafana, OpenTelemetry, Datadog | Strong | Instrument data products and AI quality separately from infra |
| Cost | Cost Explorer, Budgets, CUR | Cost Management, Advisor | Cloud Billing, budgets, FinOps Hub | Kubecost, OpenCost | Strong | Tag owners and cost centres from the start |
| IaC | CloudFormation, CDK | ARM / Bicep, Terraform | Infrastructure Manager, Terraform | Terraform, Pulumi, OpenTofu | Partial | Terraform is cross-cloud; native IaC can integrate deeper |
| CI/CD | CodePipeline, CodeBuild | Azure DevOps, GitHub Actions | Cloud Build, Cloud Deploy | GitHub, GitLab CI, Jenkins | Strong | Separate gates for transformations, infra and models |
| Containers | EKS, ECS, ECR | AKS, Container Apps, ACR | GKE, Cloud Run, Artifact Registry | Kubernetes, Helm | Strong | Serverless containers may beat Kubernetes for simple services |
| DR | Multi-AZ, S3 replication, AWS Backup, Route 53 | AZs, Azure Backup, Site Recovery, GRS | Multi-region, Cloud Storage replication, Backup and DR | Velero, DB replication | Partial | RPO/RTO per data product, proven by restore tests |

## 10. Engineering ecosystem

- Lakehouse transformations: Glue ETL / EMR / dbt (AWS); Databricks Lakeflow, Fabric Data Factory / Dataflows, Synapse (Azure); Dataform, Dataflow, Dataproc, BigQuery SQL (GCP); dbt, Spark, Airflow, Dagster. Orchestration, transformation code and table format are selected independently.
- Kafka-compatible streaming: MSK; Event Hubs for Kafka; Managed Service for Apache Kafka / Pub/Sub. Kafka compatibility is not full Kafka parity.
- Transformation framework by SQL vs code, batch vs stream and team skills; avoid duplicate transformations across engines without one owner.

## 11. Architecture patterns

| Pattern | AWS | Azure | GCP | Open / cross-cloud | Best when | Caution |
|---|---|---|---|---|---|---|
| Serverless lake analytics | S3 + Glue Catalog + Athena + Lake Formation | Fabric Lakehouse / SQL endpoints | Cloud Storage + BigLake + BigQuery | Trino / Presto (partners) | Elastic query demand, low ops | Query pricing, concurrency, governance, open-format support |
| High-performance warehouse | Redshift + S3 | Fabric Warehouse / Synapse | BigQuery | Snowflake | Governed SQL analytics, high concurrency, dimensional models | Can coexist with a lakehouse; not every case needs both |
| Streaming-first | Kinesis / MSK + Flink + S3 + Athena / Redshift | Event Hubs + Stream Analytics / Databricks + ADLS / OneLake | Pub/Sub + Dataflow + BigQuery / GCS | Kafka + Flink + Iceberg | Event-driven products, telemetry, near-real-time | Latency targets, late events, replay, schema evolution, state recovery |
| AI-ready lakehouse | S3 + Glue / Lake Formation + SageMaker / Bedrock | ADLS / OneLake + Databricks / Fabric + Azure ML / Foundry | GCS / BigLake / BigQuery + Vertex AI | Databricks, MLflow, Feast, vector DBs | Curated data feeds features, training, RAG, inference | Govern datasets, features, embeddings, prompts, models, outputs separately |
| Multicloud lakehouse | S3 + AWS services | ADLS / OneLake + Azure services | GCS / BigLake / BigQuery | Iceberg, Delta Sharing, Trino, Kafka, Terraform; Databricks / Snowflake | Cross-cloud analytics on open formats | Not zero-copy or zero-egress; identity, networking, governance, data gravity dominate cost |
| Vector + graph retrieval | OpenSearch / Neptune + Bedrock / SageMaker | Azure AI Search / Cosmos DB graph + Foundry | Vertex AI Vector Search / Spanner Graph + Vertex AI | Qdrant / Milvus / Weaviate + Neo4j | Semantic similarity plus relationship traversal | Integrate only when relationships add value |
| Feature store for ML | SageMaker Feature Store | Databricks feature engineering; Azure ML / Fabric | Vertex AI Feature Store | Feast, Tecton, Hopsworks | Online / offline features, streaming features, governance | Test point-in-time correctness and online latency, not feature lists |

## 12. Decision guide

| Decision question | AWS leaning | Azure leaning | GCP leaning | Cross-cloud / open | Trade-off |
|---|---|---|---|---|---|
| Composable lakehouse on object storage | S3 + Glue Catalog + Lake Formation + Athena / EMR / Redshift | ADLS Gen2 + Databricks or Fabric / OneLake | GCS + BigLake + BigQuery / Dataproc | Databricks or Snowflake; Iceberg / Delta | Flexibility vs more integration and ops design |
| Integrated SaaS analytics | SageMaker lakehouse + AWS analytics (still composable) | Microsoft Fabric + OneLake | BigQuery-centred with BigLake / Dataplex | Snowflake, Databricks | Less stitching vs platform-specific patterns and capacity coupling |
| Complex Spark engineering, open lakehouse | EMR / Glue Spark / Databricks | Azure Databricks / Fabric Spark | Dataproc / Databricks | Spark + Iceberg / Delta / Hudi | Runtime compatibility, control, catalog and format support |
| Serverless SQL | Athena | Fabric SQL endpoint | BigQuery | Trino / Presto | Concurrency, billing, caching, governance, open-table support |
| Managed streaming | Kinesis / MSK / Managed Flink | Event Hubs / Stream Analytics | Pub/Sub / Dataflow / Managed Kafka | Kafka / Flink / Beam | Routing vs durable log vs stream compute are different layers |
| Catalog and lineage | Glue Catalog + Lake Formation + DataZone / SageMaker Catalog | Purview + Unity Catalog / Fabric | Dataplex Universal Catalog | DataHub / OpenMetadata / OpenLineage | Discovery, policy enforcement and lineage must be tested separately |
| Managed ML lifecycle | SageMaker AI | Azure ML; Fabric for integrated ML | Vertex AI | MLflow / Kubeflow / Feast | Training, registry, endpoints, evaluation, feature store, monitoring |
| Foundation models / GenAI | Bedrock | Foundry / Azure OpenAI | Vertex AI / Gemini | vLLM / Hugging Face | Model, region, safety, latency, quotas, data handling |
| Vector search for RAG | OpenSearch / Bedrock Knowledge Bases | Azure AI Search / Databricks Vector Search | Vertex AI Vector Search / AlloyDB | Qdrant / Milvus / Weaviate / Pinecone | Hybrid retrieval, filters, reranking, ops, tenancy, total cost |
| Cross-cloud data platform | AWS native + open formats | Azure native + open formats | GCP native + open formats | Databricks, Snowflake, Iceberg, Delta Sharing, Kafka, Terraform | Portability limited by governance, egress, proprietary services, parity |

## 13. Formats and core design cautions

| Topic | Options | Purpose | Design caution |
|---|---|---|---|
| Medallion layers | Bronze -> Silver -> Gold | Raw immutable landing -> cleaned / conformed -> curated business-ready | Logical pattern, not a product feature. Define ownership, quality gates, retention, replay |
| File formats | Parquet, ORC, Avro, JSON, CSV, Protobuf | Columnar analytics, row serialization, interchange, event schemas | A file format is not a table format; choose by workload and interoperability |
| Open table formats | Delta Lake, Iceberg, Hudi | Table metadata, snapshots / transactions, schema evolution, incremental updates | Engine / catalog support varies; validate DML, compaction, time travel, access control, versions |
| Indexing in Parquet | Row-group statistics, column chunk metadata, dictionary encoding, Bloom filters | Less data scanned via pruning and efficient decoding | Not a B-tree index; depends on data ordering, file size, engine, predicates |
| Vector retrieval | Dense, sparse, hybrid, reranked; HNSW, IVF, PQ | Semantic + keyword retrieval, combined ranking, scale | Tune recall / latency / cost; measure retrieval quality; apply metadata filters and access trimming |
| Vector + graph | Vector DB for similarity; graph DB for traversal | Relevant content plus connected entities | Use both only when traversal adds material value; sync and identity mapping add complexity |
| Feature store | Offline + online store + registry + transformation pipelines | Consistent features across training and serving | Validate point-in-time joins, freshness, online latency, backfills, ownership, training-serving skew |
| Governance architecture | Identity / access, catalog, lineage, quality, classification, audit, privacy, cost | Discoverable, controlled, explainable, operable data | One catalog does not enforce access in every engine; validate each access path |
| Ownership boundary | Cloud-native vs Databricks / Snowflake vs open source vs third party | Who operates, secures, upgrades and supports each component | A SaaS platform on a cloud is not a cloud-native service; map shared responsibility |

Official sources cited by the reference: AWS Lake Formation developer guide; AWS SageMaker lakehouse architecture; "Choosing an AWS analytics service"; Azure Databricks lakehouse reference architectures (https://learn.microsoft.com/en-us/azure/databricks/lakehouse-architecture/reference); Microsoft Fabric Data Factory overview; Azure AI/ML architecture guide; Purview + Data Factory integration.
