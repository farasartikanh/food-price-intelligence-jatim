"""Schema Pydantic untuk manajemen pengguna."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
import re

# Daftar tipe pengguna yang valid
USER_TYPES = ["pemerintah_daerah", "analis_peneliti", "pelaku_usaha", "masyarakat_umum"]

USER_TYPE_LABELS = {
    "pemerintah_daerah": "Pemerintah Daerah",
    "analis_peneliti": "Analis & Peneliti",
    "pelaku_usaha": "Pedagang dan Pengusaha",
    "masyarakat_umum": "Masyarakat Umum",
}


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "user"
    user_type: str = "masyarakat_umum"

    @field_validator("username")
    @classmethod
    def username_valid(cls, v: str) -> str:
        if len(v) < 3 or len(v) > 50:
            raise ValueError("Username harus antara 3-50 karakter")
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("Username hanya boleh huruf, angka, dan underscore")
        return v.lower()

    @field_validator("password")
    @classmethod
    def password_valid(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password minimal 6 karakter")
        return v

    @field_validator("role")
    @classmethod
    def role_valid(cls, v: str) -> str:
        if v not in ("admin", "user"):
            raise ValueError("Role harus 'admin' atau 'user'")
        return v

    @field_validator("user_type")
    @classmethod
    def user_type_valid(cls, v: str) -> str:
        if v not in USER_TYPES:
            raise ValueError(f"user_type harus salah satu dari: {USER_TYPES}")
        return v


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None
    user_type: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    user_type: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    data: list[UserResponse]
    total: int
    page: int
    per_page: int
