"""Router autentikasi: login, daftar akun publik, ganti sandi, dan lupa/reset kata sandi via OTP email."""
from datetime import datetime, timedelta
import hashlib
import hmac
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session
from ..config import settings
from ..database import get_db
from ..models.user import User
from ..models.password_reset_code import PasswordResetCode
from ..schemas.auth import LoginRequest, LoginResponse, UserInfo
from ..auth.password_hasher import verify_password, hash_password
from ..auth.jwt_handler import create_access_token, get_token_expire_seconds
from ..auth.dependencies import get_current_user
from ..utils.email_sender import send_reset_code_email

router = APIRouter(prefix="/api/auth", tags=["Autentikasi"])

GENERIC_FORGOT_MSG = (
    "Jika akun terdaftar di sistem, kode verifikasi 6 digit telah dikirim ke email terdaftar akun tersebut. "
    "Periksa kotak masuk atau folder spam Anda."
)


def _hash_reset_code(user_id: int, code: str) -> str:
    msg = f"{user_id}:{code}".encode("utf-8")
    return hmac.new(settings.SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Login pengguna."""
    user = db.query(User).filter(
        User.username == request.username.lower(),
        User.is_active == True,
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


@router.post("/guest", response_model=LoginResponse)
def guest_login():
    """Masuk sebagai tamu tanpa akun (akses publik Masyarakat Umum)."""
    access_token = create_access_token(
        user_id=0,
        username="tamu",
        role="user",
        user_type="masyarakat_umum",
    )
    return LoginResponse(
        access_token=access_token,
        expires_in=get_token_expire_seconds(),
        user=UserInfo(
            id=0,
            username="tamu",
            email="Akses Tamu (Tanpa Akun)",
            role="user",
            user_type="masyarakat_umum",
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
    """Pendaftaran akun publik khusus Masyarakat Umum dan Pedagang dan Pengusaha."""
    allowed_types = {"masyarakat_umum", "pelaku_usaha"}
    if request.user_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pendaftaran mandiri hanya tersedia untuk Masyarakat Umum atau Pedagang dan Pengusaha.",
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


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


@router.post("/change-password")
def change_own_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mengganti kata sandi milik akun yang sedang login."""
    if not verify_password(request.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Kata sandi lama tidak sesuai.")
    if len(request.new_password) < 6:
        raise HTTPException(status_code=400, detail="Kata sandi baru minimal 6 karakter.")

    current_user.hashed_password = hash_password(request.new_password)
    db.commit()
    return {"pesan": "Kata sandi Anda berhasil diperbarui."}


class ForgotPasswordEmailRequest(BaseModel):
    identifier: str


class ResetPasswordCodeRequest(BaseModel):
    identifier: str
    kode: str
    new_password: str


@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordEmailRequest, db: Session = Depends(get_db)):
    """
    Terima username ATAU email. Kirim kode 6 digit hanya ke email terdaftar pada akun itu.
    Respons selalu sama baik akun ditemukan maupun tidak. Berlaku untuk semua peran.
    Batasan: jeda 60 detik & maksimal 5 permintaan per jam per akun.
    """
    ident = request.identifier.strip().lower()
    if not ident:
        return {"pesan": GENERIC_FORGOT_MSG}

    user = db.query(User).filter(
        or_(User.username == ident, User.email == ident),
        User.is_active == True,
    ).first()
    if not user or not user.email or "@" not in user.email:
        return {"pesan": GENERIC_FORGOT_MSG}

    now = datetime.utcnow()

    # Cek jeda 60 detik dari permintaan terakhir
    latest = (
        db.query(PasswordResetCode)
        .filter(PasswordResetCode.user_id == user.id)
        .order_by(PasswordResetCode.created_at.desc())
        .first()
    )
    if latest and (now - latest.created_at).total_seconds() < 60:
        return {"pesan": GENERIC_FORGOT_MSG}

    # Cek maksimal 5 permintaan per jam per akun
    one_hour_ago = now - timedelta(hours=1)
    recent_count = (
        db.query(PasswordResetCode)
        .filter(
            PasswordResetCode.user_id == user.id,
            PasswordResetCode.created_at >= one_hour_ago,
        )
        .count()
    )
    if recent_count >= 5:
        return {"pesan": GENERIC_FORGOT_MSG}

    # Nonaktifkan kode lama yang belum terpakai
    db.query(PasswordResetCode).filter(
        PasswordResetCode.user_id == user.id,
        PasswordResetCode.used == False,
    ).update({"used": True})

    code = f"{secrets.randbelow(1_000_000):06d}"
    code_hash = _hash_reset_code(user.id, code)

    record = PasswordResetCode(
        user_id=user.id,
        code_hash=code_hash,
        attempts=0,
        used=False,
        expires_at=now + timedelta(minutes=10),
        created_at=now,
    )
    db.add(record)
    db.commit()

    send_reset_code_email(user.email, code)
    return {"pesan": GENERIC_FORGOT_MSG}


@router.post("/reset-password")
def reset_password(request: ResetPasswordCodeRequest, db: Session = Depends(get_db)):
    """
    Terima username ATAU email, kode 6 digit, dan kata sandi baru.
    Berlaku 10 menit, sekali pakai, hangus setelah 5 kali salah.
    """
    if len(request.new_password) < 6:
        raise HTTPException(status_code=400, detail="Kata sandi baru minimal 6 karakter.")

    ident = request.identifier.strip().lower()
    kode_clean = request.kode.strip()
    generic_err = "Kode verifikasi salah, kedaluwarsa, atau sudah tidak berlaku."

    user = db.query(User).filter(
        or_(User.username == ident, User.email == ident),
        User.is_active == True,
    ).first()
    if not user:
        raise HTTPException(status_code=400, detail=generic_err)

    now = datetime.utcnow()
    record = (
        db.query(PasswordResetCode)
        .filter(
            PasswordResetCode.user_id == user.id,
            PasswordResetCode.used == False,
        )
        .order_by(PasswordResetCode.created_at.desc())
        .first()
    )
    if not record or record.expires_at < now or record.attempts >= 5:
        if record and not record.used:
            record.used = True
            db.commit()
        raise HTTPException(status_code=400, detail=generic_err)

    expected_hash = _hash_reset_code(user.id, kode_clean)
    if not hmac.compare_digest(record.code_hash, expected_hash):
        record.attempts += 1
        if record.attempts >= 5:
            record.used = True
        db.commit()
        raise HTTPException(status_code=400, detail=generic_err)

    # Kode benar -> perbarui sandi & tandai kode telah digunakan
    user.hashed_password = hash_password(request.new_password)
    record.used = True
    db.commit()
    return {"pesan": "Kata sandi berhasil diperbarui. Silakan masuk menggunakan kata sandi baru Anda."}
