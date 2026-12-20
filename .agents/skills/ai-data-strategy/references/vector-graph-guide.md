# Vector Database, Vector Search and Graph Guide

Source diagrams: `docs/training/session6 - Data Strategy, Engineering & Governance/3.2.VectorDB.png`, `3.3.VectorSearch.png`, `3.4.VectorDB_GraphDb_Integration.png`, `3.5.VectorDB_Comparision.png`.

## 1. Vector database reference architecture

Pipeline: data sources -> ingestion and preprocessing -> embedding generation -> vector database -> query processing -> vector search engine -> results.

- **Sources**: documents (PDF, DOCX, TXT, HTML), images, audio / video, databases (SQL, NoSQL), web and APIs, cloud storage (S3, ADLS, GCS).
- **Ingestion and preprocessing**: data ingestion (batch / streaming); chunking (fixed, semantic, recursive); text extraction (OCR, parsing); metadata enrichment (source, date, tags); filtering and cleaning (PII, duplicates).
- **Embedding generation**: embedding models (e.g. OpenAI, BGE, Cohere, E5, Gemini / Vertex AI embeddings); output dense vectors plus metadata (ID, source, tags, timestamp).
- **Vector database**: vector storage (high-dimensional vectors + metadata), indexing engine (ANN index), metadata store (filters, attributes). Examples: Pinecone, Weaviate, Milvus, Qdrant, pgvector, Azure AI Search, OpenSearch.
- **Query processing**: user query -> query embedding with the **same model as the data** -> search parameters (top-k, filters).
- **Search engine**: similarity search (ANN) with cosine similarity (A.B / (|A||B|)), dot product (A.B) or Euclidean distance (|A-B|2); ANN algorithms HNSW, IVF, PQ.
- **Results**: top-k ranked by similarity, retrieved text + metadata, optional re-ranking, returned to the application (API / SDK).
- **Key capabilities**: high-dimensional storage with metadata, ANN search at scale, metadata filtering, upserts and deletes, horizontal scaling, replication and fault tolerance.
- **Operations**: monitoring (latency, QPS, recall), index management (build, optimize, rebuild), scaling storage and compute, backup and point-in-time restore, data lifecycle (TTL, archival, delete), cost management.
- **Governance and security**: access control (RBAC, API keys, VPC), encryption in transit and at rest, audit and logging of queries and changes, data privacy (PII handling), compliance (SOC 2, ISO 27001, GDPR), multi-tenancy isolation.

## 2. ANN index algorithms

| Algorithm | How | Strength | Use |
|---|---|---|---|
| HNSW (Hierarchical Navigable Small World) | Graph-based navigation | High recall, low latency | General-purpose default |
| IVF (Inverted File Index) | Partitions vectors into clusters; searches relevant clusters | Fast on very large datasets | Large corpora, tunable nprobe |
| PQ (Product Quantization) | Compresses vectors into codes | Less memory, faster search, some recall loss | Memory-bound scale; often IVF-PQ |

Tune recall vs latency vs cost on the real corpus; measure recall@k against exact search on a sample.

## 3. Search types (query time)

1. **Dense (semantic)** - compare embeddings by cosine, dot product or Euclidean. Use: semantic search, RAG, recommendations.
2. **Sparse (keyword)** - inverted index, BM25 (score = IDF x TF-norm) or TF-IDF. Use: exact terms, IDs, codes, names, regulatory references.
3. **Hybrid (dense + sparse)** - fuse scores with weighted sum or Reciprocal Rank Fusion (RRF). Use: enterprise search and RAG (best of both). Default choice for enterprise documents.
4. **Reranked (two-stage)** - stage 1 retrieves top-k (e.g. 100) via ANN or hybrid; stage 2 reranks to best n (e.g. 10) with a cross-encoder (e.g. BGE-reranker) or an LLM reranker. Use: high-precision search, QA, RAG.

Cross-cutting: security (IAM, encryption, network), access control at row / column / document level (permission trimming via metadata filters), catalog and lineage of sources and indexes, monitoring (queries, latency, recall), data quality (freshness, drift, validation), cost (index size, QPS).

## 4. Design decisions to record for a RAG / semantic use case

- Chunking: strategy (fixed, recursive, semantic, layout-aware for PDFs / tables), size and overlap, parent-child or late chunking where needed.
- Embedding model: name, dimension, language coverage, hosting (API vs self-hosted), data residency, cost per 1M tokens, version pinning.
- Re-embedding policy: what happens when the model changes (dual index, backfill time, cut-over).
- Metadata schema: source, owner, document date, version, ACL / tenant, sensitivity class, language. Filters must enforce the user's access at query time.
- Index: algorithm and parameters; namespace / collection per tenant or per sensitivity class.
- Search type: hybrid by default for enterprise text; add reranking when precision matters.
- Freshness: incremental ingestion on change (CDC or event), deletes propagated (right to erasure).
- PII: redact or exclude before embedding; embeddings of PII are still personal data.
- Quality: golden question set, recall@k, MRR / nDCG, groundedness and citation accuracy downstream.
- Lineage: chunk -> source document -> version, so answers can cite and be withdrawn.

## 5. Vector DB comparison (course reference: multi-agent RAG platform on GKE)

| Feature | Qdrant | Milvus | Weaviate | Pinecone |
|---|---|---|---|---|
| Open source | Yes | Yes | Yes | No |
| Managed cloud | Yes | Yes | Yes | Yes |
| Self-host on Kubernetes | Easy | Complex | Moderate | No |
| Performance | 5/5 | 5/5 | 4/5 | 5/5 |
| Scalability | 4/5 | 5/5 | 4/5 | 4/5 |
| Hybrid search (BM25 + vector) | 5/5 (native) | 4/5 | 5/5 (strong) | 4/5 |
| Metadata filtering | 5/5 | 4/5 | 5/5 | 5/5 |
| Operational complexity | Low | High | Medium | Very low |
| Cost control | 5/5 (best) | 3.5/5 | 4/5 | 2.5/5 (higher) |
| Best for | Enterprise RAG, multi-agent, cost-effective | Massive scale (billions of vectors) | Knowledge graph + RAG, rich relationships | Fast MVP, fully managed |

When to choose which:
- **Qdrant** - best balance of performance, cost and features; easy to self-host on GKE / EKS / AKS; excellent for enterprise RAG and multi-agent.
- **Milvus** - massive scale (billions of vectors), highly distributed and GPU-accelerated; higher operational complexity.
- **Weaviate** - knowledge graphs and relationships; built-in modules (BM25, rerank, vectorize); good hybrid search.
- **Pinecone** - fully managed, zero infra; fastest to start and easiest to scale; cost increases with scale.
- **Cloud-native / in-platform options** (often right when the estate is already there and scale is moderate): pgvector (Postgres / AlloyDB / Cloud SQL / Azure Database for PostgreSQL / Aurora), Azure AI Search, OpenSearch vector engine, Bedrock Knowledge Bases, Vertex AI Vector Search, Databricks Vector Search, Snowflake Cortex Search. Fewer moving parts, inherited IAM and private networking; check hybrid search, filtering and scale limits.

Reference platform (GKE): sources -> document loader -> text splitter -> embedding model (Gemini / Vertex AI embeddings) -> one vector DB -> LangGraph multi-agent layer (supervisor, retrieval, SQL, graph / knowledge, tool agents) -> Gemini -> response synthesizer -> API gateway (FastAPI) -> users. Supporting: GKE, Cloud SQL / BigQuery, Redis cache, Cloud Storage, Cloud Monitoring and Logging, Secret Manager. Deployment: load balancer / ingress -> FastAPI gateway, LangGraph agents, background workers -> vector DB, Cloud SQL, Redis, Cloud Storage.

## 6. Vector DB and graph DB together

| | Vector DB | Graph DB |
|---|---|---|
| Stores | High-dimensional embeddings | Nodes and relationships (edges) |
| Optimized for | Similarity search | Relationship traversal |
| Understands | Meaning (what it is about) | Relationships (how it is connected) |
| Best for | Semantic search, similar content, unstructured data | Connection analysis, fraud detection, recommendations, network and dependency analysis |
| Example data | Documents, chat, images, code | People and orgs, transactions, knowledge, dependencies |
| Services | see section 5 | Neptune, Cosmos DB Gremlin, Spanner Graph, Neo4j, JanusGraph, TigerGraph |

**Use both when**: you need semantic understanding and relationship context together; content is about connected entities (customers, products, events); the question is "find similar things AND show how they are related"; you need better accuracy, less hallucination and more explainability.

Worked example - intelligent enterprise research assistant: "Find similar customer complaints about refund issues and show related customers, products and resolutions."
1. Semantic search in the vector DB returns similar complaints.
2. Graph traversal from those complaints finds the same customers, similar products, past resolutions, agents who handled similar cases, related complaints.
3. Combined output: top similar complaints, related customers and products, the resolution that worked, agents who resolved similar issues, patterns.

Takeaway: the vector DB finds what is similar; the graph DB shows how it is connected. Costs: entity identity mapping between the two stores, sync on change, two query paths to secure and monitor. Add the graph only when traversal adds measurable value.
