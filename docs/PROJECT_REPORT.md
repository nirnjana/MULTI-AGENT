# Multi-Agent AI Customer Support Assistant using RAG and LLMs

## Abstract

This project implements a web-based customer-support platform that classifies customer intent, routes each request to one or more specialized agents, retrieves trusted company information with semantic vector search, optionally uses an LLM to aggregate a grounded answer, stores conversation history, collects satisfaction feedback, and escalates unresolved cases to human support.

## Problem statement

Customer-support systems receive questions spanning payments, technical problems, products, complaints, and general policies. A single undifferentiated chatbot can route poorly or invent company-specific facts. This solution separates responsibilities into specialist agents coordinated by a central router and grounds responses in an administratively managed knowledge base.

## Architecture

The browser calls a FastAPI REST service. JWT authentication identifies registered users. The router selects Billing, Technical, Product, Complaint, or FAQ agents. Company Markdown, text, and PDF documents are chunked and embedded with BGE Small English embeddings. FAISS performs cosine-similarity retrieval. Retrieved passages and recent session history are supplied to an optional OpenAI-compatible LLM response aggregator. SQLite stores users, messages, feedback, and escalation tickets. An analytics dashboard summarizes system usage.

## Modules

- Authentication: registration, bcrypt hashing, JWT login, profile lookup.
- Chat: responsive message interface, typing state, suggestions, sources, ratings.
- Routing: deterministic, testable multi-label intent selection.
- Agents: domain-specific responsibilities and safety instructions.
- RAG: PDF/text extraction, overlapping chunks, BGE embeddings, FAISS index, citations.
- Memory: session-based persistent user and assistant messages.
- Escalation: human-support ticket IDs for explicit requests and unsupported questions.
- Administration: analytics plus document upload, indexing, listing, and deletion APIs.
- Evaluation: routing cases, retrieval recall@3, API tests, validation tests, and security tests.

## Security and responsible AI

Passwords are never stored directly. API access tokens expire. Inputs are length-limited. Upload names are sanitized and types/sizes are restricted. The system instructs agents not to request passwords, OTPs, recovery codes, CVVs, or complete card numbers. Answers are grounded in retrieved policies and include source filenames. Unsupported or explicitly escalated requests generate a human ticket instead of a fabricated resolution.

## Testing and evaluation

The automated suite covers routing, multi-agent selection, retrieval, API health, chat responses, validation, registration, login, and authenticated profile access. A separate evaluation dataset measures routing accuracy and retrieval recall at three results. Demonstrations should additionally measure end-to-end latency and manually assess answer groundedness.

## Deployment

The application is packaged with Docker and can run locally through Docker Compose. `render.yaml` provides a cloud deployment blueprint. Secrets are supplied through environment variables and must not be committed. Production use should replace SQLite with PostgreSQL and attach persistent storage for knowledge documents and model cache.

## Limitations and future work

External LLM generation requires provider credentials. Email/WhatsApp delivery, multilingual translation, and third-party ticketing require external services. Production deployment also requires monitoring, rate limiting, data-retention controls, and a formal prompt-injection evaluation.

## Implemented bonus features

Browser voice input is available when the Web Speech API is supported. Negative sentiment adds the Complaint agent to routing. Authenticated users can request an automatic conversation summary. The administrator dashboard supports live document upload and re-indexing.
