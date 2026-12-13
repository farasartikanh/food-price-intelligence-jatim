"""Model ORM untuk tabel pengguna."""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from ..database import Base


class User(Base):
    """
    Tabel pengguna aplikasi.

    Peran (role):
    - 'admin'  → Pemerintah Daerah: dapat mengelola data, import CSV,
                 konfigurasi sistem, manajemen akun pengguna.
    - 'user'   → Pengguna Umum (Analis & Peneliti, Pelaku Usaha Pangan,
                 Masyarakat Umum): hanya dapat melihat dan menganalisis data.

    Sub-tipe pengguna (user_type) untuk kategorisasi pengguna biasa:
    - 'pemerintah_daerah' → Administrator sistem
    - 'analis_peneliti'   → Analis dan Peneliti
    - 'pelaku_usaha'      → Pelaku Usaha Pangan
    - 'masyarakat_umum'   → Masyarakat Umum
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user")  # 'admin' atau 'user'
    user_type = Column(String(30), nullable=False, default="masyarakat_umum")
    # pemerintah_daerah | analis_peneliti | pelaku_usaha | masyarakat_umum
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<User id={self.id} username={self.username} role={self.role} type={self.user_type}>"
