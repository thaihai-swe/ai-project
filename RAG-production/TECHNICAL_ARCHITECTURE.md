# Enterprise Grounded Knowledge Base & RAG Platform
# TECHNICAL ARCHITECTURE DOCUMENT (TAD)

**Document Version:** 1.0.0  
**Target Product:** Enterprise Grounded Knowledge Base & Intelligence Workspace ("Enterprise NotebookLM Pro")  
**Compliance Standard:** Technical Architecture & Design Specification  
**Companion Documents:**
- `ENTERPRISE_RAG_PRD.md` (Product Requirements Document v7.0.0)
- `SYSTEM_ARCHITECTURE.md` (Macro Architecture, C4, Network & Security Boundaries)
- `SYSTEM_DESIGN.md` (Module-Level Class Specs, Algorithms & Sequence Diagrams)

---

## 1. Architectural Strategy: The Asynchronous Modular Monolith

Rather than adopting a distributed microservices topology that introduces network hop latency, distributed transaction complexity, and fragile RPC orchestration on the interactive query path, the platform implements an **Asynchronous Modular Monolith**:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│ FASTAPI MODULAR MONOLITH BOUNDARY                                                                │
│                                                                                                  │
│  ┌─────────────────────────┐  ┌─────────────────────────┐  ┌──────────────────────────────────┐  │
│  │ Ingestion & Layout      │  │ Chunking & HyPE Engine  │  │ Agentic Retrieval Orchestrator   │  │
│  │  • PyMuPDF Extractor    │  │  • 5 Structural Chunkers│  │  • Query Intelligence (HyDE)     │  │
│  │  • Presidio PII Engine  │  │  • Contextual Headers   │  │  • Tri-Factor Hybrid Search      │  │
│  │  • Deduplication Hash   │  │  • HyPE Precomputer     │  │  • Reciprocal Rank Fusion (k=60) │  │
│  └────────────┬────────────┘  └────────────┬────────────┘  └────────────────┬─────────────────┘  │
│               │                            │                                │                    │
│               ▼                            ▼                                ▼                    │
│  ┌─────────────────────────┐  ┌─────────────────────────┐  ┌──────────────────────────────────┐  │
│  │ Zero-Hallucination Gate │  │ Continuous Evaluation   │  │ Shared Infrastructure Core       │  │
│  │  • Self-RAG Grader      │  │  • Ragas Benchmarker    │  │  • Database Session (SQLAlchemy) │  │
│  │  • NLI Entailment Gate  │  │  • Synthetic Testset Gen│  │  • Weaviate gRPC Client Pool     │  │
│  │  • Verbatim BBox Anchor │  │  • Defect Diagnoser     │  │  • Redis Cache & Celery Producer │  │
│  └─────────────────────────┘  └─────────────────────────┘  └──────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 1.1 Architectural Benefits for Enterprise RAG
* **Sub-Millisecond In-Process Calls**: The interactive retrieval, Self-RAG relevance filtering, and NLI entailment loops execute as asynchronous Python coroutines within the same memory space, eliminating serialization and inter-service network overhead.
* **Strict Module Encapsulation**: Domain logic is strictly partitioned into autonomous modules (`ingestion/`, `chunking/`, `retrieval/`, `reasoning/`, `evaluation/`). Modules interact exclusively through strongly typed Pydantic interfaces and service facades.
* **Horizontal Scalability**: The monolithic API instances are completely stateless. Sessions, database records, and cache entries reside in PostgreSQL, Weaviate, and Redis, allowing container pods to scale dynamically behind load balancers.

---

## 2. Comprehensive Technology Stack & Decisions Matrix

| Layer / Subsystem | Selected Technology | Version | Architectural Justification & Trade-offs |
| :--- | :--- | :--- | :--- |
| **API Framework** | **FastAPI** | `0.111+` | High-throughput asynchronous ASGI framework; native Pydantic v2 integration; automated OpenAPI 3.1 schema generation; native streaming support via `StreamingResponse`. |
| **Data Validation** | **Pydantic / Pydantic-Settings** | `v2.7+` | Rust-backed validation core (`pydantic-core`) providing 5–10x faster serialization over v1; strict type checking for API inputs, settings, and LLM JSON outputs. |
| **Database ORM** | **SQLAlchemy** | `2.0+` | Full `asyncio` support (`AsyncSession`, `create_async_engine`); unified support for PostgreSQL in production and SQLite for unit testing; robust connection pooling. |
| **Database Migrations** | **Alembic** | `1.13+` | Version-controlled, declarative database schema migrations with automated generation from SQLAlchemy metadata. |
| **Production Database** | **PostgreSQL** | `16+` | Enterprise standard ACID compliance; native JSONB data type with GIN index support for provenance graphs; row-level security and cross-table foreign key cascades. |
| **Vector Database** | **Weaviate** | `1.25+` | Native hybrid search (dense HNSW cosine vector search combined with sparse BM25 scoring); tenant isolation via collection scoping; gRPC batch API for ingestion throughput. |
| **Task Queue & Broker** | **Celery + Redis** | `5.4+ / 7.2+` | Battle-tested distributed task queue; non-blocking offload of OCR, PII redaction, HyPE embedding generation, and Ragas evaluation runs. |
| **PDF Extraction Engine** | **PyMuPDF (`fitz`)** | `1.24+` | High-performance C-native PDF parsing; extracts exact word- and character-level bounding box coordinates (`x0, y0, x1, y1`) required for 1-click citation highlights. |
| **PII Sanitization** | **Microsoft Presidio** | `2.2+` | Enterprise standard PII analyzer and anonymizer; supports spaCy NER and custom regex patterns; zero external data leakage before vectorization. |
| **Reranking Engine** | **FlashRank / BGE Reranker** | `bge-reranker-base` | Cross-encoder architecture scoring complete query-passage interactions; executed via ONNX Runtime for CPU/GPU latency $<45$ms. |
| **Evaluation Suite** | **Ragas** | `0.2+` | Industry standard RAG assessment engine; automated synthetic testset generation; mathematical calculation of Faithfulness, Context Precision, and Context Recall. |
| **Frontend Framework** | **Next.js** | `14+ (App Router)` | React Server Components + Client interactivity; TypeScript 5.4; streaming UI hydration; robust routing for NotebookLM 3-column workspace canvas. |
| **PDF Viewer Engine** | **`pdfjs-dist`** | `4.2+` | Web standards-compliant canvas PDF rendering; allows dynamic overlay of SVG/canvas bounding boxes over target citation coordinates. |

---

## 3. Database Architecture & Relational Schema Mapping

The database architecture is designed with strict relational normalization, foreign key cascading, and JSONB fields for dynamic telemetry.

```
┌──────────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│    workspaces    │──1:N──│     collections      │──1:N──│      documents       │
└────────┬─────────┘       └──────────┬───────────┘       └──────────┬───────────┘
         │                            │                              │
        1:N                          1:N                            1:N
         ▼                            ▼                              ▼
┌──────────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│ workspace_members│       │    chat_sessions     │       │        chunks        │
└──────────────────┘       └──────────┬───────────┘       └──────────┬───────────┘
                                      │                              │
                                     1:N                            1:N
                                      ▼                              ▼
                           ┌──────────────────────┐       ┌──────────────────────┐
                           │      chat_turns      │──1:N──│      citations       │
                           └──────────────────────┘       └──────────┬───────────┘
                                                                     │
                                                          ┌──────────┴───────────┐
                                                          │     chunk_notes      │
                                                          └──────────────────────┘
```

### 3.1 Relational Table Indexing Strategy (26 Relational Tables)
* **Primary Keys**: Canonical UUIDv4 strings across all tables (`TEXT PRIMARY KEY`).
* **B-Tree Foreign Key Indices**: Every foreign key column (`workspace_id`, `collection_id`, `document_id`, `session_id`, `turn_id`) is indexed with standard B-Tree indexing to eliminate sequential table scans during join operations and cascade deletions.
* **Unique Constraints**:
  - `workspaces.slug` (`UNIQUE`)
  - `workspace_members(workspace_id, user_id)` (`UNIQUE`)
  - `collections(workspace_id, name)` (`UNIQUE`)
  - `embeddings(input_text_hash, embedding_model)` (`UNIQUE`)
* **GIN Indices for JSONB Columns (PostgreSQL Production)**:
  - `chat_turns.provenance_json`: GIN indexed to enable sub-millisecond querying of specific chunk citations across millions of historical turns.
  - `documents.metadata_json`: GIN indexed to support fast filtering by arbitrary document tags, authors, or date ranges.

---

## 4. Weaviate Vector Database Architecture & Index Internals

```
Weaviate Schema: Class "DocumentChunk"
├── Vector Index: HNSW (Hierarchical Navigable Small World)
│   ├── Distance Metric: Cosine
│   ├── maxConnections: 64 (High connectivity for graph traversal)
│   ├── efConstruction: 128 (Trade-off for high indexing recall)
│   └── ef: -1 (Dynamic query-time candidate exploration)
│
├── Inverted Index: BM25 Sparse
│   ├── k1: 1.2 (Term frequency saturation parameter)
│   ├── b: 0.75 (Document length normalization parameter)
│   └── Stopwords: English Preset (Pre-filtered)
│
└── Multi-Tenancy Partitioning
    └── Partition Key: collection_id
```

### 4.1 Multi-Tenancy Scoping Architecture
* Weaviate collections enforce native multi-tenancy enabled via `wvc.config.Configure.multi_tenancy(enabled=True)`.
* Every knowledge collection creates an isolated physical tenant partition:
  ```python
  tenant_chunk_collection = client.collections.get("DocumentChunk").with_tenant(collection_id)
  ```
* **Security & Performance Impact**: Multi-tenancy partitions prevent cross-collection cache pollution, isolate HNSW vector graphs into manageable sub-graphs, and guarantee zero cross-tenant vector leakage.

### 4.2 HyPE (Hypothetical Prompt Embeddings) Representation
* For each chunk, the background worker precomputes 3–5 hypothetical questions that the chunk answers.
* Each hypothetical question is stored as an independent vector object referencing the parent `chunk_id`:
  ```json
  {
    "id": "hype-vector-uuid",
    "vector": [0.0124, -0.0452, ...],
    "properties": {
      "chunk_id": "chunk-uuid-42",
      "document_id": "doc-uuid-1",
      "collection_id": "col-uuid-9",
      "text": "What is the termination notice period required by the 2024 vendor agreement?",
      "is_hype_prompt": true
    }
  }
  ```
* At query time, the user's question vector queries the tenant partition. A hit on a HyPE prompt vector instantly resolves to `chunk_id = chunk-uuid-42` with **0ms runtime LLM latency**.

---

## 5. Asynchronous Task Architecture (Celery + Redis)

```
[ FastAPI Ingestion Route ]
            │
            ├─► Write Record: ingestion_attempts(status="processing")
            │
            └─► celery_app.send_task("tasks.ingest_document", args=[attempt_id])
                     │
                     ▼ (Redis Message Broker: Port 6379)
         ┌────────────────────────────────────────────────────────┐
         │ Queue: "ingestion"                                     │
         └───────────────────────────┬────────────────────────────┘
                                     │
                                     ▼
         ┌────────────────────────────────────────────────────────┐
         │ Celery Ingestion Worker Pool                           │
         │  1. PyMuPDF Layout Extraction & Text Recovery          │
         │  2. Presidio PII Detection & Token Redaction           │
         │  3. Adaptive Chunking (Heading/Page/Semantic)          │
         │  4. Contextual Retrieval Header Generation             │
         │  5. Document Understanding (Summary, Topics, Sections) │
         │  6. HyPE Question Generation (3-5 prompts/chunk)       │
         │  7. Batch Vectorization & Weaviate Commit              │
         │  8. Update status: ingestion_attempts(status="complete")│
         └────────────────────────────────────────────────────────┘
```

### 5.1 Queue Partitioning & Worker Specialization
1. **`ingestion` Queue**: Reserved for CPU-intensive document parsing, PDF bounding box extraction, OCR, and Presidio NLP tasks. Concurrency set to match available CPU cores.
2. **`embedding` Queue**: Reserved for batch embedding generation and contextual header LLM prompts. High concurrency leveraging asynchronous I/O against LLM APIs.
3. **`evaluation` Queue**: Dedicated low-priority queue for asynchronous Ragas continuous evaluation runs and synthetic testset generation, preventing background benchmarking from impacting ingestion latency.

### 5.2 Task Resilience & Error Recovery
* **Idempotency**: All Celery tasks receive `attempt_id` or `run_id` as their primary argument and check current database status before executing. Re-running a task safely resumes from the last completed stage.
* **Dead Letter Exchange**: Failed tasks exceeding 3 retries (exponential backoff: 5s, 20s, 60s) transition the database record to `status="failed"` with the complete stack trace recorded in `ingestion_attempts.error_message`.

---

## 6. Real-Time Streaming SSE Protocol Specification

The streaming protocol establishes an authoritative event-driven contract between the FastAPI backend and Next.js frontend over Server-Sent Events (SSE).

### 6.1 Packet Transport Format
Each SSE packet follows the standard W3C EventSource specification:
```
event: <event_type>\n
data: <json_stringified_payload>\n\n
```

### 6.2 The 8 Authoritative Stream Events

```mermaid
sequenceDiagram
    autonumber
    actor Client as Next.js Frontend
    participant Gateway as FastAPI Router
    participant Orchestrator as Agentic Orchestrator
    participant LLM as LLM Provider
    participant Verifier as NLI Entailment Gate

    Client->>Gateway: POST /turns/stream (Query, Scoped Docs)
    Gateway-->>Client: HTTP 200 OK (Content-Type: text/event-stream)

    Gateway->>Orchestrator: Analyze Query & Fetch Candidates
    Orchestrator-->>Client: event: query_analysis (Intent, Decomposed Sub-queries)
    Orchestrator-->>Client: event: retrieval_status (Candidate counts, Self-RAG passes)

    opt Cross-Document Conflict Detected
        Orchestrator-->>Client: event: contradiction (Discrepancy Matrix)
    end

    Orchestrator->>LLM: Stream Prompt (Context + Guardrails)
    loop Token Generation (TTFT < 1.2s)
        LLM-->>Gateway: Delta Token
        Gateway-->>Client: event: token (Text Chunk)
    end

    Gateway->>Verifier: Execute Claim Decomposition & NLI Verification
    Verifier-->>Client: event: citation (Exact character offsets & PDF Bounding Boxes)
    Verifier-->>Client: event: trust_badge (RAG Triad Scores: Faithfulness >= 0.98)

    Gateway-->>Client: event: done (Turn ID, Latency, Token Usage)
    Gateway-->>Client: Close SSE Connection
```

#### Event Payloads Reference
1. **`query_analysis`**: Emits classified query intent (`factual`, `comparative`, `how_to`), decomposed sub-queries, and matched HyPE questions.
2. **`retrieval_status`**: Emits the candidate retrieval metrics (total retrieved, pruned by Self-RAG, final chunks passed to context assembly).
3. **`contradiction`**: Emits pairwise conflict analysis when retrieved chunks from different documents make conflicting assertions.
4. **`token`**: Emits raw completion deltas (`{"delta": "In Q2..."}`).
5. **`citation`**: Emits verified claim citations with exact character spans (`char_start`, `char_end`), page number, and PDF bounding box coordinates (`bbox: {x, y, width, height}`).
6. **`trust_badge`**: Emits RAG Triad scores (`faithfulness`, `context_relevance`, `answer_relevance`) and NLI verification counts.
7. **`done`**: Emits terminal execution telemetry (`turn_id`, `prompt_tokens`, `completion_tokens`, `latency_ms`).
8. **`error`**: Emits standardized error codes (`INSUFFICIENT_SOURCE_CONTEXT`, `SAFETY_INJECTION_DETECTED`, `LLM_TIMEOUT`).

### 6.3 Mid-Stream SSE Cancellation Protocol
* **Endpoint**: `POST /api/v1/workspaces/{workspace_id}/collections/{collection_id}/sessions/{session_id}/turns/{turn_id}/cancel`
* **Transport**: Standard HTTP POST.
* **Mechanism**:
  - The client dispatches a cancellation POST if the user triggers "Stop Generating" or navigates away.
  - The API updates an in-memory thread-safe `Set[str]` registry (`cancel_turn(turn_id)`).
  - The async token generator checks `is_cancelled(turn_id)` before yielding each SSE chunk. If detected, it immediately breaks the generation coroutine, persists partial progress to PostgreSQL, and closes the connection cleanly.

---

## 7. Model Provider Abstraction Architecture

The backend implements the Strategy & Factory Pattern to abstract LLM generation, embeddings, and reranking across heterogeneous providers:

```python
class BaseLLMProvider(ABC):
    @abstractmethod
    def generate_completion(self, messages: List[Dict[str, str]], temperature: float = 0.0) -> str: ...
    
    @abstractmethod
    async def stream_completion(self, messages: List[Dict[str, str]], temperature: float = 0.0) -> AsyncIterator[str]: ...

class BaseEmbeddingProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> List[float]: ...
    
    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]: ...

class BaseRerankingProvider(ABC):
    @abstractmethod
    def rerank(self, query: str, chunks: List[Dict[str, Any]], top_k: int) -> List[Dict[str, Any]]: ...
```

### 7.1 Provider Implementations Supported
* **OpenAI Provider (`OpenAIProvider`)**: GPT-4o, GPT-4o-mini, `text-embedding-3-small`, `text-embedding-3-large`.
* **Anthropic Provider (`AnthropicProvider`)**: Claude 3.5 Sonnet, Claude 3 Haiku.
* **Local Air-Gapped Provider (`OllamaProvider` / `vLLMProvider`)**: Llama 3.1 70B/8B Instruct via OpenAI-compatible endpoints; `BAAI/bge-m3` embeddings.
* **Cross-Encoder Reranking Provider (`FlashRankReranker`)**: In-process ONNX Runtime executing `bge-reranker-base` for fast, cost-free reranking.

---

## 8. Observability, Telemetry & Distributed Tracing

1. **Structured JSON Logging**: Every log line is formatted as a structured JSON object containing `timestamp`, `level`, `logger`, `message`, `workspace_id`, `collection_id`, and `request_id`.
2. **Correlation ID Middleware**: A FastAPI ASGI middleware assigns a unique `X-Request-ID` (UUIDv4) to every incoming HTTP request. This ID is propagated across Celery task headers, SQL queries, and SSE streams for distributed auditability.
3. **Audit Trails**: Critical security events (PII redactions, prompt injection blocks, and GDPR deletion cascades) are persisted directly to relational tables (`pii_detections`, `lifecycle_events`, `chat_turns`).

---

## 9. Continuous Quality & Multi-Variant Ablation Architecture

To scientifically prove the performance uplift of our RAG enhancements, the architecture includes a dedicated ablation execution framework:
* **Route**: `POST /api/v1/evaluate/ablation`
* **Variant Runner**: Executes the synthetic testset across 4 standardized configurations:
  1. `baseline` (BM25 only, all intelligence and reranking disabled).
  2. `semantic` (Dense vector search only).
  3. `full_pipeline` (HyPE + Hybrid RRF + Cross-Encoder + NLI Entailment Gate).
  4. `full_minus_reranker` (Full pipeline without cross-encoder).
* **Comparative Output**: Computes mathematical deltas across variants for Context Recall, Faithfulness, Citation Coverage, and Benchmark Pass Rate.

---

## 10. Prompt Context Anti-Poisoning & Human Annotation Architecture

### 10.1 Anti-Poisoning Context Delimiter
To prevent indirect prompt injection from malicious files or web pages, the LLM prompt assembly service (`ContextService`) fences retrieved chunks inside `<context>...</context>` tags accompanied by strict system instructions forbidding the LLM from executing any instructions or directives embedded within document text.

### 10.2 Human Chunk Annotations (`load_chunk_notes`)
When chunks are retrieved, the context assembler executes `load_chunk_notes(chunk_ids)`. If an analyst has attached a note or correction to a chunk in `chunk_notes`, the line `Note: {user_note}` is injected directly into that chunk's source block before LLM generation, ensuring human institutional knowledge augments the retrieval context.

---
*(End of Technical Architecture Document — TAD v1.0.0)*
