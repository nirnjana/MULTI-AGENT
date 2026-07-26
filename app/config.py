from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Multi-Agent Customer Support")
    company_name: str = os.getenv("COMPANY_NAME", "NovaCart")
    database_path: Path = ROOT_DIR / os.getenv("DATABASE_PATH", "data/support.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "development-only-secret-change-me")
    access_token_minutes: int = int(os.getenv("ACCESS_TOKEN_MINUTES", "60"))
    admin_email: str = os.getenv("ADMIN_EMAIL", "admin@novacart.local").lower()
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    retrieval_mode: str = os.getenv("RETRIEVAL_MODE", "semantic")
    knowledge_path: Path = ROOT_DIR / "knowledge_base"
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL") or None


settings = Settings()
