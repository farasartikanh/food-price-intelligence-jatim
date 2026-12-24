"""Router autentikasi: login dan profil pengguna."""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy import or_
from sqlalchemy.orm import Session
from ..config import settings
from ..database import get_db
from ..models.user import User
from ..schemas.auth import LoginRequest, LoginResponse, UserInfo
from pydantic import BaseModel
from ..auth.password_hasher import verify_password, hash_password
from ..auth.jwt_handler import create_access_token, get_token_expire_seconds
from ..auth.dependencies import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Autentikasi"])


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login pengguna.

    Mendukung semua tipe pengguna:
    - Pemerintah Daerah (admin): dapat mengelola data dan sistem
    - Analis & Peneliti, Pelaku Usaha, Masyarakat Umum (user): hanya baca
    """
    user = db.query(User).filter(
        User.username == request.username.lower(),
        User.is_active == True
    ).first()

    if user is None or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau password salah.",
        )

    access_token = create_access_token(
        user_id=user.id,
        username=user.username,
        role=user.role,
        user_type=user.user_type,
    )

    return LoginResponse(
        access_token=access_token,
        expires_in=get_token_expire_seconds(),
        user=UserInfo(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role,
            user_type=user.user_type,
        ),
    )


@router.get("/me", response_model=UserInfo)
def get_me(current_user: User = Depends(get_current_user)):
    """Kembalikan profil pengguna yang sedang login."""
    return UserInfo(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        role=current_user.role,
        user_type=current_user.user_type,
    )


class PublicRegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    user_type: str = "masyarakat_umum"


@router.post("/register", response_model=LoginResponse)
def register_public(request: PublicRegisterRequest, db: Session = Depends(get_db)):
    """Pendaftaran akun publik khusus Masyarakat Umum dan Pelaku Usaha Pangan."""
    allowed_types = {"masyarakat_umum", "pelaku_usaha"}
    if request.user_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pendaftaran mandiri hanya tersedia untuk Masyarakat Umum atau Pelaku Usaha Pangan.",
        )
    uname = request.username.strip().lower()
    if len(uname) < 3 or len(request.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username minimal 3 karakter dan kata sandi minimal 6 karakter.",
        )
    if db.query(User).filter(User.username == uname).first():
        raise HTTPException(status_code=400, detail="Username sudah terdaftar. Gunakan username lain.")
    if db.query(User).filter(User.email == request.email.strip().lower()).first():
        raise HTTPException(status_code=400, detail="Email sudah terdaftar.")

    new_user = User(
        username=uname,
        email=request.email.strip().lower(),
        hashed_password=hash_password(request.password),
        role="user",
        user_type=request.user_type,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token(
        user_id=new_user.id,
        username=new_user.username,
        role=new_user.role,
        user_type=new_user.user_type,
    )
    return LoginResponse(
        access_token=access_token,
        expires_in=get_token_expire_seconds(),
        user=UserInfo(
            id=new_user.id,
            username=new_user.username,
            email=new_user.email,
            role=new_user.role,
            user_type=new_user.user_type,
        ),
    )


class ForgotPasswordRequest(BaseModel):
    identifier: str


class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str


@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Verifikasi username/email dan buat token reset kata sandi (berlaku 15 menit)."""
    ident = request.identifier.strip().lower()
    if not ident:
        raise HTTPException(status_code=400, detail="Masukkan username atau email terdaftar.")

    user = db.query(User).filter(
        or_(User.username == ident, User.email == ident),
        User.is_active == True,
    ).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Akun dengan username atau email tersebut tidak ditemukan.",
        )

    expire = datetime.utcnow() + timedelta(minutes=15)
    reset_token = jwt.encode(
        {
            "sub": str(user.id),
            "username": user.username,
            "purpose": "password_reset",
            "exp": expire,
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return {
        "pesan": "Akun terverifikasi. Silakan buat kata sandi baru.",
        "username": user.username,
        "email": user.email,
        "reset_token": reset_token,
    }


@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Simpan kata sandi baru ke database berdasarkan token reset yang valid."""
    if len(request.new_password) < 6:
        raise HTTPException(status_code=400, detail="Kata sandi baru minimal 6 karakter.")

    try:
        payload = jwt.decode(
            request.reset_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        if payload.get("purpose") != "password_reset":
            raise HTTPException(status_code=400, detail="Token reset tidak valid.")
        user_id = int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token reset tidak valid atau sudah kedaluwarsa.",
        )

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")

    user.hashed_password = hash_password(request.new_password)
    db.commit()
    return {"pesan": f"Kata sandi untuk akun '{user.username}' berhasil diperbarui."}
