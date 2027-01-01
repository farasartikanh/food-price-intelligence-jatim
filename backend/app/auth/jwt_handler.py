"""Pengelolaan JWT token: pembuatan dan verifikasi."""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from ..config import settings
from ..schemas.auth import TokenData


def create_access_token(user_id: int, username: str, role: str, user_type: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": str(user_id),
        "username": username,
        "role": role,
        "user_type": user_type,
        "exp": expire,
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Optional[TokenData]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(payload.get("sub"))
        username = payload.get("username")
        role = payload.get("role")
        user_type = payload.get("user_type", "masyarakat_umum")
        if user_id is None or not username or not role:
            return None
        return TokenData(user_id=user_id, username=username, role=role, user_type=user_type)
    except JWTError:
        return None


def get_token_expire_seconds() -> int:
    return settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600
