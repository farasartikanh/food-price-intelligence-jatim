"""
Skrip pembuatan akun demo untuk semua tipe pengguna.
Jalankan setelah init_db.py:
    cd backend
    python scripts/create_admin.py

Akun yang dibuat:
- pemda / Pemda123!          → Pemerintah Daerah (admin)
- analis / Analis123!        → Analis & Peneliti (user)
- pelaku_usaha / Usaha123!  → Pelaku Usaha Pangan (user)
- pengguna / User123!        → Masyarakat Umum (user)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.user import User
from app.auth.password_hasher import hash_password
from app.config import settings

DEMO_ACCOUNTS = [
    {
        "username": settings.ADMIN_USERNAME,
        "email": settings.ADMIN_EMAIL,
        "password": settings.ADMIN_PASSWORD,
        "role": "admin",
        "user_type": "pemerintah_daerah",
        "label": "Pemerintah Daerah (Administrator)",
    },
    {
        "username": "analis",
        "email": "analis@foodprice.local",
        "password": "Analis123!",
        "role": "user",
        "user_type": "analis_peneliti",
        "label": "Analis & Peneliti",
    },
    {
        "username": "pelaku_usaha",
        "email": "pelaku@foodprice.local",
        "password": "Usaha123!",
        "role": "user",
        "user_type": "pelaku_usaha",
        "label": "Pelaku Usaha Pangan",
    },
    {
        "username": settings.USER_USERNAME,
        "email": settings.USER_EMAIL,
        "password": settings.USER_PASSWORD,
        "role": "user",
        "user_type": "masyarakat_umum",
        "label": "Masyarakat Umum",
    },
]


def create_demo_accounts():
    db = SessionLocal()
    try:
        print("👤 Membuat akun demo...")
        print("=" * 60)
        for acc in DEMO_ACCOUNTS:
            existing = db.query(User).filter(User.username == acc["username"]).first()
            if not existing:
                user = User(
                    username=acc["username"],
                    email=acc["email"],
                    hashed_password=hash_password(acc["password"]),
                    role=acc["role"],
                    user_type=acc["user_type"],
                    is_active=True,
                )
                db.add(user)
                db.commit()
                print(f"✅ [{acc['label']}]")
                print(f"   Username : {acc['username']}")
                print(f"   Password : {acc['password']}")
                print(f"   Role     : {acc['role']}")
            else:
                print(f"ℹ️  Akun '{acc['username']}' sudah ada, dilewati.")
            print()

        print("=" * 60)
        print("⚠️  PERINGATAN: Ganti semua password sebelum deployment!")
        print("✅ Setup akun demo selesai!")
        print("   Selanjutnya: uvicorn app.main:app --reload")
    finally:
        db.close()


if __name__ == "__main__":
    create_demo_accounts()
