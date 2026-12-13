"""Router untuk fitur perbandingan harga: antarprovinsi, antarkomoditas, dan vs rata-rata nasional."""
from datetime import timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from ..database import get_db
from ..models.price import Price
from ..auth.dependencies import get_current_user
from ..models.user import User
from ..utils.constants import PROVINSI_UTAMA, MIN_PROVINSI_NASIONAL

router = APIRouter(prefix="/api/comparisons", tags=["Perbandingan Harga"])


@router.get("/provinces")
def compare_provinces(
    komoditas: str = Query(...),
    wilayah_list: Optional[List[str]] = Query(None),
    rentang_hari: int = Query(default=30),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Bandingkan pergerakan harga komoditas antar beberapa provinsi."""
    # Cari tanggal acuan maksimal
    max_date = db.query(func.max(Price.tanggal)).filter(Price.komoditas == komoditas).scalar()
    if not max_date:
        return {"data": [], "provinces": [], "pesan": "Tidak ada data komoditas ini."}

    min_date = max_date - timedelta(days=rentang_hari)

    query = db.query(Price.tanggal, Price.wilayah, Price.harga).filter(
        Price.komoditas == komoditas,
        Price.tanggal >= min_date
    )

    if wilayah_list:
        query = query.filter(Price.wilayah.in_(wilayah_list))

    rows = query.order_by(asc(Price.tanggal)).all()

    # Strukturkan pivot data: { tanggal: 'YYYY-MM-DD', 'Jawa Tengah': 15000, 'DKI Jakarta': 16000 }
    date_map = {}
    found_provinces = set()

    for r in rows:
        tgl_str = str(r.tanggal)
        if tgl_str not in date_map:
            date_map[tgl_str] = {"tanggal": tgl_str}
        date_map[tgl_str][r.wilayah] = float(r.harga)
        found_provinces.add(r.wilayah)

    pivot_data = [date_map[t] for t in sorted(date_map.keys())]

    return {
        "komoditas": komoditas,
        "provinces": sorted(list(found_provinces)),
        "data": pivot_data
    }


@router.get("/commodities")
def compare_commodities(
    wilayah: str = Query(default=PROVINSI_UTAMA),
    komoditas_list: Optional[List[str]] = Query(None),
    rentang_hari: int = Query(default=30),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Bandingkan beberapa komoditas dalam satu wilayah."""
    max_date = db.query(func.max(Price.tanggal)).filter(Price.wilayah == wilayah).scalar()
    if not max_date:
        return {"data": [], "commodities": [], "pesan": "Tidak ada data."}

    min_date = max_date - timedelta(days=rentang_hari)

    query = db.query(Price.tanggal, Price.komoditas, Price.harga).filter(
        Price.wilayah == wilayah,
        Price.tanggal >= min_date
    )

    if komoditas_list:
        query = query.filter(Price.komoditas.in_(komoditas_list))

    rows = query.order_by(asc(Price.tanggal)).all()

    date_map = {}
    found_commodities = set()

    for r in rows:
        tgl_str = str(r.tanggal)
        if tgl_str not in date_map:
            date_map[tgl_str] = {"tanggal": tgl_str}
        date_map[tgl_str][r.komoditas] = float(r.harga)
        found_commodities.add(r.komoditas)

    pivot_data = [date_map[t] for t in sorted(date_map.keys())]

    return {
        "wilayah": wilayah,
        "commodities": sorted(list(found_commodities)),
        "data": pivot_data
    }


@router.get("/national")
def compare_national(
    komoditas: str = Query(...),
    wilayah_fokus: str = Query(default=PROVINSI_UTAMA),
    rentang_hari: int = Query(default=30),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """
    Bandingkan harga provinsi fokus vs rata-rata nasional yang dihitung secara dinamis.
    Menyertakan jumlah provinsi yang berkontribusi dalam perhitungan rata-rata.
    """
    max_date = db.query(func.max(Price.tanggal)).filter(Price.komoditas == komoditas).scalar()
    if not max_date:
        return {"data": [], "pesan": "Tidak ada data."}

    min_date = max_date - timedelta(days=rentang_hari)

    # 1. Ambil data provinsi fokus
    fokus_rows = db.query(Price.tanggal, Price.harga).filter(
        Price.komoditas == komoditas,
        Price.wilayah == wilayah_fokus,
        Price.tanggal >= min_date
    ).all()
    fokus_map = {str(r.tanggal): float(r.harga) for r in fokus_rows}

    # 2. Agregasi rata-rata nasional per tanggal
    national_rows = db.query(
        Price.tanggal,
        func.avg(Price.harga).label("rata_rata_nasional"),
        func.count(Price.wilayah).label("jumlah_provinsi")
    ).filter(
        Price.komoditas == komoditas,
        Price.tanggal >= min_date
    ).group_by(Price.tanggal).order_by(asc(Price.tanggal)).all()

    data_points = []
    total_provinsi_tersedia = db.query(func.count(func.distinct(Price.wilayah))).scalar()

    for row in national_rows:
        tgl_str = str(row.tanggal)
        fokus_val = fokus_map.get(tgl_str, None)
        nasional_val = round(float(row.rata_rata_nasional), 2)
        selisih = round(fokus_val - nasional_val, 2) if fokus_val is not None else None
        selisih_pct = round((selisih / nasional_val) * 100, 2) if selisih is not None and nasional_val > 0 else None

        data_points.append({
            "tanggal": tgl_str,
            "harga_provinsi": fokus_val,
            "rata_rata_nasional": nasional_val,
            "jumlah_provinsi": row.jumlah_provinsi,
            "selisih": selisih,
            "selisih_pct": selisih_pct,
            "cakupan_memadai": row.jumlah_provinsi >= MIN_PROVINSI_NASIONAL
        })

    return {
        "komoditas": komoditas,
        "wilayah_fokus": wilayah_fokus,
        "total_provinsi_database": total_provinsi_tersedia,
        "metode_agregasi": "Rata-rata aritmatika unweighted dari provinsi dengan data tercatat pada tanggal yang sama",
        "data": data_points
    }


@router.get("/yearly")
def compare_yearly(
    komoditas: str = Query(...),
    wilayah: str = Query(default=PROVINSI_UTAMA),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Agregasi harga rata-rata, minimum, dan maksimum tahunan (2021-2026) di Jawa Timur."""
    rows = (
        db.query(Price.tanggal, Price.harga)
        .filter(Price.komoditas == komoditas, Price.wilayah == wilayah)
        .order_by(asc(Price.tanggal))
        .all()
    )
    by_year = {}
    for tgl, h in rows:
        yr = str(tgl.year)
        by_year.setdefault(yr, []).append(float(h))

    yearly_data = []
    for yr in sorted(by_year.keys()):
        vals = by_year[yr]
        yearly_data.append({
            "tahun": yr,
            "rata_rata": round(sum(vals) / len(vals), 0),
            "min": round(min(vals), 0),
            "max": round(max(vals), 0),
            "jumlah_hari": len(vals),
        })

    return {
        "komoditas": komoditas,
        "wilayah": wilayah,
        "data": yearly_data,
    }
