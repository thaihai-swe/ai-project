# ADR 0008: Use Server-Sent Events (SSE) Over WebSockets for Chat Streaming

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Frontend Lead  
**Consulted:** Full-Stack Team  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
The Grounded Conversation Canvas requires streaming responses in real time: emitting query analysis signals, candidate retrieval counts, conflict alerts, token deltas (TTFT $< 1.2$s), verified citation bounding boxes, and final trust badges.

We evaluated two transport protocols for delivering real-time streaming updates:
1. **WebSockets (`ws://`, `wss://`)**: Full-duplex persistent bidirectional socket connection.
2. **Server-Sent Events (SSE, `text/event-stream`)**: Standard HTTP unidirectional streaming protocol with named event multiplexing.

## 2. Decision
We will use **Server-Sent Events (SSE)** over standard HTTPS/HTTP2 for all interactive chat streaming and long-running job progress notifications.

### Rationale:
* **Natural Unidirectional Request/Response Fit**: Chat interactions are inherently asymmetric: the client sends a single payload (the query and selected document IDs), and the server streams multiple downstream packets (tokens, citations, telemetry). A full-duplex socket is unnecessary.
* **Corporate Proxy & Firewall Traversal**: Enterprise corporate firewalls, egress proxies, and API gateways frequently block or drop long-lived WebSocket connections (`101 Switching Protocols`). SSE operates over standard HTTPS (`port 443`), traversing standard corporate proxies without custom firewall exceptions.
* **Built-In Native Reconnection & Event Typing**: The W3C SSE standard natively supports typed event frames (`event: token`, `event: citation`, `event: trust_badge`) and automatic client reconnection with `Last-Event-ID`.
* **Standard HTTP Authentication & Headers**: SSE requests support standard HTTP headers (`Authorization: Bearer <token>`, `X-Request-ID`), allowing them to pass through standard API authentication and rate-limiting middleware without custom handshake protocols.

## 3. Consequences

### Positive:
* Seamless traversal of enterprise reverse proxies, load balancers, and corporate firewalls.
* Native event-type routing in the Next.js frontend using `@microsoft/fetch-event-source`.
* Clean integration with FastAPI's `StreamingResponse` and async generators.

### Negative / Trade-offs:
* Unidirectional only: mid-flight cancellations from the client require a separate asynchronous cancellation endpoint (`POST /sessions/{id}/turns/{turn_id}/cancel`).
