# System Architecture

```mermaid
flowchart TD
    U[Customer] --> UI[Responsive web chat]
    UI --> API[FastAPI REST server]
    API --> AUTH[Bcrypt + JWT authentication]
    API --> MEMORY[Conversation memory]
    API --> ROUTER[Multi-label intent router]
    ROUTER --> BILL[Billing agent]
    ROUTER --> TECH[Technical agent]
    ROUTER --> PROD[Product agent]
    ROUTER --> COMP[Complaint agent]
    ROUTER --> FAQ[FAQ agent]
    BILL --> RAG[BGE embedding + FAISS retrieval]
    TECH --> RAG
    PROD --> RAG
    COMP --> RAG
    FAQ --> RAG
    DOCS[PDF / Markdown / text policies] --> INGEST[Extract + overlapping chunks]
    INGEST --> RAG
    RAG --> AGG[LLM or local response aggregator]
    MEMORY --> AGG
    AGG --> SAFE{Resolved?}
    SAFE -->|Yes| RESPONSE[Sourced final response]
    SAFE -->|No / human requested| TICKET[Escalation ticket]
    RESPONSE --> DB[(SQLite)]
    TICKET --> DB
    DB --> DASH[Analytics dashboard]
```

## Request lifecycle

1. Pydantic validates and normalizes the incoming message.
2. An optional JWT identity associates messages with a registered user.
3. The multi-label router selects up to three specialist agents.
4. BGE converts the query into a normalized embedding.
5. FAISS returns the three closest knowledge chunks using inner-product cosine search.
6. If configured, an OpenAI-compatible LLM aggregates the specialist instructions, retrieved passages, and recent history. Otherwise the deterministic local aggregator returns the evidence.
7. Unsupported questions or explicit human requests create a unique escalation ticket.
8. Messages, sources, agent choice, feedback, and tickets are persisted for history and analytics.

