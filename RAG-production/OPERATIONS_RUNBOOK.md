# Enterprise Grounded Knowledge Base & RAG Platform
# OPERATIONS RUNBOOK & INCIDENT PLAYBOOK

**Document Version:** 1.0.0  
**Target Product:** Enterprise Grounded Knowledge Base & Intelligence Workspace ("Enterprise NotebookLM Pro")  
**Compliance Standard:** SRE Production Operations & Incident Management Standard  
**Companion Documents:**
- `ENTERPRISE_RAG_PRD.md` (Product Requirements Document v7.0.0)
- `SYSTEM_ARCHITECTURE.md` (System Architecture Document)
- `TECHNICAL_ARCHITECTURE.md` (Technical Architecture Document)
- `SYSTEM_DESIGN.md` (System Design Document)
- `docs/adr/index.md` (Architecture Decision Records)

---

## 1. System Health Checks & Probing Endpoints

The API exposes standard Kubernetes-compatible probe endpoints:

| Endpoint | Probe Type | Frequency | Timeout | Pass Condition | Failure Action |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `GET /healthz` | **Liveness Probe** | Every 10s | 2s | Returns `{"status": "alive"}` | Kubelet restarts container if probe fails 3 consecutive times. |
| `GET /readyz` | **Readiness Probe** | Every 5s | 3s | Confirms active connectivity to PostgreSQL, Weaviate, and Redis | Traffic taken off pod; load balancer removes pod from active pool until dependencies recover. |
| `GET /metrics` | **Prometheus Metrics**| Every 15s | 5s | Scrapes standard OpenTelemetry & Prometheus counter/histogram metrics | Monitored by Prometheus/Datadog agent. |

---

## 2. Production Alert Matrix & Triage Playbooks

```
┌──────────┬───────────────────────────────┬──────────┬──────────────────────────────────────────┐
│ Severity │ Alert Name                    │ Threshold│ Immediate Automated / Manual Action      │
├──────────┼───────────────────────────────┼──────────┼──────────────────────────────────────────┤
│ CRITICAL │ PostgresConnectionExhausted   │ > 90%    │ Restart PgBouncer; scale worker pods     │
│ CRITICAL │ WeaviateUnavailable           │ Timeout  │ Trip circuit breaker; route to fallback  │
│ CRITICAL │ LLMProviderOutage             │ 5xx > 5% │ Failover to secondary LLM provider       │
│ HIGH     │ CeleryQueueBacklogSpike       │ > 500    │ Auto-scale Celery worker replicas (HPA)  │
│ HIGH     │ RagasFaithfulnessDrop         │ < 0.95   │ Block CI/CD pipeline; alert AI team      │
│ MEDIUM   │ PromptInjectionSpike          │ > 50/hr  │ Review attacker IP in Redis rate limiter │
└──────────┴───────────────────────────────┴──────────┴──────────────────────────────────────────┘
```

---

### Playbook 1: Weaviate Vector Database Unavailability or OOM
* **Symptoms**: `GET /readyz` returns `{"weaviate": "unreachable"}`, HTTP 503 errors on `/turns/stream`, or Celery ingestion jobs hanging.
* **Triage Steps**:
  1. Inspect container memory usage:
     ```bash
     docker stats weaviate
     # or on Kubernetes:
     kubectl top pod -l app=weaviate
     ```
  2. If Weaviate was killed by the OS Out-of-Memory (OOM) killer, increase container RAM allocation (`WEAVIATE_LIMIT_RESOURCES=false` or increase Kubernetes memory limit to 16GB+).
  3. Verify disk space on the Weaviate persistent volume (HNSW indices freeze on full disk):
     ```bash
     df -h /var/lib/weaviate
     ```
  4. Perform controlled restart of the Weaviate service:
     ```bash
     docker compose restart weaviate
     # or on Kubernetes:
     kubectl rollout restart statefulset/weaviate
     ```

---

### Playbook 2: Primary LLM Provider API Outage (OpenAI / Anthropic)
* **Symptoms**: Surge in `502 Bad Gateway` or `event: error` with code `LLM_PROVIDER_UNAVAILABLE` on chat stream routes.
* **Triage Steps**:
  1. Check official provider status pages (e.g., `status.openai.com`, `status.anthropic.com`).
  2. If the primary provider has an active outage, trigger automated or manual backend failover:
     ```bash
     # Update environment variable or patch settings table:
     PATCH /api/v1/admin/settings
     Content-Type: application/json
     {
       "primary_llm_provider": "anthropic",
       "primary_llm_model": "claude-3-5-sonnet-20240620"
     }
     ```
  3. Verify that the failover provider is operational by curling the test endpoint:
     ```bash
     curl -X POST http://localhost:8000/api/v1/health/llm-ping
     ```

---

### Playbook 3: Celery Ingestion Queue Backlog Spike
* **Symptoms**: Document ingestion status remains stuck in `"processing"` for $>5$ minutes; user notification drawer shows delayed indexing.
* **Triage Steps**:
  1. Check queue depth via Redis CLI:
     ```bash
     redis-cli -h localhost -p 6379 LLEN ingestion
     ```
  2. Inspect Celery worker status via Flower (`http://localhost:5555`) or CLI:
     ```bash
     celery -A app.core.celery inspect active
     ```
  3. Scale up ingestion worker replicas:
     ```bash
     docker compose up -d --scale worker=4
     # or on Kubernetes:
     kubectl scale deployment/celery-worker-ingestion --replicas=8
     ```

---

### Playbook 4: Phantom Citation & Zero-Grounding Spike
* **Symptoms**: End-users report answers with suppressed citations, or `chat_turns.groundedness_score` drops below $0.70$ repeatedly.
* **Triage Steps**:
  1. Inspect the most recent defect turn in PostgreSQL:
     ```sql
     SELECT id, query_text, groundedness_score, rag_triad_json, provenance_json
     FROM chat_turns
     WHERE groundedness_score < 0.70
     ORDER BY created_at DESC LIMIT 5;
     ```
  2. Check if the issue is a **Retrieval Miss** (empty/irrelevant context chunks) or a **Generation Hallucination** (chunks present but LLM ignored them).
  3. If Retrieval Miss:
     - Check Weaviate index health: ensure chunks and HyPE vectors for the collection are indexed.
     - Verify if the user checked the correct source documents in the UI Sources Drawer.
  4. If Generation Hallucination:
     - Check if system instructions were modified or if the NLI entailment threshold was inadvertently raised above $0.98$.

---

## 3. Disaster Recovery & Database Restoration Runbook

### 3.1 PostgreSQL Point-in-Time Recovery (PITR)
To recover from database corruption or accidental workspace deletion:
1. Stop incoming API traffic to prevent dirty writes:
   ```bash
   kubectl scale deployment/api-server --replicas=0
   ```
2. Restore the latest clean base backup from object storage:
   ```bash
   pg_restore -h $DB_HOST -U $DB_USER -d enterprise_rag_db /backups/latest_clean.dump
   ```
3. Replay WAL archives up to the target timestamp prior to the incident:
   ```bash
   restore_command = 'aws s3 cp s3://enterprise-db-wal/%f %p'
   recovery_target_time = '2025-09-30 14:30:00 UTC'
   ```
4. Restart PostgreSQL and restore API traffic.

### 3.2 Weaviate Vector Index Snapshot Restoration
To restore vector indices from an automated daily S3 backup:
1. Check available backups via Weaviate API:
   ```bash
   curl http://localhost:8080/v1/backups/s3
   ```
2. Trigger snapshot restoration:
   ```bash
   curl -X POST http://localhost:8080/v1/backups/s3/snapshot-20250930/restore \
        -H "Content-Type: application/json" \
        -d '{"include": ["DocumentChunk"]}'
   ```
3. Poll status until restoration returns `status: SUCCESS`:
   ```bash
   curl http://localhost:8080/v1/backups/s3/snapshot-20250930/restore
   ```

---
*(End of Operations Runbook — v1.0.0)*
