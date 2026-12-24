"""
Konfigurasi database SQLAlchemy.
Mendukung SQLite (default/offline), MySQL via Laragon/XAMPP, dan PostgreSQL.

Cara mengganti database:
  1. Salin backend/.env.example menjadi backend/.env
  2. Edit nilai DATABASE_URL sesuai database yang diinginkan:
     - SQLite  : sqlite:///./food_price.db
     - MySQL   : mysql+pymysql://root:@localhost:3306/food_price_jatim
     - Postgres: postgresql://user:pass@localhost/food_price_jatim
"""
import os
import shutil
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings


def _build_engine():
    url = os.getenv("DATABASE_URL") or settings.DATABASE_URL

    # Normalisasi URL PostgreSQL (Neon / Vercel) agar memakai driver psycopg v3
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = url.replace(prefix, "postgresql+psycopg://", 1)
            break

    # Pada Vercel (read-only filesystem) jika masih SQLite, salin food_price.db ke /tmp
    if os.environ.get("VERCEL") and url.startswith("sqlite"):
        src_db = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "food_price.db")
        tmp_db = "/tmp/food_price.db"
        if os.path.exists(src_db) and not os.path.exists(tmp_db):
            shutil.copy2(src_db, tmp_db)
        url = f"sqlite:///{tmp_db}"

    # ── SQLite ────────────────────────────────────────────────────────────────
    if url.startswith("sqlite"):
        engine = create_engine(
            url,
            connect_args={"check_same_thread": False},
            echo=settings.DEBUG,
        )

        @event.listens_for(engine, "connect")
        def enable_sqlite_fk(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine

    # ── MySQL / MariaDB (Laragon, XAMPP, WAMP) ────────────────────────────────
    if "mysql" in url:
        try:
            engine = create_engine(
                url,
                pool_recycle=280,
                pool_pre_ping=True,
                echo=settings.DEBUG,
            )
            # Test koneksi awal
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ Terhubung ke MySQL/MariaDB (Laragon).")
            return engine
        except Exception as e:
            print(f"⚠️  Gagal terhubung ke MySQL: {e}")
            print("   Beralih ke SQLite sebagai fallback...")
            fallback_url = "sqlite:///./food_price.db"
            fallback_engine = create_engine(
                fallback_url,
                connect_args={"check_same_thread": False},
                echo=settings.DEBUG,
            )
            return fallback_engine

    # ── PostgreSQL atau database lainnya ─────────────────────────────────────
    return create_engine(url, pool_pre_ping=True, echo=settings.DEBUG)


engine = _build_engine()

# ----------------------------------------------------------------
# Session Factory
# ----------------------------------------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ----------------------------------------------------------------
# Base Model
# ----------------------------------------------------------------
Base = declarative_base()


def get_db():
    """
    Dependency FastAPI untuk mendapatkan sesi database.
    Sesi otomatis ditutup setelah request selesai.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_all_tables():
    """Buat semua tabel di database. Dipanggil saat startup."""
    from .models import user, price, prediction, model_metric, early_warning_setting, import_history, password_reset_code  # noqa
    Base.metadata.create_all(bind=engine)
