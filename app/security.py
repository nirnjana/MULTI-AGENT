from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings


bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_token(user: dict) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user["id"]), "email": user["email"], "admin": bool(user["is_admin"]),
               "iat": now, "exp": now + timedelta(minutes=settings.access_token_minutes)}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str):
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired access token") from exc


def optional_identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    return decode_token(credentials.credentials) if credentials else None


def require_identity(identity=Depends(optional_identity)):
    if not identity:
        raise HTTPException(status_code=401, detail="Authentication required")
    return identity


def require_admin(identity=Depends(require_identity)):
    if not identity.get("admin"):
        raise HTTPException(status_code=403, detail="Administrator access required")
    return identity
