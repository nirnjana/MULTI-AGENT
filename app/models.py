from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


AgentName = Literal["billing", "technical", "product", "complaint", "faq"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(default=None, max_length=100)

    @field_validator("message")
    @classmethod
    def message_must_contain_text(cls, value: str):
        value = value.strip()
        if not value:
            raise ValueError("message must contain text")
        return value


class Source(BaseModel):
    title: str
    file: str
    score: float


class ChatResponse(BaseModel):
    session_id: str
    agent: AgentName
    agents: list[AgentName]
    reply: str
    sources: list[Source]
    escalated: bool = False
    ticket_id: str | None = None
    sentiment: Literal["positive", "neutral", "negative"]
    created_at: str

    @classmethod
    def create(cls, **data):
        data.setdefault("session_id", str(uuid4()))
        data.setdefault("created_at", datetime.now(timezone.utc).isoformat())
        return cls(**data)


class MessageResponse(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    agent: str | None = None
    created_at: str


class HealthResponse(BaseModel):
    status: str
    llm_enabled: bool
    documents: int
    retrieval_backend: str


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$", max_length=254)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    is_admin: bool


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class FeedbackRequest(BaseModel):
    session_id: str
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)
