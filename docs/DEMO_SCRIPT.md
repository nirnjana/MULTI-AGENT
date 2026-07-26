# Explanatory Video Script

Target duration: 8-10 minutes. Record in landscape at 1080p if possible. Keep the browser zoom around 90-100% and increase the terminal font enough to remain readable.

## Before recording

1. Open a terminal in the project folder.
2. Activate the environment and start the application:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   python -m uvicorn app.main:app --reload
   ```

3. Confirm that `http://127.0.0.1:8000/api/health` returns a healthy response.
4. Open these tabs in advance:
   - `http://127.0.0.1:8000/`
   - `http://127.0.0.1:8000/dashboard`
   - `http://127.0.0.1:8000/docs`
   - `README.md` or `docs/ARCHITECTURE.md`
5. Prepare a unique customer email for registration.
6. If demonstrating administrator upload, register or sign in with the email configured by `ADMIN_EMAIL`. The default local administrator email is `admin@novacart.local`.
7. Do not display API keys, passwords, JWT tokens, `.env` contents, or other secrets during the recording.

## Recording script

### 0:00-0:40 - Introduction

On screen: Show the project title in the README or report cover.

Say:

> Hello. This project is a Multi-Agent AI Customer Support Assistant developed for the fictional company NovaCart. The system handles customer questions across billing, technical support, products, complaints, shipping, and general policies. Its main purpose is to route each question to the correct specialist, retrieve trusted company information, return a grounded answer with sources, remember the conversation, and escalate cases that need human support.

### 0:40-1:35 - Problem and objectives

On screen: Scroll through the README introduction and included-features list.

Say:

> A basic chatbot treats every question in the same way and may invent company-specific information. This project addresses that problem by separating responsibilities into five specialist agents: Billing, Technical, Product, Complaint, and FAQ. A central router can select more than one agent for a mixed request. Retrieval-Augmented Generation, or RAG, limits answers to information found in the company knowledge base.

> The key objectives are accurate intent routing, trustworthy retrieval, secure user accounts, conversation memory, human escalation, measurable evaluation, and a deployable web interface.

### 1:35-2:35 - Architecture

On screen: Show the architecture diagram in `README.md` or `docs/ARCHITECTURE.md`.

Say:

> The browser sends a message to the FastAPI backend. The multi-label router examines the request and selects up to three specialist agents. The retrieval layer divides the company documents into overlapping chunks, generates BGE Small embeddings, normalizes them, and stores them in a FAISS index. The most relevant passages are returned with their filenames.

> When an OpenAI-compatible API key is configured, the LLM response aggregator combines the agent instructions, retrieved evidence, and recent conversation history. Without a provider key, the project remains fully usable in local grounded-response mode. SQLite stores users, messages, feedback, analytics, and escalation tickets. Passwords are hashed with bcrypt, and authenticated endpoints use expiring JWT access tokens.

### 2:35-3:15 - Interface and authentication

On screen: Open the chat page, select sign up, register a new customer, and sign in.

Say:

> This is the responsive customer chat interface. I will create a customer account and sign in. The server validates the input, hashes the password using bcrypt, and returns a signed JWT token. Plaintext passwords are never stored. Authentication enables saved sessions, feedback, summaries, and analytics.

Do not speak or show the password. Pause briefly after the signed-in user appears.

### 3:15-4:05 - Billing question and RAG evidence

On screen: Send this message:

`When will my approved refund reach my bank?`

Say after the response appears:

> The router selected the Billing agent. The response is grounded in the refund policy from the knowledge base. The interface displays the source filename and relevance score, so the answer is traceable rather than an unsupported generated claim. The session identifier also allows the conversation to continue and be retrieved later.

Point to the selected agent and `refund-policy.md` citation.

### 4:05-4:55 - Multi-agent routing

On screen: Send this mixed request:

`I paid, but Premium is still locked and the login screen shows an error.`

Say:

> This request contains payment, product-access, and technical-login issues. The router therefore selects multiple relevant specialists: Billing, Technical, and Product. The system retrieves passages from the billing FAQ, product guide, and technical support guide, then produces one combined customer-facing response. This demonstrates that the project is a multi-agent system rather than a single-label chatbot.

### 4:55-5:35 - Complaint and escalation

On screen: Send:

`I am very unhappy and want to speak to a human manager.`

Say:

> Negative sentiment and the explicit request for a human activate Complaint routing. The system does not pretend that it resolved an unsupported business action. Instead, it creates a human-support escalation ticket and returns the ticket identifier. This is an important safety boundary.

### 5:35-6:15 - Feedback, memory, and analytics

On screen: Rate one of the answers, then open `/dashboard`.

Say:

> Customers can rate an answer, and the rating is stored for satisfaction reporting. The analytics dashboard displays registered users, conversations, total messages, open escalation tickets, satisfaction, and agent usage. Conversation history and feedback allow the system to be evaluated and improved instead of operating as an unmeasured demo.

If useful, return to the chat and point out saved sessions or the conversation-summary feature.

### 6:15-6:55 - Knowledge-base administration

On screen: While signed in as the configured administrator, show the Knowledge Base section of the dashboard. Point to the five existing files. Optionally upload a small `.md`, `.txt`, or `.pdf` policy prepared for the demonstration.

Say:

> An administrator can list, upload, and delete supported knowledge documents. Uploaded PDF, Markdown, and text files are validated, saved with a safe filename, and immediately re-indexed without restarting the server. The supplied knowledge base covers billing, refunds, technical support, products, and shipping.

If administrator access is not prepared, show the `knowledge_base` folder instead and omit the live upload.

### 6:55-7:35 - REST API

On screen: Open `/docs` and expand the health and chat endpoints.

Say:

> FastAPI automatically exposes interactive OpenAPI documentation. The backend includes authentication, chat, session history, summaries, feedback, analytics, health, and administrator knowledge-management endpoints. Pydantic models validate request lengths and types. The health endpoint reports the retrieval backend, document count, and whether external LLM generation is configured.

### 7:35-8:25 - Tests and measured evaluation

On screen: In a terminal, run:

```powershell
python -m pytest -q
python scripts\evaluate.py
```

Say:

> The automated test suite covers routing, mixed-agent selection, retrieval, authentication, API health, chat responses, and input validation. All 12 tests pass. The labelled evaluation dataset contains 10 representative customer questions. The verified results are 100 percent routing accuracy, with 10 out of 10 cases correct, and 100 percent retrieval recall at three, with 9 out of 9 applicable source documents found.

Pause long enough for the final results to be readable.

### 8:25-9:10 - Security, limitations, and deployment

On screen: Show the relevant README boundaries, `.env.example`, `Dockerfile`, and `render.yaml`. Do not open a real `.env` file.

Say:

> Security controls include bcrypt password hashing, expiring JWT tokens, input validation, restricted upload formats and sizes, safe filenames, and instructions never to request passwords, one-time passwords, recovery codes, CVVs, or full card numbers. Answers include retrieved sources, and unsupported requests are escalated.

> The project is packaged for Docker Compose and includes a Render deployment blueprint. SQLite is suitable for this single-instance capstone, while PostgreSQL would be preferable for multi-instance production. Live LLM generation and public cloud hosting require the student's own provider credentials.

### 9:10-9:35 - Conclusion

On screen: Return to the report cover, README, or chat interface.

Say:

> In conclusion, this project delivers a complete multi-agent customer-support platform with specialist routing, RAG using BGE embeddings and FAISS, optional LLM aggregation, source-grounded answers, secure authentication, persistent conversations, analytics, human escalation, automated tests, and deployment configuration. The measured evaluation confirms that the implemented routing and retrieval objectives are achieved. Thank you.

## Short version if the limit is five minutes

Keep these sections: introduction, architecture, authentication, one multi-agent query, one escalation query, dashboard, test results, and conclusion. Omit the live administrator upload and detailed API walkthrough.

## Recording checklist

- [ ] Browser notifications and unrelated tabs are closed.
- [ ] No passwords, tokens, API keys, emails belonging to real people, or `.env` values are visible.
- [ ] Microphone audio is clear and screen text is readable.
- [ ] The chat demonstrates a sourced response, multi-agent routing, and escalation.
- [ ] The analytics dashboard is shown.
- [ ] The terminal clearly shows `12 passed`.
- [ ] The terminal clearly shows 100% routing accuracy and 100% retrieval recall@3.
- [ ] The final recording includes the project title and conclusion.
- [ ] The exported video plays correctly from beginning to end.
- [ ] The video filename follows the institution's required naming convention.
