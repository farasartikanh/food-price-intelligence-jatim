"""
Script Integrasi Output Final Google Colab ke Database SQLite Website (food_price.db).
Menghapus seluruh data dummy (is_dummy=1) dan mengimpor:
1. cleaned_datapangan_jatim.csv -> tabel prices (14.730 baris asli Jawa Timur)
2. evaluasi_per_komoditas_horizon.csv -> tabel model_metrics (300 baris evaluasi asli)
3. prediksi_data_test.csv -> tabel predictions (hasil backtest asli semua horizon & model)
"""
import csv
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import SessionLocal, engine, create_all_tables
from app.models.price import Price
from app.models.prediction import Prediction
from app.models.model_metric import ModelMetric
from app.utils.constants import SATUAN_DEFAULT

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "output_final")

KOM_NORMALIZE = {
    "Daging Sapi Kualitas 1": "Daging Sapi Kualitas I",
}


def norm_kom(name: str) -> str:
    s = name.strip()
    return KOM_NORMALIZE.get(s, s)


def main():
    print("=" * 65)
    print("  INTEGRASI OUTPUT FINAL PENELITIAN KE WEBSITE PANGAN")
    print("=" * 65)

    # Recreate predictions & model_metrics agar kolom baru (horizon, akurasi_arah) terbentuk bersih
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS predictions"))
        conn.execute(text("DROP TABLE IF EXISTS model_metrics"))
    create_all_tables()

    db = SessionLocal()

    # 1. Bersihkan seluruh tabel prices (termasuk 13.680 data dummy) & isi ulang dari cleaned_datapangan_jatim.csv
    db.query(Price).delete()
    db.commit()

    clean_csv = os.path.join(OUTPUT_DIR, "cleaned_datapangan_jatim.csv")
    price_objs = []
    with open(clean_csv, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            kom = norm_kom(row["nama_komoditas"])
            tgl = datetime.strptime(row["tanggal"].strip()[:10], "%Y-%m-%d").date()
            harga = float(row["harga"])
            price_objs.append(Price(
                tanggal=tgl,
                wilayah="Jawa Timur",
                komoditas=kom,
                harga=harga,
                satuan=SATUAN_DEFAULT.get(kom, "kg"),
                sumber_data="PIHPS",
                jenis_pasar="Pasar Tradisional",
                is_dummy=False,
            ))
    db.bulk_save_objects(price_objs)
    db.commit()
    print(f"[1/3] prices: {len(price_objs)} baris asli Jawa Timur diimpor (0 dummy).")

    # 2. Import model_metrics dari evaluasi_per_komoditas_horizon.csv
    eval_csv = os.path.join(OUTPUT_DIR, "evaluasi_per_komoditas_horizon.csv")
    metric_objs = []
    with open(eval_csv, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            kom = norm_kom(row["Komoditas"])
            horizon = int(row["Horizon"])
            akurasi = float(row["Akurasi arah (%)"]) if row["Akurasi arah (%)"].strip() else None
            metric_objs.append(ModelMetric(
                model=row["Model"].strip(),
                komoditas=kom,
                wilayah="Jawa Timur",
                mae=round(float(row["MAE (Rp)"]), 2),
                rmse=round(float(row["RMSE (Rp)"]), 2),
                mape=round(float(row["MAPE (%)"]), 2),
                r2=None,
                akurasi_arah=round(akurasi, 2) if akurasi is not None else None,
                periode_evaluasi=f"Horizon {horizon} Hari",
                jumlah_observasi=int(row["n_uji"]),
                is_dummy=False,
            ))
    db.bulk_save_objects(metric_objs)
    db.commit()
    print(f"[2/3] model_metrics: {len(metric_objs)} baris evaluasi asli diimpor.")

    # 3. Import predictions (backtest) dari prediksi_data_test.csv
    test_csv = os.path.join(OUTPUT_DIR, "prediksi_data_test.csv")
    pred_objs = []
    now = datetime.utcnow()
    model_cols = [
        ("Naive", "prediksi_Naive"),
        ("Naive+Drift", "prediksi_Naive+Drift"),
        ("LSTM", "prediksi_LSTM"),
        ("XGBoost", "prediksi_XGBoost"),
        ("Hybrid LSTM-XGBoost", "prediksi_Hybrid LSTM-XGBoost"),
    ]
    seen_keys = set()
    with open(test_csv, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            kom = norm_kom(row["nama_komoditas"])
            tgl_target = datetime.strptime(row["tanggal_target"].strip()[:10], "%Y-%m-%d").date()
            tgl_acuan = datetime.strptime(row["tanggal_acuan"].strip()[:10], "%Y-%m-%d").date()
            horizon = int(row["horizon"])
            for m_name, col in model_cols:
                val_str = row.get(col, "").strip()
                if not val_str:
                    continue
                key = (tgl_target, "Jawa Timur", kom, m_name, horizon)
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                pred_objs.append(Prediction(
                    tanggal_target=tgl_target,
                    tanggal_acuan=tgl_acuan,
                    wilayah="Jawa Timur",
                    komoditas=kom,
                    model=m_name,
                    horizon=horizon,
                    harga_prediksi=round(float(val_str), 2),
                    tanggal_dibuat=now,
                    is_dummy=False,
                ))
    # Simpan bertahap agar cepat di SQLite
    batch_size = 5000
    for i in range(0, len(pred_objs), batch_size):
        db.bulk_save_objects(pred_objs[i:i + batch_size])
        db.commit()
    print(f"[3/3] predictions (backtest): {len(pred_objs)} baris prediksi uji asli diimpor.")
    db.close()
    print("SELESAI! Seluruh database kini 100% menggunakan hasil penelitian.")


if __name__ == "__main__":
    main()
