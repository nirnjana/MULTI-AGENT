from contextlib import asynccontextmanager
from pathlib import Path

from datetime import datetime, timezone

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.models import (AuthResponse, ChatRequest, ChatResponse, FeedbackRequest,
                        HealthResponse, LoginRequest, MessageResponse, RegisterRequest,
                        UserResponse)
from app.security import (create_token, hash_password, optional_identity, require_admin,
                          require_identity, verify_password)
from app.service import SupportService


WEB_DIR = Path(__file__).resolve().parent.parent / "web"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.support = SupportService(settings)
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard_page():
    return FileResponse(WEB_DIR / "dashboard.html")


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health():
    service = app.state.support
    return HealthResponse(
        status="ok", llm_enabled=service.client is not None, documents=service.knowledge.document_count,
        retrieval_backend=getattr(service.knowledge, "backend", "lexical")
    )


@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
def chat(request: ChatRequest, identity=Depends(optional_identity)):
    try:
        return app.state.support.answer(request.message, request.session_id, int(identity["sub"]) if identity else None)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="The support service could not answer the request.") from exc


@app.get("/api/sessions/{session_id}", response_model=list[MessageResponse], tags=["Chat"])
def session_history(session_id: str):
    return app.state.support.store.history(session_id, limit=100)


@app.get("/api/sessions/{session_id}/summary", tags=["Chat"])
def session_summary(session_id: str, identity=Depends(require_identity)):
    messages = app.state.support.store.history(session_id, limit=100)
    if not messages:
        raise HTTPException(status_code=404, detail="Conversation not found")
    user_topics = [item["content"] for item in messages if item["role"] == "user"][-3:]
    agents = sorted({item["agent"] for item in messages if item.get("agent")})
    return {"session_id": session_id, "message_count": len(messages), "agents": agents,
            "summary": "Customer topics: " + " | ".join(text[:180] for text in user_topics)}


def public_user(user):
    return UserResponse(id=user["public_id"], name=user["name"], email=user["email"], is_admin=bool(user["is_admin"]))


@app.post("/api/auth/register", response_model=AuthResponse, status_code=201, tags=["Authentication"])
def register(request: RegisterRequest):
    try:
        user = app.state.support.store.create_user(
            request.name.strip(), request.email.lower(), hash_password(request.password),
            datetime.now(timezone.utc).isoformat(), request.email.lower() == settings.admin_email
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return AuthResponse(access_token=create_token(user), user=public_user(user))


@app.post("/api/auth/login", response_model=AuthResponse, tags=["Authentication"])
def login(request: LoginRequest):
    user = app.state.support.store.get_user_by_email(request.email)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return AuthResponse(access_token=create_token(user), user=public_user(user))


@app.get("/api/auth/me", response_model=UserResponse, tags=["Authentication"])
def me(identity=Depends(require_identity)):
    user = app.state.support.store.get_user_by_id(int(identity["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return public_user(user)


@app.get("/api/my-sessions", tags=["Chat"])
def my_sessions(identity=Depends(require_identity)):
    return app.state.support.store.user_sessions(int(identity["sub"]))


@app.post("/api/feedback", status_code=201, tags=["Analytics"])
def feedback(request: FeedbackRequest, identity=Depends(require_identity)):
    app.state.support.store.add_feedback(request.session_id, int(identity["sub"]), request.rating,
                                         request.comment, datetime.now(timezone.utc).isoformat())
    return {"status": "recorded"}


@app.get("/api/analytics", tags=["Analytics"])
def analytics(identity=Depends(require_identity)):
    return app.state.support.store.analytics()


@app.get("/api/admin/knowledge", tags=["Administration"])
def knowledge_documents(identity=Depends(require_admin)):
    return [{"name": path.name, "size": path.stat().st_size} for path in sorted(settings.knowledge_path.iterdir())
            if path.suffix.lower() in {".md", ".txt", ".pdf"}]


@app.post("/api/admin/knowledge", status_code=201, tags=["Administration"])
async def upload_knowledge(file: UploadFile = File(...), identity=Depends(require_admin)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".md", ".txt", ".pdf"}:
        raise HTTPException(status_code=415, detail="Only PDF, Markdown, and text documents are supported")
    safe_name = Path(file.filename or f"document{suffix}").name
    content = await file.read()
    if not content or len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Document must be between 1 byte and 10 MB")
    destination = settings.knowledge_path / safe_name
    destination.write_bytes(content)
    try:
        app.state.support.knowledge.reload()
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="The document could not be indexed") from exc
    return {"status": "indexed", "file": safe_name, "documents": app.state.support.knowledge.document_count}


@app.delete("/api/admin/knowledge/{filename}", tags=["Administration"])
def delete_knowledge(filename: str, identity=Depends(require_admin)):
    safe_name = Path(filename).name
    destination = settings.knowledge_path / safe_name
    if not destination.exists() or destination.suffix.lower() not in {".md", ".txt", ".pdf"}:
        raise HTTPException(status_code=404, detail="Document not found")
    destination.unlink()
    app.state.support.knowledge.reload()
    return {"status": "deleted", "file": safe_name}
