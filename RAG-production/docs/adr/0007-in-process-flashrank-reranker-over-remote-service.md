# ADR 0007: In-Process FlashRank Cross-Encoder Over Remote Reranker Microservices

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Backend Lead  
**Consulted:** Infrastructure Team  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
After candidate chunks are retrieved via hybrid search (HyPE + dense vector + sparse BM25), reciprocal rank fusion produces an initial candidate pool of 20–50 chunks. To maximize context precision, these chunks must be scored by a cross-encoder reranking model that evaluates deep, full-token cross-attention between query and passage.

We evaluated three deployment approaches for cross-encoder reranking:
1. **Commercial Cloud APIs**: Cohere Rerank v3 API.
2. **Dedicated Heavy Model Microservice**: Hosting `BAAI/bge-reranker-large` on a separate GPU server via Triton or FastAPI.
3. **In-Process ONNX Runtime via FlashRank**: Running quantized `BAAI/bge-reranker-base` or `ms-marco-MiniLM-L-12-v2` directly in the FastAPI process memory.

## 2. Decision
We will use **FlashRank** running in-process via ONNX Runtime with quantized `bge-reranker-base` as the default reranking engine, with configurable fallback to Cohere Rerank v3 for cloud-permissive enterprise environments.

### Rationale:
* **Ultra-Low Latency ($< 45$ms)**: Cross-encoder scoring occurs within the local process memory using highly optimized C++ ONNX Runtime CPU/GPU instructions. It eliminates external HTTP round-trips to third-party endpoints.
* **Zero External Network Dependencies & Cost**: Commercial reranking APIs charge per thousand search units and introduce a single point of network failure. FlashRank is 100% open source, free to run, and functions in air-gapped offline environments.
* **Lightweight Footprint**: Unlike heavy PyTorch cross-encoder models that consume 4GB+ of GPU VRAM, FlashRank's quantized ONNX models require $< 150$MB of RAM, making it feasible to run directly inside the standard API container.

## 3. Consequences

### Positive:
* Deterministic, sub-45ms reranking latency on commodity CPUs without requiring dedicated GPUs.
* Fully functional in air-gapped, on-premise, and privacy-sensitive customer deployments.
* Drastically improves Context Precision ($\ge 0.92$) by re-ordering chunks based on deep semantic interaction.

### Negative / Trade-offs:
* Top-k reranking candidate pool should be capped at 30–50 chunks to prevent CPU thread saturation.
