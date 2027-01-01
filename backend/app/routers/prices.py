"""Router untuk analisis data historis harga, statistik deskriptif, dan ekspor CSV."""
import csv
import io
import math
from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from ..database import get_db
from ..models.price import Price
from ..auth.dependencies import get_current_user
from ..models.user import User
from ..utils.constants import PROVINSI_UTAMA, KOMODITAS_VALID

router = APIRouter(prefix="/api/prices", tags=["Analisis Historis"])


def hitung_statistik(angka_list: list[float]) -> dict:
    """Hitung statistik deskriptif dasar."""
    if not angka_list:
        return {
            "rata_rata": None, "median": None, "min": None, "max": None,
            "std_dev": None, "varians": None, "jumlah": 0
        }
    
    n = len(angka_list)
    angka_sorted = sorted(angka_list)
    rata = sum(angka_list) / n
    
    # Median
    if n % 2 == 1:
        med = angka_sorted[n // 2]
    else:
        med = (angka_sorted[n // 2 - 1] + angka_sorted[n // 2]) / 2.0
    
    # Varians & Standar Deviasi
    if n > 1:
        varians = sum((x - rata) ** 2 for x in angka_list) / (n - 1)
        std_dev = math.sqrt(varians)
    else:
        varians = 0.0
        std_dev = 0.0

    return {
        "rata_rata": round(rata, 2),
        "median": round(med, 2),
        "min": min(angka_list),
        "max": max(angka_list),
        "std_dev": round(std_dev, 2),
        "varians": round(varians, 2),
        "jumlah": n
    }


@router.get("/historical")
def get_historical_data(
    komoditas: str = Query(...),
    wilayah: str = Query(default=PROVINSI_UTAMA),
    tanggal_mulai: Optional[date] = Query(None),
    tanggal_akhir: Optional[date] = Query(None),
    rentang_hari: Optional[int] = Query(default=30),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """
    Ambil data historis beserta statistik deskriptif dan perubahan harga harian/mingguan.
    """
    query = db.query(Price).filter(
        Price.wilayah == wilayah,
        Price.komoditas == komoditas
    )

    if tanggal_mulai and tanggal_akhir:
        query = query.filter(Price.tanggal >= tanggal_mulai, Price.tanggal <= tanggal_akhir)
    elif rentang_hari:
        max_date = db.query(func.max(Price.tanggal)).filter(
            Price.wilayah == wilayah, Price.komoditas == komoditas
        ).scalar()
        if max_date:
            min_date = max_date - timedelta(days=rentang_hari)
            query = query.filter(Price.tanggal >= min_date)

    rows = query.order_by(asc(Price.tanggal)).all()

    data_points = []
    angka_harga = []
    
    for i, r in enumerate(rows):
        h = float(r.harga)
        angka_harga.append(h)
        
        # Perubahan harian
        perubahan_harian = None
        if i > 0 and float(rows[i-1].harga) > 0:
            perubahan_harian = round(((h - float(rows[i-1].harga)) / float(rows[i-1].harga)) * 100, 2)
            
        data_points.append({
            "tanggal": str(r.tanggal),
            "harga": h,
            "satuan": r.satuan,
            "perubahan_harian_pct": perubahan_harian,
            "is_dummy": r.is_dummy,
        })

    stats = hitung_statistik(angka_harga)

    return {
        "wilayah": wilayah,
        "komoditas": komoditas,
        "total_data": len(data_points),
        "statistik": stats,
        "data": data_points
    }


@router.get("/export")
def export_historical_csv(
    komoditas: str = Query(...),
    wilayah: str = Query(default=PROVINSI_UTAMA),
    tanggal_mulai: Optional[date] = Query(None),
    tanggal_akhir: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ekspor data historis ke format CSV (khusus pengguna terdaftar, tidak tersedia untuk tamu)."""
    if current_user.id == 0 or current_user.username == "tamu":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Fitur unduh CSV hanya tersedia untuk pengguna yang memiliki akun.",
        )
    query = db.query(Price).filter(
        Price.wilayah == wilayah,
        Price.komoditas == komoditas
    )
    if tanggal_mulai:
        query = query.filter(Price.tanggal >= tanggal_mulai)
    if tanggal_akhir:
        query = query.filter(Price.tanggal <= tanggal_akhir)

    rows = query.order_by(asc(Price.tanggal)).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Tanggal", "Wilayah", "Komoditas", "Harga (Rp)", "Satuan", "Sumber Data", "Tipe Data"])

    for r in rows:
        writer.writerow([
            str(r.tanggal),
            r.wilayah,
            r.komoditas,
            int(r.harga),
            r.satuan,
            r.sumber_data,
            "Dummy" if r.is_dummy else "Aktual"
        ])

    csv_content = output.getvalue()
    filename = f"harga_{komoditas.replace(' ', '_').lower()}_{wilayah.replace(' ', '_').lower()}.csv"
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
