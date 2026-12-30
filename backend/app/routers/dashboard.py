"""Router dashboard: ringkasan harga, statistik, early warning, dan tabel monitoring modern."""
from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from ..database import get_db
from ..models.price import Price
from ..models.early_warning_setting import EarlyWarningSetting
from ..auth.dependencies import get_current_user
from ..models.user import User
from ..utils.constants import KOMODITAS_VALID, PROVINSI_UTAMA, SATUAN_DEFAULT

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

# Kategori komoditas untuk visualisasi tabel modern
KATEGORI_KOMODITAS = {
    "Beras": "Bahan Pokok",
    "Gula Pasir": "Bahan Pokok",
    "Minyak Goreng": "Bahan Pokok",
    "Bawang Merah": "Hortikultura",
    "Bawang Putih": "Hortikultura",
    "Cabai Merah": "Hortikultura",
    "Cabai Rawit": "Hortikultura",
    "Daging Ayam": "Protein Hewani",
    "Daging Sapi": "Protein Hewani",
    "Telur Ayam": "Protein Hewani",
}


def hitung_early_warning(harga_terbaru: float, harga_historis: list, setting: EarlyWarningSetting) -> dict:
    """Hitung status early warning berdasarkan perubahan harga."""
    window = setting.window_hari
    min_obs = max(1, int(window * 0.5))

    if len(harga_historis) < min_obs:
        return {"status": "normal", "label": "NORMAL", "persen": 0.0}

    rata_rata = sum(harga_historis[-window:]) / len(harga_historis[-window:])
    if rata_rata == 0:
        return {"status": "normal", "label": "NORMAL", "persen": 0.0}

    pct = ((harga_terbaru - rata_rata) / rata_rata) * 100

    if pct >= setting.threshold_tinggi:
        status = "tekanan"
        label = "TINGGI"
    elif pct >= setting.threshold_waspada:
        status = "waspada"
        label = "WASPADA"
    elif pct <= -setting.threshold_waspada:
        status = "turun"
        label = "PENURUNAN"
    else:
        status = "normal"
        label = "NORMAL"

    return {"status": status, "label": label, "persen": round(pct, 2)}


@router.get("/summary")
def get_dashboard_summary(
    wilayah: str = Query(default=PROVINSI_UTAMA),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Ringkasan harga dengan data 7 hari, 30 hari, sparkline tren, dan kategori untuk tabel modern."""
    setting = db.query(EarlyWarningSetting).first()
    if not setting:
        setting = EarlyWarningSetting()

    hasil = []
    for komoditas in KOMODITAS_VALID:
        # Ambil seluruh riwayat observasi untuk komoditas ini
        rows = (
            db.query(Price.tanggal, Price.harga)
            .filter(Price.wilayah == wilayah, Price.komoditas == komoditas)
            .order_by(asc(Price.tanggal))
            .all()
        )

        if not rows:
            hasil.append({
                "komoditas": komoditas,
                "sub_nama": komoditas.lower(),
                "kategori": next((v for k, v in KATEGORI_KOMODITAS.items() if komoditas.startswith(k)), "Lainnya"),
                "harga_terbaru": None,
                "tanggal_terbaru": None,
                "perubahan_harian_pct": None,
                "perubahan_7hari_pct": None,
                "perubahan_30hari_pct": None,
                "trend": "stabil",
                "sparkline": [],
                "early_warning": {"status": "normal", "label": "NORMAL", "persen": 0.0},
                "satuan": SATUAN_DEFAULT.get(komoditas, "kg"),
            })
            continue

        harga_terbaru = float(rows[-1].harga)
        tanggal_terbaru = rows[-1].tanggal
        harga_list = [float(r.harga) for r in rows]

        # Perubahan harian
        perubahan_harian = None
        if len(rows) >= 2 and float(rows[-2].harga) > 0:
            perubahan_harian = round(((harga_terbaru - float(rows[-2].harga)) / float(rows[-2].harga)) * 100, 2)

        # Perubahan 7 dan 30 hari kalender, acuannya sama dengan halaman Business Intelligence
        def perubahan_sejak(jumlah_hari):
            batas = tanggal_terbaru - timedelta(days=jumlah_hari)
            harga_awal = next(float(r.harga) for r in rows if r.tanggal >= batas)
            if len(rows) > 1 and harga_awal > 0:
                return round(((harga_terbaru - harga_awal) / harga_awal) * 100, 2)
            return None

        perubahan_7hari = perubahan_sejak(7)
        perubahan_30hari = perubahan_sejak(30)

        # Sparkline: ambil 12 titik terakhir untuk grafik mini kecenderungan
        sparkline_points = [
            {"tgl": str(r.tanggal), "val": float(r.harga)}
            for r in rows[-12:]
        ]

        ew = hitung_early_warning(harga_terbaru, harga_list, setting)

        hasil.append({
            "komoditas": komoditas,
            "sub_nama": komoditas.lower(),
            "kategori": next((v for k, v in KATEGORI_KOMODITAS.items() if komoditas.startswith(k)), "Lainnya"),
            "harga_terbaru": harga_terbaru,
            "tanggal_terbaru": tanggal_terbaru,
            "perubahan_harian_pct": perubahan_harian,
            "perubahan_7hari_pct": perubahan_7hari,
            "perubahan_30hari_pct": perubahan_30hari,
            "trend": "naik" if (perubahan_7hari or 0) > 0 else "turun" if (perubahan_7hari or 0) < 0 else "stabil",
            "sparkline": sparkline_points,
            "early_warning": ew,
            "satuan": SATUAN_DEFAULT.get(komoditas, "kg"),
        })

    return {
        "wilayah": wilayah,
        "data": hasil,
        "ambang": {
            "waspada": setting.threshold_waspada,
            "tinggi": setting.threshold_tinggi,
            "window": setting.window_hari,
        },
    }


@router.get("/bi-stats")
def get_bi_stats(
    wilayah: str = Query(default=PROVINSI_UTAMA),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Statistik agregat untuk BI dashboard."""
    total_obs = db.query(func.count(Price.id)).filter(Price.wilayah == wilayah).scalar()
    date_range = db.query(
        func.min(Price.tanggal), func.max(Price.tanggal)
    ).filter(Price.wilayah == wilayah).first()

    harga_stats = []
    for komoditas in KOMODITAS_VALID:
        row = db.query(
            func.min(Price.harga).label("min"),
            func.max(Price.harga).label("max"),
            func.avg(Price.harga).label("avg"),
        ).filter(Price.wilayah == wilayah, Price.komoditas == komoditas).first()

        if row and row.avg:
            harga_stats.append({
                "komoditas": komoditas,
                "harga_min": float(row.min),
                "harga_max": float(row.max),
                "harga_rata": round(float(row.avg), 2),
            })

    # Top kenaikan & penurunan
    tanggal_akhir = db.query(func.max(Price.tanggal)).filter(Price.wilayah == wilayah).scalar()
    volatilitas = []
    if tanggal_akhir:
        tanggal_awal_30 = tanggal_akhir - timedelta(days=30)
        for komoditas in KOMODITAS_VALID:
            h_awal_q = db.query(Price.harga).filter(
                Price.wilayah == wilayah, Price.komoditas == komoditas, Price.tanggal >= tanggal_awal_30
            ).order_by(Price.tanggal).first()
            h_akhir_q = db.query(Price.harga).filter(
                Price.wilayah == wilayah, Price.komoditas == komoditas, Price.tanggal <= tanggal_akhir
            ).order_by(desc(Price.tanggal)).first()

            if h_awal_q and h_akhir_q and float(h_awal_q[0]) > 0:
                pct = round(((float(h_akhir_q[0]) - float(h_awal_q[0])) / float(h_awal_q[0])) * 100, 2)
                volatilitas.append({"komoditas": komoditas, "perubahan_pct": pct})

    volatilitas_sorted = sorted(volatilitas, key=lambda x: x["perubahan_pct"], reverse=True)

    return {
        "wilayah": wilayah,
        "total_observasi": total_obs,
        "tanggal_mulai": date_range[0],
        "tanggal_akhir": date_range[1],
        "harga_stats": harga_stats,
        "top_kenaikan": volatilitas_sorted[:3],
        "top_penurunan": volatilitas_sorted[-3:][::-1] if len(volatilitas_sorted) >= 3 else [],
    }


@router.get("/price-trend")
def get_price_trend(
    wilayah: str = Query(default=PROVINSI_UTAMA),
    komoditas: str = Query(...),
    hari: int = Query(default=30, ge=7, le=365),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    tanggal_akhir = db.query(func.max(Price.tanggal)).filter(
        Price.wilayah == wilayah, Price.komoditas == komoditas
    ).scalar()

    if not tanggal_akhir:
        return {"data": [], "pesan": "Tidak ada data."}

    tanggal_mulai = tanggal_akhir - timedelta(days=hari)
    rows = (
        db.query(Price.tanggal, Price.harga)
        .filter(Price.wilayah == wilayah, Price.komoditas == komoditas, Price.tanggal >= tanggal_mulai)
        .order_by(Price.tanggal)
        .all()
    )

    return {
        "wilayah": wilayah,
        "komoditas": komoditas,
        "data": [{"tanggal": str(r.tanggal), "harga": float(r.harga)} for r in rows],
    }


@router.get("/early-warnings")
def get_active_warnings(
    wilayah: str = Query(default=PROVINSI_UTAMA),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    setting = db.query(EarlyWarningSetting).first()
    if not setting:
        setting = EarlyWarningSetting()

    warnings = []
    for komoditas in KOMODITAS_VALID:
        last = db.query(Price.harga, Price.tanggal).filter(
            Price.wilayah == wilayah, Price.komoditas == komoditas
        ).order_by(desc(Price.tanggal)).first()
        if not last:
            continue

        hist = [float(r[0]) for r in db.query(Price.harga).filter(
            Price.wilayah == wilayah, Price.komoditas == komoditas
        ).order_by(Price.tanggal).all()]

        ew = hitung_early_warning(float(last.harga), hist, setting)
        if ew["status"] in ("tekanan", "waspada"):
            warnings.append({
                "komoditas": komoditas,
                "harga_terbaru": float(last.harga),
                "tanggal": str(last.tanggal),
                "early_warning": ew,
            })

    return {"wilayah": wilayah, "peringatan_aktif": len(warnings), "data": warnings}
