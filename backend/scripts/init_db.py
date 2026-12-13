"""
Skrip inisialisasi database.
Jalankan SEKALI saat pertama kali setup:
    cd backend
    python scripts/init_db.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import create_all_tables, SessionLocal
from app.models import user, price, prediction, model_metric, early_warning_setting, import_history  # noqa
from app.models.early_warning_setting import EarlyWarningSetting


def init_database():
    print("🔧 Menginisialisasi database...")
    create_all_tables()
    print("✅ Semua tabel berhasil dibuat.")

    db = SessionLocal()
    try:
        existing = db.query(EarlyWarningSetting).first()
        if not existing:
            default_setting = EarlyWarningSetting(
                threshold_waspada=5.0,
                threshold_tinggi=10.0,
                window_hari=30,
            )
            db.add(default_setting)
            db.commit()
            print("✅ Pengaturan early warning default dibuat (Waspada: 5%, Tinggi: 10%, Window: 30 obs).")
        else:
            print("ℹ️  Pengaturan early warning sudah ada, dilewati.")
    finally:
        db.close()

    print("\n✅ Inisialisasi database selesai!")
    print("   Selanjutnya jalankan: python scripts/create_admin.py")


if __name__ == "__main__":
    init_database()
