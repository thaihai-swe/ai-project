1. Architecture Foundations
RAG vs Long-Context LLM vs Fine-Tuning
Functional and Nonfunctional Requirements
High-Level Design (HLD) and Low-Level Design (LLD)
Offline vs Online Pipelines
Microservices vs Modular Monolith
Synchronous vs Asynchronous Processing
Scalability, Availability, Reliability
Latency, Throughput, SLO, SLA, Error Budget
Multi-Tenancy and Data Isolation


2. Data Sources and Ingestion
PDF, DOCX, HTML, Markdown, CSV, JSON
SharePoint, OneDrive, Confluence, Google Drive, S3
ETL, ELT, Incremental Ingestion
Batch vs Streaming Ingestion
CDC (Change Data Capture)
Document Versioning and Deletion Propagation
Data Lineage, Provenance, Freshness
Idempotency, Retry, Dead-Letter Queue
Databricks Auto Loader and Lakeflow Concepts


3. Document Parsing and Preparation
Text Extraction, OCR, Layout Parsing
Tables, Images, Figures, Multimodal Documents
Document Cleaning and Normalization
Fixed-Size, Recursive, Semantic Chunking
Structure-Aware Chunking
Chunk Size and Overlap
Parent-Child and Hierarchical Chunking
Metadata Extraction and Enrichment
PII Detection and Redaction
Document Quality Validation


4. Embedding Models
Dense Embeddings and Sparse Representations
Embedding Dimensions
Cosine Similarity, Dot Product, Euclidean Distance
Embedding Model Selection
Multilingual Embeddings
Domain-Specific Embeddings
Embedding Normalization
Batch Embedding and Caching
Embedding Versioning and Reindexing
Query-Document Embedding Compatibility


5. Vector Databases and Indexes
Vector Index Lifecycle
Approximate Nearest Neighbor (ANN)
HNSW, IVF, PQ Concepts
Exact KNN vs Approximate KNN
Index Build, Update, Delete
Metadata and ACL Filtering
Index Freshness and Synchronization
Top-K, Similarity Thresholds
Index Recall and Search Latency
Mosaic AI Vector Search


6. Retrieval Strategies
Naive RAG
Keyword Search, BM25
Dense Vector Retrieval
Hybrid Search
Reciprocal Rank Fusion (RRF)
Metadata Pre-Filtering vs Post-Filtering
Query Rewriting and Expansion
Multi-Query and Query Decomposition
Parent-Child Retrieval
Reranking and Cross-Encoders
Contextual Compression
Adaptive and Iterative Retrieval


7. Prompt Engineering and Context
System, Developer, User, Tool Roles
Prompt Templates and Versioning
Context Injection and Grounding
Tokenization and Context Windows
Token Budget Allocation
Conversation History and Memory
Context Packing, Deduplication, Truncation
Citation Construction and Verification
Structured Outputs and JSON Schema
Abstention and Uncertainty Handling
Prompt Injection Defenses


8. LLMs and Model Serving
Transformer and Attention Fundamentals
Model Selection and Model Evaluation
Open-Weight vs Hosted Models
Temperature, Top-P, Max Output Tokens
Model Serving Endpoints
Streaming Responses
Rate Limits, Batching, Concurrency
Timeouts, Retries, Fallback Models
Quantization and Inference Optimization
Model Routing and Caching


9. Agents and Orchestration
Deterministic Workflows vs Agents
Tool Calling and Function Calling
Agent Planning and Execution
LangChain and LangGraph Concepts
Model Context Protocol (MCP)
Tool Schemas and Validation
Human-in-the-Loop Approval
State Machines and Workflow State
Agent Memory and Checkpointing
Multi-Agent Architectures
Agent Bricks Concepts
Loop Limits and Tool Safety


10. Security and Access Control
Authentication, Authorization, SSO, OAuth/OIDC
RBAC, ABAC, Row/Document-Level ACLs
Least Privilege and Tenant Isolation
Unity Catalog Governance
Secrets Management and Key Rotation
Encryption in Transit and at Rest
Prompt Injection and Data Exfiltration
PII, Confidentiality, Data Residency
Audit Logging and Retention
Tool Execution Boundaries
Threat Modeling and Red-Team Testing


11. Evaluation and Testing
Golden Dataset and Ground Truth
Precision@K, Recall@K, MRR, NDCG
Retrieval Relevance and Coverage
Faithfulness, Groundedness, Correctness
Citation Accuracy and Abstention
LLM-as-a-Judge and Human Review
Offline vs Online Evaluation
A/B Testing and Regression Testing
Adversarial and Security Tests
Evaluation Dataset Versioning
MLflow Tracing and Evaluation


12. Observability and Operations
Distributed Tracing and Trace IDs
Structured Logs and Metrics
Token Usage and Cost Monitoring
P50, P95, P99 Latency
Error Rates and Failure Classification
Data and Index Freshness Monitoring
Alerting and Incident Response
Feedback Collection
Production Drift and Quality Regression
Dashboards and SLO Monitoring


13. Deployment and Infrastructure
REST APIs and FastAPI
Containers and Docker
CI/CD Pipelines
Infrastructure as Code
Development, Staging, Production Environments
Blue-Green and Canary Releases
Autoscaling and Load Testing
Queues, Background Jobs, Caching
Disaster Recovery and Rollback
Databricks Apps, Jobs, Model Serving


14. Performance and Cost Engineering
Token Cost and Context Optimization
Caching: Embeddings, Retrieval, Responses
Batch vs Real-Time Processing
Concurrency and Backpressure
Latency Budgets per Pipeline Stage
Reranker Cost and Candidate Counts
Retrieval Quality vs Latency Trade-offs
Capacity Planning and Load Testing
Cost per Successful Answer
Budget Guardrails and Quotas


15. Databricks Platform Integration
Databricks Workspace and Compute
Delta Lake and Delta Tables
Unity Catalog and Volumes
Spark SQL and PySpark
Lakeflow Pipelines and Jobs
Mosaic AI Vector Search
Foundation Model APIs and Model Serving
MLflow Tracking, Tracing, Evaluation
Databricks Apps
Secrets and Service Principals
Deployment Bundles and CI/CD
Databricks Free Edition Limitations


16. Enterprise Architecture Documentation
Architecture Decision Records (ADR)
C4 Context, Container, Component Diagrams
Sequence Diagrams and Data Flow Diagrams
API Contracts and Error Models
Data Classification and Retention Policies
Threat Model and Trust Boundaries
Evaluation Plan and Acceptance Criteria
Runbooks and Incident Procedures
Capacity and Cost Estimates
Operational Ownership and Change Management
