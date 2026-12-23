"""
Script Migrasi Database: SQLite (food_price.db) -> PostgreSQL Online (Neon / Vercel).
Jalankan sekali dari folder backend setelah mengisi environment variable DATABASE_URL.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, MetaData, select, text
from app.database import Base
from app.models import user, price, prediction, model_metric, early_warning_setting, import_history  # noqa


def normalize_pg_url(url: str) -> str:
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return url.replace(prefix, "postgresql+psycopg://", 1)
    return url


def main():
    pg_url = os.environ.get("DATABASE_URL")
    if not pg_url:
        print("ERROR: Environment variable DATABASE_URL belum diisi.")
        print('Contoh PowerShell: $env:DATABASE_URL="postgresql://user:pass@host/dbname?sslmode=require"')
        sys.exit(1)

    dst_url = normalize_pg_url(pg_url)
    src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "food_price.db")
    src = create_engine(f"sqlite:///{src_path}")
    dst = create_engine(dst_url, pool_pre_ping=True)

    # Buat semua tabel di PostgreSQL
    Base.metadata.create_all(bind=dst)

    a, b = MetaData(), MetaData()
    a.reflect(src)
    b.reflect(dst)

    batch_size = 5000
    with src.connect() as s, dst.begin() as d:
        for t in b.sorted_tables:
            if t.name not in a.tables:
                continue
            existing_count = d.execute(text(f"SELECT COUNT(*) FROM {t.name}")).scalar()
            if existing_count and existing_count > 0:
                print(f"[SKIP] {t.name}: sudah berisi {existing_count} baris.")
                continue

            rows = [dict(r) for r in s.execute(select(a.tables[t.name])).mappings()]
            for i in range(0, len(rows), batch_size):
                d.execute(t.insert(), rows[i:i + batch_size])

            if rows and "id" in t.c:
                d.execute(
                    text(
                        f"SELECT setval(pg_get_serial_sequence('{t.name}', 'id'), "
                        f"(SELECT COALESCE(MAX(id), 1) FROM {t.name}))"
                    )
                )
            print(f"[OK] {t.name}: {len(rows)} baris dipindahkan.")

    print("Migrasi SQLite -> PostgreSQL selesai!")


if __name__ == "__main__":
    main()
