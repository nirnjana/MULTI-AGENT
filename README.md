# Multi-Agent AI Customer Support

A full capstone implementation for NovaCart. The application authenticates customers, routes questions to one or more specialist agents, searches a PDF/text company knowledge base with BGE semantic embeddings and FAISS, optionally uses an LLM response aggregator, cites sources, remembers conversations, creates escalation tickets, collects feedback, and reports analytics.

## Included

- FastAPI REST API and interactive Swagger documentation
- Billing, technical, product, complaint, and FAQ agents
- Explainable multi-label router that can invoke several agents
- BAAI/bge-small-en-v1.5 semantic embeddings and FAISS vector search
- Markdown, text, and PDF ingestion with overlapping chunks
- Optional OpenAI or OpenAI-compatible LLM generation
- Bcrypt password hashing and expiring JWT authentication
- SQLite users, conversation memory, feedback, analytics, and escalation tickets
- Responsive browser chat interface
- Customer ratings, analytics dashboard, and administrator document upload
- Browser voice input, sentiment-aware routing, and conversation summaries
- Health endpoint and automated tests
- Docker Compose and Render deployment configuration

For a marker-friendly map of every deliverable, see `docs/SUBMISSION_INVENTORY.md`.

The application works without an API key. In local mode it returns the most relevant knowledge-base passages. With an LLM enabled, it converts those passages into a concise support answer.

## Architecture

```text
Browser chat
    |
FastAPI /api/chat
    |
Multi-agent router --> Billing / Technical / Product / Complaint / FAQ
    |                                      |
BGE + FAISS RAG <---------- PDF / Markdown / text company policies
    |
Optional LLM response aggregator
    |
SQLite users/history/feedback/tickets + sourced response
```

## Quick start on Windows

Python 3.11 or newer is required.

```powershell
cd "C:\projectsgit\multi agent"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Alternatively, run:

```powershell
.\run.ps1
```

Open these pages:

- Chat interface: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

## Optional LLM configuration

Copy `.env.example` to `.env`, or set environment variables before starting the server. Environment files are intentionally excluded from Git.

```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-4.1-mini"
python -m uvicorn app.main:app --reload
```

For an OpenAI-compatible local or hosted provider, also set `OPENAI_BASE_URL` and use the corresponding model name. Never commit a real key.

## Example API request

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/chat `
  -ContentType application/json `
  -Body '{"message":"I paid but Premium is still locked"}'
```

The response includes all selected agents, answer, source documents, session ID, escalation status, optional ticket ID, and timestamp.

## Run tests

```powershell
python -m pytest -q
```

## Accounts and administration

Register through the browser or `POST /api/auth/register`. The email configured as `ADMIN_EMAIL` becomes an administrator when registered. The default local admin email is `admin@novacart.local`; set a different value before deployment. Administrators can upload PDF, Markdown, and text documents from the analytics dashboard. Uploaded documents are immediately re-indexed.

## Customize the fictional company

Edit or add UTF-8 Markdown/text files or PDFs under `knowledge_base/`. Documents are divided into overlapping chunks and indexed on startup. Update `COMPANY_NAME` to change the company name used in LLM prompts.

## Evaluation

```powershell
python scripts/evaluate.py
python scripts/evaluate_api.py --base-url http://127.0.0.1:8000
```

The verified semantic evaluation currently reports:

- Routing accuracy: 100% (10/10)
- Retrieval recall@3: 100% (9/9 applicable cases)
- Mean API response time: 138.2 ms
- P95 API response time: 301.3 ms

See `docs/EVALUATION_RESULTS.md` for per-query evidence.

## Main API endpoints

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/register` | Create a customer account |
| `POST /api/auth/login` | Obtain a JWT access token |
| `GET /api/auth/me` | Read the authenticated profile |
| `POST /api/chat` | Route, retrieve, aggregate, persist, and respond |
| `GET /api/sessions/{id}` | Read conversation history |
| `GET /api/my-sessions` | List the customer’s saved sessions |
| `POST /api/feedback` | Record satisfaction feedback |
| `GET /api/analytics` | Return dashboard metrics |
| `GET/POST/DELETE /api/admin/knowledge` | Manage indexed documents |
| `GET /api/health` | Report LLM, retrieval, and document status |

## Important design boundaries

- The router is intentionally transparent, multi-label, and directly evaluated. LLM classification can be added when a larger labelled dataset is available.
- Semantic retrieval uses BGE embeddings and an in-memory FAISS cosine index. A managed vector database may be preferable at enterprise scale.
- SQLite is appropriate for a single-instance capstone deployment. Use PostgreSQL for a multi-instance production deployment.
- The system does not execute refunds, change accounts, or collect credentials. Such actions require authenticated business APIs and authorization controls.
- LLM output should remain advisory until evaluation, monitoring, prompt-injection defenses, and human handoff are implemented.

## Suggested demonstration

Try these questions:

1. `When will my refund arrive?`
2. `I paid, but Premium is still locked.`
3. `How long does standard delivery take?`
4. `The application shows an error when I log in.`
5. `I am very unhappy and want to speak to a human.`
