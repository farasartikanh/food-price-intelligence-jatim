"""Dependency FastAPI untuk autentikasi dan otorisasi berbasis peran."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.user import User
from .jwt_handler import decode_access_token

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Dependency untuk endpoint yang memerlukan pengguna yang sudah login."""
    token = credentials.credentials
    token_data = decode_access_token(token)

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid atau telah kadaluarsa. Silakan login kembali.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if (
        token_data.user_id == 0
        and token_data.username == "tamu"
        and token_data.role == "user"
        and token_data.user_type == "masyarakat_umum"
    ):
        return User(
            id=0,
            username="tamu",
            email="Akses Tamu (Tanpa Akun)",
            hashed_password="",
            role="user",
            user_type="masyarakat_umum",
            is_active=True,
        )

    user = db.query(User).filter(
        User.id == token_data.user_id,
        User.is_active == True
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Akun tidak ditemukan atau telah dinonaktifkan.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency untuk endpoint yang hanya boleh diakses Pemerintah Daerah (admin).
    Pengguna umum (analis, pelaku usaha, masyarakat) tidak dapat mengakses.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak. Fitur ini hanya tersedia untuk Pemerintah Daerah.",
        )
    return current_user
