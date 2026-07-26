from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                               Table, TableStyle, PageBreak, KeepTogether)


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output" / "pdf" / "Multi_Agent_AI_Project_Report.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#123D35")
TEAL = colors.HexColor("#0E7C66")
MINT = colors.HexColor("#E7F3EF")
INK = colors.HexColor("#172126")
MUTED = colors.HexColor("#65736F")
LINE = colors.HexColor("#D8E3DF")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                          fontSize=27, leading=32, textColor=NAVY, alignment=TA_CENTER, spaceAfter=10*mm))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=13, leading=19,
                          textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1X", parent=styles["Heading1"], fontName="Helvetica-Bold",
                          fontSize=19, leading=23, textColor=NAVY, spaceBefore=4*mm, spaceAfter=3*mm))
styles.add(ParagraphStyle(name="H2X", parent=styles["Heading2"], fontName="Helvetica-Bold",
                          fontSize=13, leading=17, textColor=TEAL, spaceBefore=3*mm, spaceAfter=2*mm))
styles.add(ParagraphStyle(name="BodyX", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=10, leading=15, textColor=INK, spaceAfter=2.5*mm))
styles.add(ParagraphStyle(name="SmallX", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=8.5, leading=12, textColor=MUTED))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold",
                          fontSize=11, leading=16, textColor=NAVY, leftIndent=4*mm, rightIndent=4*mm,
                          borderColor=TEAL, borderWidth=1, borderPadding=4*mm, backColor=MINT,
                          spaceBefore=3*mm, spaceAfter=4*mm))


def footer(canvas, doc):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(LINE); canvas.line(18*mm, 14*mm, width-18*mm, 14*mm)
    canvas.setFont("Helvetica", 8); canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 9*mm, "NovaCart Multi-Agent AI Customer Support")
    canvas.drawRightString(width-18*mm, 9*mm, f"Page {doc.page}")
    canvas.restoreState()


class Report(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                         topMargin=18*mm, bottomMargin=19*mm, title="Multi-Agent AI Project Report",
                         author="Capstone Project Team")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="report", frames=frame, onPage=footer))


def P(text, style="BodyX"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [P(f"<font color='#0E7C66'>-</font> {item}") for item in items]


def table(rows, widths=None):
    result = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY), ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 8.5), ("LEADING", (0,0), (-1,-1), 12),
        ("GRID", (0,0), (-1,-1), .5, LINE), ("BACKGROUND", (0,1), (-1,-1), colors.white),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F5F8F7")]),
        ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 7),
        ("RIGHTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    return result


story = [Spacer(1, 34*mm), P("MULTI-AGENT AI CUSTOMER SUPPORT ASSISTANT", "CoverTitle"),
         P("Using Retrieval-Augmented Generation, BGE Embeddings, FAISS and Large Language Models", "CoverSub"),
         Spacer(1, 18*mm), P("INDUSTRY-LEVEL CAPSTONE PROJECT", "Callout"), Spacer(1, 25*mm),
         table([["Project", "Implementation"], ["Fictional company", "NovaCart"],
                ["Backend", "Python FastAPI"], ["AI architecture", "Multi-agent orchestration + RAG"],
                ["Status", "Locally implemented and verified"]], [45*mm, 105*mm]),
         Spacer(1, 28*mm), P("Project Report | 2026", "CoverSub"), PageBreak()]

story += [P("Executive Summary", "H1X"),
          P("NovaCart receives customer questions spanning billing, technical support, products, complaints, shipping and general policies. This project implements a secure web support platform that selects one or more specialist agents, retrieves trusted company evidence with semantic vector search, creates a grounded final response, remembers the conversation and escalates unresolved cases."),
          P("The implemented system combines FastAPI, bcrypt/JWT authentication, BAAI bge-small-en-v1.5 embeddings, a FAISS cosine index, optional OpenAI-compatible LLM generation, SQLite persistence, a responsive browser interface and an analytics/administration dashboard.", "BodyX"),
          P("Verified outcome", "H2X"), P("100% routing accuracy, 100% retrieval recall@3, 138.2 ms mean response time and 301.3 ms P95 response time across the project evaluation set.", "Callout"),
          P("Objectives", "H2X")] + bullets(["Understand customer intent and select the correct specialist agents.",
          "Retrieve relevant company policy passages from PDF, Markdown and text documents.",
          "Generate grounded, source-aware responses and avoid unsupported claims.",
          "Maintain secure user accounts, sessions and conversation memory.",
          "Escalate unresolved or explicitly human-directed requests.",
          "Measure agent use, customer satisfaction, routing quality and retrieval quality."])

story += [P("Problem Statement", "H1X"), P("A single general chatbot often treats every customer query in the same way. This produces weak routing, poor domain control and a risk of hallucinating company-specific policies. The proposed multi-agent design separates responsibilities while a central orchestrator coordinates the final response."),
          P("Scope", "H2X"), table([["Included", "Boundary"],
          ["Billing, Technical, Product, Complaint and FAQ agents", "No autonomous financial or account changes"],
          ["Semantic RAG over company documents", "Answers limited to indexed evidence"],
          ["Authentication, history, feedback and analytics", "Single-instance SQLite capstone deployment"],
          ["Human escalation ticket generation", "External help-desk delivery requires provider credentials"]], [80*mm, 75*mm]),
          P("Learning outcomes", "H2X")] + bullets(["Multi-agent systems and orchestration", "Large language model integration", "Retrieval-Augmented Generation", "Embedding models and vector databases", "REST APIs and full-stack development", "Containerized cloud deployment"])

story += [P("System Architecture", "H1X"),
          table([["Layer", "Implementation", "Responsibility"],
          ["Presentation", "HTML, CSS, JavaScript", "Chat, authentication, ratings and dashboard"],
          ["API", "FastAPI + Pydantic", "Validation, routing and REST endpoints"],
          ["Security", "Bcrypt + JWT", "Password hashing and expiring identity tokens"],
          ["Agents", "Five specialist definitions", "Domain instructions and safety boundaries"],
          ["Retrieval", "BGE Small + FAISS", "Semantic search over normalized vectors"],
          ["Generation", "OpenAI-compatible or local", "Aggregate agents, evidence and memory"],
          ["Persistence", "SQLite", "Users, messages, feedback and tickets"],
          ["Deployment", "Docker / Render", "Reproducible runtime and health checks"]], [28*mm, 47*mm, 80*mm]),
          Spacer(1, 6*mm), P("End-to-end workflow", "H2X"),
          P("Customer → Web Chat → FastAPI → Authentication + Memory → Multi-label Router → Specialist Agents → BGE Query Embedding → FAISS Retrieval → Response Aggregator → Sourced Answer or Escalation Ticket", "Callout"),
          P("A mixed request such as <i>I paid but Premium is locked and login shows an error</i> invokes Technical, Billing and Product agents. The retriever returns the billing FAQ and related technical/product passages, after which the aggregator provides one coherent response.")]

story += [P("Functional Modules", "H1X"),
          table([["Module", "Implemented features"],
          ["Authentication", "Register, login, bcrypt hashing, JWT, profile and protected routes"],
          ["Chat", "Messages, suggestions, typing state, sources, session continuity and errors"],
          ["Intent detection", "Transparent multi-label keyword scoring with evaluated categories"],
          ["Agent router", "Selects up to three relevant specialists for mixed questions"],
          ["Specialists", "Billing, Technical, Product, Complaint and FAQ safety prompts"],
          ["Knowledge base", "PDF/Markdown/text upload, extraction, indexing, listing and deletion"],
          ["RAG", "Overlapping chunks, BGE embeddings, normalized FAISS similarity, top-3 retrieval"],
          ["Memory & analytics", "Sessions, messages, agents, sources, timestamps, usage, tickets and satisfaction"]], [39*mm, 116*mm])]

story += [PageBreak(), P("Retrieval-Augmented Generation", "H1X"),
          P("Documents are extracted and divided into passages of up to 180 words with a 30-word overlap. Headings without content are excluded. FastEmbed produces BAAI bge-small-en-v1.5 vectors, which are L2-normalized and inserted into a FAISS IndexFlatIP index. With normalized vectors, inner product represents cosine similarity."),
          P("RAG pipeline", "H2X")] + bullets(["Load PDF, Markdown and UTF-8 text documents.", "Extract text and split it into overlapping chunks.", "Generate normalized semantic embeddings.", "Store embeddings in the FAISS vector index.", "Embed each customer question and retrieve the top three passages.", "Supply passages, agent rules and recent history to the response aggregator.", "Return filenames and relevance scores with the answer."])
story += [P("Knowledge documents", "H2X"), table([["Document", "Coverage"],
          ["billing-faq.md", "Payments, authorizations, Premium activation and invoices"],
          ["refund-policy.md", "Eligibility, inspection, processing time and exclusions"],
          ["technical-support.md", "Login, browser, mobile and account-security guidance"],
          ["product-guide.md", "Premium features, pricing and availability"],
          ["shipping-policy.md", "Delivery time, tracking, address changes and delays"]], [55*mm, 100*mm])]

story += [P("Security and Responsible AI", "H1X"),
          P("The platform is designed as an advisory support system rather than an autonomous business-action system. It cannot issue refunds, change account permissions or collect payment credentials."),
          table([["Control", "Implementation"],
          ["Credential storage", "Bcrypt password hashes; plaintext passwords are never stored"],
          ["Access control", "Signed JWT tokens with expiration and administrator claims"],
          ["Input validation", "Pydantic length/type validation and safe filename handling"],
          ["Upload controls", "PDF/Markdown/text allowlist and 10 MB size limit"],
          ["Grounding", "Retrieved evidence and source filenames accompany responses"],
          ["Sensitive data", "Agents forbid passwords, OTPs, CVVs and full card numbers"],
          ["Failure handling", "Unsupported/human-directed requests generate escalation tickets"]], [48*mm, 107*mm])]

story += [PageBreak(), P("Testing and Evaluation", "H1X"),
          P("The automated suite covers routing, multi-agent selection, retrieval, health, chat validation, registration, login and protected profile access. Live end-to-end testing additionally verified authenticated semantic chat, feedback, history, analytics and ticket creation."),
          table([["Metric", "Measured result", "Acceptance target"],
          ["Automated tests", "12 passed", "All tests pass"],
          ["Routing accuracy", "100.0% (10/10)", ">= 80%"],
          ["Retrieval recall@3", "100.0% (9/9)", ">= 80%"],
          ["Mean response time", "138.2 ms", "< 1 second without external LLM"],
          ["Median response time", "104.4 ms", "Informational"],
          ["P95 response time", "301.3 ms", "< 1 second without external LLM"]], [52*mm, 52*mm, 51*mm]),
          P("Representative cases", "H2X"), table([["Query", "Agents", "Primary source"],
          ["Payment succeeded but Premium is locked", "Billing, Technical, Product", "billing-faq.md"],
          ["The app crashes whenever I open it", "Technical", "technical-support.md"],
          ["How long does standard shipping take?", "FAQ", "shipping-policy.md"],
          ["I am unhappy and want a human manager", "Complaint", "Escalation ticket"]], [76*mm, 43*mm, 36*mm])]

story += [P("Deployment and Operation", "H1X"),
          P("The application is delivered as a Python 3.12 Docker image. Docker Compose mounts persistent volumes for SQLite data, the embedding-model cache and editable company documents. A Render blueprint defines the web service, health check and required environment variables."),
          P("Required configuration", "H2X"), table([["Variable", "Purpose"],
          ["JWT_SECRET", "Signs access tokens; must be replaced in production"],
          ["ADMIN_EMAIL", "Identifies the account that receives administrator access"],
          ["RETRIEVAL_MODE", "semantic for BGE/FAISS or lexical fallback"],
          ["OPENAI_API_KEY", "Enables live LLM response generation"],
          ["OPENAI_MODEL", "Selects the provider model"],
          ["OPENAI_BASE_URL", "Optional OpenAI-compatible provider endpoint"]], [55*mm, 100*mm]),
          KeepTogether([P("Operational URLs", "H2X")] + bullets(["/ - customer chat", "/docs - interactive API documentation", "/dashboard - analytics and knowledge administration", "/api/health - runtime status"]))]

story += [P("Evaluation Against the 100-Mark Rubric", "H1X"),
          table([["Component", "Marks", "Evidence"],
          ["Frontend design", "10", "Responsive chat, authentication dialog, ratings and dashboard"],
          ["Backend APIs", "15", "Validated FastAPI endpoints and Swagger documentation"],
          ["Multi-agent architecture", "20", "Five agents, multi-label router and aggregation"],
          ["RAG implementation", "20", "PDF ingestion, BGE embeddings, FAISS and citations"],
          ["LLM integration", "15", "OpenAI-compatible integration; credential required for live generation"],
          ["Database design", "10", "Users, messages, feedback and escalation schema"],
          ["Documentation/deployment", "10", "README, report, tests, Docker, Render and demo script"]], [50*mm, 18*mm, 87*mm]),
          P("Known limitations", "H2X")] + bullets(["Live LLM generation remains disabled until a provider key is supplied.", "Public cloud deployment requires the student's cloud account.", "SQLite should be replaced with PostgreSQL for multi-instance production scaling.", "Email, WhatsApp, voice and multilingual services require external providers or browser support."])

story += [P("Bonus Features", "H1X"), P("The local implementation also includes browser voice input through the Web Speech API, sentiment-aware complaint routing, an automatic conversation-summary endpoint, an administrator document manager and customer satisfaction analytics. Provider-dependent email, WhatsApp and multilingual translation are documented extension points."), P("Conclusion", "H1X"),
          P("The project demonstrates a complete multi-agent customer-support architecture rather than a simple chatbot. It combines specialist responsibility, semantic retrieval, source grounding, secure persistence, measurable evaluation and operational deployment assets. The system is locally functional and verified; adding a provider key and cloud account completes the two credential-dependent submission steps."),
          P("Deliverables", "H2X"), P("Source code; knowledge-base policies; evaluation dataset and results; automated tests; Docker and Render files; README; architecture guide; project report; and demonstration-video script.")]
Report(str(OUTPUT)).build(story)
print(OUTPUT)
