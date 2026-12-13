"""
Skrip untuk membuat data dummy realistis dengan 10 komoditas standar.
Fokus Utama Wilayah: Provinsi Jawa Timur.
Jalankan:
    python scripts/seed_dummy.py
"""
import sys, os, random
from datetime import date, timedelta, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.price import Price
from app.models.prediction import Prediction
from app.models.model_metric import ModelMetric
from app.utils.constants import KOMODITAS_VALID, MODEL_VALID, SATUAN_DEFAULT, PROVINSI_UTAMA

HARGA_DASAR = {
    "Beras": 13400,
    "Bawang Merah": 31000,
    "Bawang Putih": 37500,
    "Cabai Merah": 41500,
    "Cabai Rawit": 54000,
    "Daging Ayam": 35500,
    "Daging Sapi": 130000,
    "Gula Pasir": 17500,
    "Minyak Goreng": 16000,
    "Telur Ayam": 28000,
}

VOLATILITAS = {
    "Beras": 0.005,
    "Bawang Merah": 0.03,
    "Bawang Putih": 0.02,
    "Cabai Merah": 0.045,
    "Cabai Rawit": 0.055,
    "Daging Ayam": 0.015,
    "Daging Sapi": 0.008,
    "Gula Pasir": 0.008,
    "Minyak Goreng": 0.01,
    "Telur Ayam": 0.018,
}

# Jawa Timur sebagai wilayah utama, sisanya sebagai pembanding antarprovinsi
WILAYAH_LIST = ["Jawa Timur", "Jawa Tengah", "DKI Jakarta", "Jawa Barat"]


def clean_existing_dummy(db):
    print("🧹 Membersihkan data dummy lama...")
    db.query(Price).filter(Price.is_dummy == True).delete()
    db.query(Prediction).filter(Prediction.is_dummy == True).delete()
    db.query(ModelMetric).filter(ModelMetric.is_dummy == True).delete()
    db.commit()


def seed_prices(db):
    print("📊 Membuat data harga dummy Provinsi Jawa Timur & Pembanding...")
    tanggal_mulai = date(2023, 1, 1)
    tanggal_akhir = date(2024, 9, 30)
    total = 0

    for wilayah in WILAYAH_LIST:
        for komoditas in KOMODITAS_VALID:
            # Berikan variasi harga tipis antar wilayah
            offset_wilayah = 0.0 if wilayah == PROVINSI_UTAMA else random.uniform(-0.03, 0.04)
            harga_awal = HARGA_DASAR[komoditas] * (1 + offset_wilayah)
            vol = VOLATILITAS[komoditas]

            tanggal = tanggal_mulai
            harga_saat_ini = harga_awal
            while tanggal <= tanggal_akhir:
                if tanggal.weekday() < 5:  # Senin-Jumat
                    perubahan = random.gauss(0, vol * harga_saat_ini)
                    harga_saat_ini = max(harga_saat_ini * 0.5, harga_saat_ini + perubahan)
                    harga_final = round(harga_saat_ini / 100) * 100

                    db.add(Price(
                        tanggal=tanggal,
                        wilayah=wilayah,
                        komoditas=komoditas,
                        harga=harga_final,
                        satuan=SATUAN_DEFAULT.get(komoditas, "kg"),
                        sumber_data="PIHPS",
                        jenis_pasar="Pasar Tradisional",
                        is_dummy=True,
                    ))
                    total += 1
                tanggal += timedelta(days=1)

    db.commit()
    print(f"✅ {total} data harga berhasil dibuat.")
    return total


def seed_predictions(db):
    print(f"🔮 Membuat data prediksi dummy untuk {PROVINSI_UTAMA}...")
    total = 0
    tanggal_akhir = date(2024, 9, 30)
    tanggal_mulai_pred = date(2024, 7, 1)

    for komoditas in KOMODITAS_VALID:
        harga_ref = HARGA_DASAR[komoditas]
        tanggal = tanggal_mulai_pred
        while tanggal <= tanggal_akhir:
            if tanggal.weekday() < 5:
                for model in MODEL_VALID:
                    noise = random.gauss(0, VOLATILITAS[komoditas] * harga_ref)
                    if model == "Naive":
                        pred = harga_ref
                    elif model == "LSTM":
                        pred = harga_ref + noise * 0.75
                    else:
                        pred = harga_ref + noise * 0.85

                    pred = round(max(pred, 1000) / 100) * 100

                    db.add(Prediction(
                        tanggal_target=tanggal,
                        wilayah=PROVINSI_UTAMA,
                        komoditas=komoditas,
                        model=model,
                        harga_prediksi=pred,
                        tanggal_dibuat=datetime(2024, 6, 30, 18, 0, 0),
                        tanggal_acuan=tanggal - timedelta(days=1),
                        is_dummy=True,
                    ))
                    total += 1
            tanggal += timedelta(days=1)

    db.commit()
    print(f"✅ {total} data prediksi berhasil dibuat.")
    return total


def seed_metrics(db):
    print(f"📈 Membuat metrik evaluasi model untuk {PROVINSI_UTAMA}...")
    total = 0
    for komoditas in KOMODITAS_VALID:
        for model in MODEL_VALID:
            harga_base = HARGA_DASAR[komoditas]
            if model == "LSTM":
                mae = round(harga_base * 0.016, 1)
                mape = round(random.uniform(1.1, 2.1), 2)
                r2 = round(random.uniform(0.94, 0.98), 3)
            elif model == "XGBoost":
                mae = round(harga_base * 0.013, 1)
                mape = round(random.uniform(0.9, 1.8), 2)
                r2 = round(random.uniform(0.96, 0.99), 3)
            else:  # Naive
                mae = round(harga_base * 0.025, 1)
                mape = round(random.uniform(2.0, 3.6), 2)
                r2 = round(random.uniform(0.87, 0.93), 3)

            rmse = round(mae * 1.25, 1)
            db.add(ModelMetric(
                model=model,
                komoditas=komoditas,
                wilayah=PROVINSI_UTAMA,
                mae=mae,
                rmse=rmse,
                mape=mape,
                r2=r2,
                periode_evaluasi="2024-01-01 s/d 2024-06-30",
                jumlah_observasi=130,
                is_dummy=True,
            ))
            total += 1

    db.commit()
    print(f"✅ {total} metrik model berhasil dibuat.")
    return total


if __name__ == "__main__":
    db = SessionLocal()
    try:
        clean_existing_dummy(db)
        p = seed_prices(db)
        pred = seed_predictions(db)
        m = seed_metrics(db)
        print("=" * 60)
        print(f"✅ Basis data simulasi Jawa Timur siap: {p} harga, {pred} prediksi, {m} metrik.")
    finally:
        db.close()
