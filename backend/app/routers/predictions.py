"""Router untuk menyajikan hasil prediksi dan evaluasi model asli dari Output_Final penelitian."""
import csv
import os
from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from ..database import get_db
from ..models.price import Price
from ..models.prediction import Prediction
from ..models.model_metric import ModelMetric
from ..auth.dependencies import get_current_user
from ..models.user import User
from ..utils.constants import PROVINSI_UTAMA

router = APIRouter(prefix="/api/predictions", tags=["Prediksi Harga"])

MODEL_RESEARCH = ["Hybrid LSTM-XGBoost", "LSTM", "XGBoost", "Naive", "Naive+Drift"]
OUTPUT_FINAL_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data",
    "output_final",
)
KOM_NORMALIZE = {"Daging Sapi Kualitas 1": "Daging Sapi Kualitas I"}


def _norm_kom(name: str) -> str:
    s = name.strip()
    return KOM_NORMALIZE.get(s, s)


@router.get("/compare")
def get_prediction_comparison(
    komoditas: str = Query(...),
    wilayah: str = Query(default=PROVINSI_UTAMA),
    horizon: int = Query(default=7),
    rentang_hari: int = Query(default=90),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Bandingkan harga aktual dengan hasil backtest prediksi asli dari prediksi_data_test.csv."""
    max_date = db.query(func.max(Prediction.tanggal_target)).filter(
        Prediction.komoditas == komoditas,
        Prediction.wilayah == wilayah,
        Prediction.horizon == horizon,
    ).scalar()

    if not max_date:
        return {"data": [], "models": MODEL_RESEARCH, "pesan": "Belum ada data backtest untuk komoditas & horizon ini."}

    min_date = max_date - timedelta(days=rentang_hari)

    actual_rows = db.query(Price.tanggal, Price.harga).filter(
        Price.komoditas == komoditas,
        Price.wilayah == wilayah,
        Price.tanggal >= min_date,
        Price.tanggal <= max_date,
    ).all()
    actual_map = {str(r.tanggal): float(r.harga) for r in actual_rows}

    pred_rows = db.query(
        Prediction.tanggal_target,
        Prediction.model,
        Prediction.harga_prediksi,
    ).filter(
        Prediction.komoditas == komoditas,
        Prediction.wilayah == wilayah,
        Prediction.horizon == horizon,
        Prediction.tanggal_target >= min_date,
        Prediction.tanggal_target <= max_date,
    ).order_by(asc(Prediction.tanggal_target)).all()

    pivot = {}
    for r in pred_rows:
        tgl_str = str(r.tanggal_target)
        if tgl_str not in pivot:
            pivot[tgl_str] = {
                "tanggal": tgl_str,
                "aktual": actual_map.get(tgl_str, None),
            }
        pivot[tgl_str][r.model] = float(r.harga_prediksi)

    result_data = [pivot[t] for t in sorted(pivot.keys())]

    latest_pred = {}
    for m in MODEL_RESEARCH:
        last = db.query(Prediction).filter(
            Prediction.komoditas == komoditas,
            Prediction.wilayah == wilayah,
            Prediction.horizon == horizon,
            Prediction.model == m,
        ).order_by(desc(Prediction.tanggal_target)).first()
        if last:
            latest_pred[m] = {
                "harga": float(last.harga_prediksi),
                "tanggal_target": str(last.tanggal_target),
            }

    return {
        "komoditas": komoditas,
        "wilayah": wilayah,
        "horizon": horizon,
        "models": MODEL_RESEARCH,
        "prediksi_terbaru": latest_pred,
        "data": result_data,
    }


@router.get("/metrics")
def get_model_metrics(
    komoditas: Optional[str] = Query(None),
    wilayah: Optional[str] = Query(default=PROVINSI_UTAMA),
    horizon: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Ambil metrik evaluasi model asli (MAE, RMSE, MAPE %, Akurasi Arah %) dari evaluasi_per_komoditas_horizon.csv."""
    query = db.query(ModelMetric)
    if komoditas:
        query = query.filter(ModelMetric.komoditas == komoditas)
    if wilayah:
        query = query.filter(ModelMetric.wilayah == wilayah)
    if horizon is not None:
        query = query.filter(ModelMetric.periode_evaluasi == f"Horizon {horizon} Hari")

    rows = query.order_by(ModelMetric.komoditas, ModelMetric.mape).all()

    return {
        "total": len(rows),
        "data": [
            {
                "id": r.id,
                "model": r.model,
                "komoditas": r.komoditas,
                "wilayah": r.wilayah,
                "mae": r.mae,
                "rmse": r.rmse,
                "mape": r.mape,
                "r2": r.r2,
                "akurasi_arah": r.akurasi_arah,
                "periode_evaluasi": r.periode_evaluasi,
                "jumlah_observasi": r.jumlah_observasi,
                "is_dummy": r.is_dummy,
            }
            for r in rows
        ],
    }


@router.get("/forecast-multi-step")
def get_multi_step_forecast(
    komoditas: str = Query(...),
    wilayah: str = Query(default=PROVINSI_UTAMA),
    horizon_hari: int = Query(default=7, ge=1, le=365),
    history_days: int = Query(default=14),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """
    Menyajikan hasil proyeksi masa depan asli dari Output_Final/predictions/prediksi_ke_depan.csv
    (untuk horizon 3, 7, 14, 30, 90, 365 hari) tanpa simulasi atau angka acak.
    """
    price_rows = (
        db.query(Price.tanggal, Price.harga)
        .filter(Price.komoditas == komoditas, Price.wilayah == wilayah)
        .order_by(asc(Price.tanggal))
        .all()
    )
    if not price_rows:
        return {
            "komoditas": komoditas,
            "wilayah": wilayah,
            "horizon_hari": horizon_hari,
            "pesan": "Data historis tidak ditemukan.",
            "chart_data": [],
            "tabel_estimasi": [],
            "ringkasan": {},
        }

    all_dates = [r.tanggal for r in price_rows]
    all_prices = [float(r.harga) for r in price_rows]
    last_actual_date = all_dates[-1]
    last_actual_price = all_prices[-1]

    # 1. Data historis terakhir untuk grafik
    chart_data = []
    hist_start_idx = max(0, len(all_prices) - history_days)
    for i in range(hist_start_idx, len(all_prices)):
        d_obj = all_dates[i]
        p_val = all_prices[i]
        is_last = i == len(all_prices) - 1
        chart_data.append({
            "tanggal": str(d_obj),
            "tanggal_label": d_obj.strftime("%d %b"),
            "is_forecast": False,
            "aktual": p_val,
            "Hybrid": p_val if is_last else None,
            "LSTM": p_val if is_last else None,
            "XGBoost": p_val if is_last else None,
            "Naive": p_val if is_last else None,
            "upper_bound": p_val if is_last else None,
            "lower_bound": p_val if is_last else None,
        })

    # 2. Baca prediksi asli dari prediksi_ke_depan.csv
    pred_csv = os.path.join(OUTPUT_FINAL_DIR, "prediksi_ke_depan.csv")
    by_horizon = {}
    with open(pred_csv, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if _norm_kom(row["Komoditas"]) != komoditas:
                continue
            h = int(row["Horizon (hari)"])
            if h > horizon_hari:
                continue
            by_horizon.setdefault(h, {})[row["Model"].strip()] = row

    if not by_horizon:
        return {
            "komoditas": komoditas,
            "wilayah": wilayah,
            "horizon_hari": horizon_hari,
            "pesan": "Data prediksi tidak ditemukan di prediksi_ke_depan.csv.",
            "chart_data": chart_data,
            "tabel_estimasi": [],
            "ringkasan": {},
        }

    forecast_results = []
    for h in sorted(by_horizon.keys()):
        models_row = by_horizon[h]
        ref = models_row.get("Hybrid LSTM-XGBoost") or next(iter(models_row.values()))
        tgl_target = ref["Tanggal target"].strip()
        tgl_acuan = ref["Tanggal acuan"].strip()
        harga_acuan = float(ref["Harga acuan (Rp)"])

        hybrid_val = float(models_row["Hybrid LSTM-XGBoost"]["Prediksi (Rp)"]) if "Hybrid LSTM-XGBoost" in models_row else harga_acuan
        lstm_val = float(models_row["LSTM"]["Prediksi (Rp)"]) if "LSTM" in models_row else hybrid_val
        xgb_val = float(models_row["XGBoost"]["Prediksi (Rp)"]) if "XGBoost" in models_row else hybrid_val
        lower_val = float(ref["Batas bawah 80% (Rp)"])
        upper_val = float(ref["Batas atas 80% (Rp)"])
        pct_val = float(ref["Perubahan (%)"])

        chart_data.append({
            "tanggal": tgl_target,
            "tanggal_label": f"+{h}H ({tgl_target[5:]})",
            "is_forecast": True,
            "aktual": None,
            "Hybrid": hybrid_val,
            "LSTM": lstm_val,
            "XGBoost": xgb_val,
            "Naive": harga_acuan,
            "upper_bound": upper_val,
            "lower_bound": lower_val,
            "hari_ke": h,
        })

        forecast_results.append({
            "step": h,
            "tanggal": tgl_target,
            "tanggal_label": f"Horizon {h} Hari ({tgl_target})",
            "harga_hybrid": hybrid_val,
            "harga_lstm": lstm_val,
            "harga_xgboost": xgb_val,
            "harga_naive": harga_acuan,
            "upper_bound": upper_val,
            "lower_bound": lower_val,
            "perubahan_pct": pct_val,
            "selisih_rp": round(hybrid_val - harga_acuan, 2),
        })

    end_forecast = forecast_results[-1]
    pct_change = end_forecast["perubahan_pct"]
    trend_label = "Kenaikan" if pct_change > 1.0 else ("Penurunan" if pct_change < -1.0 else "Stabil")

    ringkasan = {
        "tanggal_acuan": str(last_actual_date),
        "harga_saat_ini": last_actual_price,
        "horizon_hari": horizon_hari,
        "tanggal_target_akhir": end_forecast["tanggal"],
        "estimasi_akhir_hybrid": end_forecast["harga_hybrid"],
        "estimasi_akhir_lstm": end_forecast["harga_lstm"],
        "estimasi_akhir_xgboost": end_forecast["harga_xgboost"],
        "estimasi_akhir_naive": end_forecast["harga_naive"],
        "perubahan_akhir_pct": pct_change,
        "selisih_akhir_rp": end_forecast["selisih_rp"],
        "trend_label": trend_label,
        "rentang_bawah": end_forecast["lower_bound"],
        "rentang_atas": end_forecast["upper_bound"],
    }

    return {
        "komoditas": komoditas,
        "wilayah": wilayah,
        "horizon_hari": horizon_hari,
        "sumber_prediksi": "Output_Final/predictions/prediksi_ke_depan.csv",
        "ringkasan": ringkasan,
        "chart_data": chart_data,
        "tabel_estimasi": forecast_results,
    }
