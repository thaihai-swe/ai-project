# Enterprise Grounded Knowledge Base & RAG Platform
# SYSTEM ARCHITECTURE DOCUMENT (SAD)

**Document Version:** 1.0.0  
**Target Product:** Enterprise Grounded Knowledge Base & Intelligence Workspace ("Enterprise NotebookLM Pro")  
**Compliance Standard:** ISO/IEC/IEEE 42010 Architecture Description Standard  
**Companion Documents:**
- `ENTERPRISE_RAG_PRD.md` (Product Requirements Document v7.0.0)
- `TECHNICAL_ARCHITECTURE.md` (Technical Stack, Protocols & Data Contracts)
- `SYSTEM_DESIGN.md` (Low-Level Module Design, Class Schemas & Sequence Diagrams)

---

## 1. Architectural Vision, Constraints & Core Tenets

The Enterprise Grounded Knowledge Base is architected to solve the fundamental liability of LLMs in mission-critical corporate environments: **unreliable synthesis, parametric hallucinations, phantom citations, and silent data leakage**.

### 1.1 Core Architectural Tenets
1. **Mathematical Grounding Over Completion**: The system favors precision over recall. If source context is absent or contradictory, the architecture enforces formal containment checks rather than allowing probabilistic confabulation.
2. **Deterministic Lineage (Auditability First)**: Every claim displayed to a user must be cryptographically and structurally linked back to the exact source artifact, page, and verbatim byte offsets (`char_start`, `char_end`).
3. **Defense-in-Depth Isolation**: Untrusted content (user queries, third-party web scrapes, and external vendor PDFs) passes through structural containment and sanitization barriers before reaching vector indexes or LLM contexts.
4. **Decoupled Asynchronous Compute**: Heavy parsing, OCR, PII sanitization, HyPE prompt precomputing, and Ragas benchmark evaluations execute out-of-band via distributed task queues, preserving sub-second API latencies on the interactive path.
5. **Deployment Sovereignty**: The architecture is fully portable across multi-tenant cloud environments (AWS, GCP, Azure), customer-dedicated VPCs, and air-gapped on-premise enclaves with zero external API dependencies.

---

## 2. C4 Architectural Model

### 2.1 Level 1: System Context Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                       EXTERNAL BOUNDARY                                         │
│                                                                                                 │
│  ┌─────────────────────────┐       ┌─────────────────────────┐       ┌────────────────────────┐ │
│  │ Enterprise Knowledge    │       │ Workspace Team Admin    │       │ Compliance & Risk      │ │
│  │ Worker (Analyst, Legal) │       │ (Manager, Team Lead)    │       │ Officer (Auditor)      │ │
│  └────────────┬────────────┘       └────────────┬────────────┘       └───────────┬────────────┘ │
│               │                                 │                                │              │
│               │ HTTPS / WSS                     │ HTTPS                          │ HTTPS        │
│               ▼                                 ▼                                ▼              │
│  ┌───────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                 ENTERPRISE GROUNDED KNOWLEDGE BASE ("NotebookLM Pro")                     │  │
│  │                                                                                           │  │
│  │  • 3-Column Grounded Interaction Canvas                                                   │  │
│  │  • Split-Screen PDF Deep Inspector (Bounding Box Highlighting)                            │  │
│  │  • Zero-Hallucination Agentic RAG Engine (HyPE + CRAG + NLI Gate)                         │  │
│  │  • Layout-Aware Ingestion, PII Redaction & Document Deduplication                         │  │
│  │  • Automated Continuous Benchmarking Suite (Ragas Evaluation Engine)                      │  │
│  └──────────────────────────────────────────────┬────────────────────────────────────────────┘  │
│                                                 │                                               │
│                         ┌───────────────────────┼───────────────────────┐                       │
│                         │ HTTPS (REST/gRPC)     │ HTTPS (Strict TLS)    │ HTTPS (Sandboxed)     │
│                         ▼                       ▼                       ▼                       │
│               ┌───────────────────┐   ┌───────────────────┐   ┌───────────────────┐             │
│               │ Foundational LLM  │   │ Object Storage /  │   │ External Web /    │             │
│               │ Providers         │   │ Customer S3       │   │ Target URLs       │             │
│               │ • OpenAI GPT-4o   │   │ • Source Binaries │   │ (SSRF-Protected   │             │
│               │ • Claude 3.5      │   │ • PDF Snapshots   │   │  Ingestion)       │             │
│               │ • Local Ollama    │   │ • Ragas Testsets  │   │                   │             │
│               └───────────────────┘   └───────────────────┘   └───────────────────┘             │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 2.2 Level 2: Container Diagram (Logical Subsystems)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ PRESENTATION TIER                                                                               │
│  ┌───────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ Next.js 14 Web Application (App Router, React 18/19, TypeScript 5.4, TailwindCSS)        │  │
│  │  • Sources Drawer (Selective Document Scoping & Status Badges)                            │  │
│  │  • Grounded Conversation Canvas (SSE Stream Consumer, Trust Badges, Discrepancy Alerts)   │  │
│  │  • Split-Screen PDF Deep Inspector (pdfjs-dist Canvas Overlay with Dynamic Bounding Boxes)│  │
│  │  • Studio Knowledge Launchers (7 Deliverables & Persistent Rich-Text Notes Scratchpad)    │  │
│  └─────────────────────────────────────────────┬─────────────────────────────────────────────┘  │
└────────────────────────────────────────────────┼────────────────────────────────────────────────┘
                                                 │ HTTPS / WSS / SSE (TLS 1.3)
┌────────────────────────────────────────────────▼────────────────────────────────────────────────┐
│ REVERSE PROXY & INGRESS GATEWAY                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ Nginx / Traefik Gateway (TLS Termination, Rate Limiting, CORS, Gzip/Brotli, Request ID)   │  │
│  └─────────────────────────────────────────────┬─────────────────────────────────────────────┘  │
└────────────────────────────────────────────────┼────────────────────────────────────────────────┘
                                                 │ Internal Network (HTTP/1.1)
┌────────────────────────────────────────────────▼────────────────────────────────────────────────┐
│ APPLICATION RUNTIME TIER                                                                        │
│                                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ FastAPI Core API Service (Modular Asynchronous Monolith, Python 3.11+, Uvicorn/uvloop)   │  │
│  │  • Authentication & Workspace Scoping Middleware (Bearer tokens, RBAC context)            │  │
│  │  • Document Ingestion Router (File staging, MIME validation, SHA256 deduplication)        │  │
│  │  • Grounded Chat & Streaming Router (SSE Token-by-Token Generator, Heartbeats)            │  │
│  │  • Agentic Retrieval Orchestrator (Query Intelligence, Tri-Factor Search, RRF Reranking)  │  │
│  │  • Corrective RAG (CRAG) & NLI Entailment Controller                                      │  │
│  │  • Studio Knowledge Generator & Notes Sync Router                                         │  │
│  │  • Administrative Settings & Continuous Evaluation Dashboards                             │  │
│  └──────────────────────────────┬─────────────────────────────┬──────────────────────────────┘  │
│                                 │                             │                                 │
│         Database Calls (Async)  │                             │ Enqueue Heavy Jobs              │
│                                 ▼                             ▼                                 │
│  ┌────────────────────────────────────────────────┐  ┌────────────────────────────────────────┐ │
│  │ Redis 7.2 Message Broker & In-Memory Store     │  │ Celery Worker Pool (Distributed Daemon)│ │
│  │  • Task Queues (ingestion, eval, embeddings)   │◄─┤  • PyMuPDF Layout & OCR Extraction     │ │
│  │  • Token-Bucket Rate Limiting State            │  │  • Presidio PII Detection & Redaction  │ │
│  │  • Ephemeral LLM Prompt & Embedding Cache      │  │  • Adaptive 5-Strategy Chunking Engine │ │
│  │  • Real-Time Job Progress Pub/Sub              │  │  • Situational Contextual Enrichment   │ │
│  └────────────────────────────────────────────────┘  │  • HyPE Question Embedding Precomputer │ │
│                                                      │  • Ragas Synthetic Testset Generator   │ │
│                                                      │  • CI/CD Automated Regression Runner   │ │
│                                                      └───────────────────┬────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┼──────────────────────┘
                                                                           │
┌──────────────────────────────────────────────────────────────────────────┼──────────────────────┐
│ PERSISTENCE & DATA STORAGE TIER                                          │                      │
│                                                                          │                      │
│  ┌────────────────────────────────────────────────┐  ┌───────────────────▼────────────────────┐ │
│  │ PostgreSQL 16+ Relational Database             │  │ Weaviate 1.25+ Vector Database         │ │
│  │  • 26 Relational Tables                        │  │  • HNSW Vector Index (Cosine Distance) │ │
│  │  • JSONB Provenance, RAG Triad & Claim Spans   │  │  • Inverted BM25 Sparse Index          │ │
│  │  • Strict Foreign Key Cascades & Audit Logs    │  │  • HyPE Precomputed Question Vectors   │ │
│  │  • PgBouncer Connection Pool Manager           │  │  • Collection Multi-Tenancy Scoping    │ │
│  └────────────────────────────────────────────────┘  └────────────────────────────────────────┘ │
│                                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ S3-Compatible Object Store (MinIO / AWS S3 / Azure Blob)                                  │  │
│  │  • Raw source binaries (PDFs, DOCX, XLSX) & HTML web snapshots                            │  │
│  │  • Cryptographic deletion tombstone logs (GDPR Article 17)                                │  │
│  └───────────────────────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Network Topology & Ingress/Egress Security Architecture

```
Internet / Corporate Intranet
      │
      ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│ PERIMETER FIREWALL & EDGE SECURITY (WAF)                                                         │
│  • DDoS Mitigation & IP Reputation Filtering                                                     │
│  • TLS 1.3 Termination with HSTS (Strict-Transport-Security: max-age=63072000)                  │
│  • SSL Cipher Suites: ECDHE-ECDSA-AES256-GCM-SHA384, ECDHE-RSA-AES256-GCM-SHA384                │
└────────────────────────────────┬─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│ DMZ / INGRESS SUBNET (Public Facing)                                                             │
│                                                                                                  │
│  ┌────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ Reverse Proxy / Load Balancer (Nginx / Cloud ALB)                                          │  │
│  │  • Route /api/* ──> FastAPI ASGI Cluster                                                   │  │
│  │  • Route /*     ──> Next.js Static & SSR Cluster                                           │  │
│  │  • HTTP Request Size Limits (Max 50MB for file uploads; Max 1MB for API JSON payloads)     │  │
│  │  • Security Headers: CSP, X-Frame-Options: SAMEORIGIN, X-Content-Type-Options: nosniff     │  │
│  └─────────────────────────────┬──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┼─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼ (VPC Peering / Private Subnet Security Groups)
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│ APPLICATION & DATA SUBNET (Private, Non-Routable: 10.0.1.0/24)                                   │
│                                                                                                  │
│  ┌───────────────────────┐   ┌───────────────────────┐   ┌────────────────────────────────────┐  │
│  │ FastAPI App Nodes     │   │ Celery Workers        │   │ SSRF Egress Sandbox Engine         │  │
│  │ (Port 8000)           │   │ (Concurrency: 8x CPU) │   │ (Isolated Container / iptables)    │  │
│  └───────────┬───────────┘   └───────────┬───────────┘   └─────────────────┬──────────────────┘  │
│              │                           │                                 │                     │
│              ▼                           ▼                                 ▼                     │
│  ┌───────────────────────┐   ┌───────────────────────┐   ┌────────────────────────────────────┐  │
│  │ PostgreSQL 16 Cluster │   │ Weaviate Vector Store │   │ External Web Target (Validated IP) │  │
│  │ (Port 5432 - Private) │   │ (Port 8080 - Private) │   │ (HTTPS Only, Max 3 Hops, 50MB Cap) │  │
│  └───────────────────────┘   └───────────────────────┘   └────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.1 Strict SSRF (Server-Side Request Forgery) Defense Engine
When scraping external URLs, the ingestion engine passes the target through a multi-stage validation sandbox:
1. **URL Scheme Enforcement**: Strictly accepts `http://` or `https://` schemes. Any URI containing `file://`, `gopher://`, `ftp://`, or `ldap://` is rejected immediately.
2. **DNS Resolution & Private IP Blacklisting**:
   - The engine performs an initial DNS resolution (`socket.getaddrinfo`) to acquire the destination IPv4/IPv6 address.
   - The resolved IP is evaluated against non-routable, loopback, link-local, and cloud metadata CIDR ranges:
     - `127.0.0.0/8` (Loopback)
     - `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` (RFC 1918 Private Networks)
     - `169.254.169.254/32` (AWS/GCP/Azure Instance Metadata Endpoint)
     - `::1/128`, `fc00::/7`, `fe80::/10` (IPv6 Local/Loopback)
3. **DNS Pinning (Anti-Rebinding)**:
   - To defeat DNS Rebinding attacks (where a hostname resolves to a public IP on check, but a private IP on fetch), the HTTP request is executed against the **pinned, validated IP address directly**, passing the original hostname exclusively in the `Host` header and SNI extension.
4. **Redirect Containment**:
   - Automated HTTP redirects (`follow_redirects=True`) are strictly disabled in the HTTP client.
   - Redirect responses (301, 302, 307, 308) are intercepted manually, capping total hops at **3**. Each destination `Location` header runs through the full validation and DNS re-resolution sequence before fetching.
5. **Payload Clamping & Timeout Budgets**:
   - Ingestion connection timeout: 5.0s; read timeout: 15.0s.
   - Streamed chunk reader terminates the socket if response size exceeds 50 MB.

---

## 4. Trust Boundaries & Security Architecture

```
   [ UNTRUSTED ZONE ]                       [ INTERNAL TRUST ZONE ]
                                  
  User Input Prompts       ───(1)───►  Three-Layer Prompt Injection Firewall
                                            │ (Passes regex, fuzzy, & LLM classifier)
                                            ▼
  External Web / PDFs      ───(2)───►  Presidio PII Redaction & Sanitization Engine
                                            │ (Scans & tokens: [REDACTED-SSN])
                                            ▼
  Sanitized Chunks         ───(3)───►  Tenant-Isolated Storage (Postgres & Weaviate)
                                            │
                                            ▼
  Context Assembly Gate    ───(4)───►  Lost-in-Middle Token-Budgeted Prompt
                                            │
                                            ▼
  LLM Generation           ───(5)───►  Atomic Decomposition & NLI Entailment Gate
                                            │ (Verified Entailed Claims Only)
                                            ▼
  Interactive Client       ◄──(6)───  Grounded SSE Stream with Exact Citation Spans
```

### 4.1 Boundary 1: Three-Layer Prompt Injection Defense
User queries pass through a triple-layered perimeter firewall:
* **Layer 1 (Deterministic Regex)**: 49 compiled regex patterns across 8 threat vectors (SQLi, NoSQLi, command injection, delimiter escapes `<|im_start|>`, jailbreaks, DAN personas, and base64 obfuscation). Evaluated in $<1$ ms.
* **Layer 2 (Semantic Fuzzy Distance)**: The query is embedded and compared via cosine similarity against a cached vector corpus of known adversarial jailbreaks (`injection_corpus_embeddings.json`). Similarity $> 0.70$ triggers immediate rejection.
* **Layer 3 (LLM Risk Classifier Judge)**: Borderline queries are evaluated by an isolated classifier LLM prompting for binary risk categorization (`SAFE` vs `INJECTION`).
* **Fail-Closed Policy**: If any security dependency fails or times out, the system executes the configured `safety_fail_mode` (`closed` by default for enterprise installations).

### 4.2 Boundary 2: Presidio PII Auto-Redaction & Masking
* Prior to structural chunking and vector embedding, extracted text is analyzed by the **Microsoft Presidio Analyzer** utilizing custom enterprise regex recognizers and the `en_core_web_sm` spaCy NER pipeline.
* Detected entities (SSN, credit cards, emails, driver's licenses, and internal employee IDs) are replaced with deterministic placeholder tokens (`[REDACTED-SSN]`, `[REDACTED-EMAIL]`).
* Chunk embeddings and sparse BM25 tokens are generated **exclusively from the redacted text**, ensuring personal identifiers are never committed to disk, vector indexes, or prompt caches.
* An auditable record of the redaction event is persisted in `pii_detections`.

### 4.3 Boundary 3: Multi-Tenancy & Workspace Cryptographic Isolation
* The system enforces strict two-tiered isolation: `workspace_id` (organization tenant boundary) and `collection_id` (knowledge repository boundary).
* **Database Isolation**: Every query in SQLAlchemy binds the tenant filter (`WHERE workspace_id = :ws_id AND collection_id = :col_id`).
* **Weaviate Multi-Tenancy**: Weaviate collections leverage native multi-tenancy partitions keyed on `collection_id`, ensuring physical index separation in memory and on disk. Vector similarity calculations are incapable of traversing collection partitions.

### 4.4 Boundary 4: Data Sovereignty & GDPR Article 17 Erasure
* Hard deletion cascades are structurally enforced at the database level (`ON DELETE CASCADE`).
* Deleting a document or workspace triggers an automated transaction:
  1. Relational records purged across all 26 tables.
  2. Weaviate vectors erased via `delete_by_document(document_id)`.
  3. Source files and snapshots purged from Object Storage.
  4. Cryptographic tombstone receipt generated and signed in `lifecycle_events`.

---

## 5. Deployment Topologies

The system provides three standard deployment topologies tailored to different operational environments:

### 5.1 Topology 1: Single-Node Development (Docker Compose)
* **Target**: Local developer machines, CI/CD runners, and evaluation staging.
* **Architecture**: A single unified `docker-compose.yml` orchestrating:
  - `web`: Next.js 14 frontend container (`port 3000`).
  - `api`: FastAPI backend container (`port 8000`).
  - `worker`: Celery worker container (ingestion & evaluation).
  - `db`: PostgreSQL 16 container (`port 5432`) with persistent volume.
  - `vector`: Weaviate 1.25 standalone container (`port 8080`) with persistent volume.
  - `cache`: Redis 7.2 container (`port 6379`).

### 5.2 Topology 2: Enterprise Cloud Production (Kubernetes / Dedicated VPC)
* **Target**: Enterprise production supporting 500+ concurrent analysts.
* **Architecture**:
  - **Ingress**: Managed Cloud Application Load Balancer with AWS WAF / Cloudflare Magic Transit.
  - **Frontend**: Scaled Next.js containers (min 2, max 10 via HPA) on private subnets.
  - **API Tier**: Scaled FastAPI ASGI pods (min 3, max 20 via HPA on CPU/Request queue depth).
  - **Worker Tier**: Dedicated Celery worker pods partitioned into queues:
    - `ingestion_queue`: High-memory pods for PDF parsing, OCR, and Presidio NLP.
    - `embedding_queue`: GPU/CPU pods for chunk contextualization and HyPE precomputing.
    - `evaluation_queue`: Asynchronous pods for continuous Ragas evaluation benchmarks.
  - **Persistence**: Managed PostgreSQL (AWS Aurora Multi-AZ / Azure Flexible Server) with PgBouncer connection pooling.
  - **Vector DB**: Distributed Weaviate cluster (3-node minimum) with Raft consensus and replication factor 2.
  - **Storage**: AWS S3 / Azure Blob Storage with customer-managed encryption keys (CMEK / KMS).

### 5.3 Topology 3: Air-Gapped Sovereign On-Premise Enclave
* **Target**: Defense, banking, and government installations prohibiting external cloud network access.
* **Architecture**:
  - 100% private, disconnected network environment.
  - LLM Inference served locally via **vLLM** or **Ollama** running **Llama 3.1 70B Instruct** across on-premise NVIDIA A100/H100 GPUs.
  - Embeddings generated locally via `BAAI/bge-m3` and cross-encoder reranking via `BAAI/bge-reranker-large` (ONNX Runtime).
  - OCR processed via local Tesseract C++ engine.
  - Presidio running local spaCy statistical models (`en_core_web_sm`).
  - Zero telemetry or network calls egress the physical boundary.

---

## 6. High Availability, Scalability & Disaster Recovery (DR)

### 6.1 Recovery Objectives (SLA Metrics)
* **Recovery Point Objective (RPO)**: $< 5$ minutes. Enforced via PostgreSQL continuous WAL archiving and incremental S3 backups.
* **Recovery Time Objective (RTO)**: $< 15$ minutes. Automated failover orchestrated via Kubernetes StatefulSets and Aurora Multi-AZ replica promotion.

### 6.2 Component Resiliency Matrix

| Component | Failure Mode | Redundancy Strategy | Automatic Recovery Action |
| :--- | :--- | :--- | :--- |
| **API Container** | Pod crash / OOM | Kubernetes ReplicaSet (3+ pods) | Kubelet automatically restarts container; load balancer routes traffic to surviving healthy pods. |
| **Celery Worker** | Task timeout / Out-of-memory | Redis ACK timeout & Celery worker watchdog | Task marked as failed; unacknowledged task re-enqueued; worker process respawned by Celery supervisor. |
| **PostgreSQL** | Primary node hardware failure | Aurora Multi-AZ / Streaming Replication | Standby replica promoted to primary in $<30$s; PgBouncer redirects pool connections automatically. |
| **Weaviate** | Single node offline | 3-node distributed cluster (RF=2) | Surviving nodes serve hybrid reads; missing shards replicated from peer nodes upon recovery. |
| **Redis Broker** | Node termination | Redis Sentinel or Managed Redis Cluster | Sentinel executes leader election; API and workers reconnect within $<5$s. |

### 6.3 Backup & Snapshot Policy
1. **Relational Database**: Hourly incremental WAL backups; daily full logical snapshots with 30-day retention.
2. **Weaviate Vector DB**: Automated daily Weaviate snapshot export via native backup API to S3 object storage bucket (`weaviate-backups/`).
3. **Object Storage**: S3 cross-region replication (CRR) enabled with object versioning to protect against accidental corruption or ransomware.

---
*(End of System Architecture Document — SAD v1.0.0)*
