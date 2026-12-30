"""
Router khusus Administrator (Pemerintah Daerah).
Mengelola import data CSV, manajemen akun pengguna, dan pengaturan early warning.
"""
import csv
import io
import json
from datetime import datetime, date, timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from sqlalchemy import desc
from ..database import get_db
from ..models.user import User
from ..models.price import Price
from ..models.prediction import Prediction
from ..models.model_metric import ModelMetric
from ..models.early_warning_setting import EarlyWarningSetting
from ..models.import_history import ImportHistory
from ..auth.dependencies import require_admin
from ..auth.password_hasher import hash_password
from ..utils.constants import KOMODITAS_VALID, KOMODITAS_MAP, MODEL_VALID, SATUAN_DEFAULT

router = APIRouter(prefix="/api/admin", tags=["Administrator / Pemerintah Daerah"])


# ─────────────────────────────────────────────────────────────
# 1. IMPORT DATA CSV
# ─────────────────────────────────────────────────────────────

@router.post("/import/prices")
async def import_prices_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Import data harga pangan asli dari PIHPS (hanya menerima data aktual, tanpa opsi dummy)."""
    is_dummy = False
    """
    Import file CSV harga pangan ke tabel prices.
    Kolom yang diharapkan: tanggal, wilayah, komoditas, harga, satuan (opsional), sumber_data (opsional)
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Hanya file berekstensi .csv yang diizinkan.")

    content = await file.read()
    try:
        decoded = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = content.decode("latin-1")

    reader = csv.DictReader(io.StringIO(decoded))
    
    total = 0
    berhasil = 0
    duplikat = 0
    ditolak = 0
    error_logs = []

    # Muat data harga Jawa Timur yang sudah ada ke memory map agar proses sangat cepat (sub-detik)
    existing_map = {
        (p.tanggal, p.komoditas, p.sumber_data): p
        for p in db.query(Price).filter(Price.wilayah == "Jawa Timur").all()
    }

    for idx, row in enumerate(reader, start=2):
        total += 1
        # Bersihkan whitespace
        clean_row = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items() if k}

        tgl_str = clean_row.get("tanggal")
        wilayah = clean_row.get("wilayah") or clean_row.get("nama_provinsi") or clean_row.get("provinsi") or "Jawa Timur"
        if wilayah.lower() == "jawa timur":
            wilayah = "Jawa Timur"
        komoditas_raw = clean_row.get("komoditas") or clean_row.get("nama_komoditas")
        harga_raw = clean_row.get("harga")

        if not all([tgl_str, komoditas_raw]):
            ditolak += 1
            error_logs.append(f"Baris {idx}: Kolom wajib tidak lengkap.")
            continue

        # Validasi & parsing tanggal (dukung format YYYY-MM-DD dan DD/MM/YYYY serta spasi)
        import re
        tgl_cleaned = re.sub(r"\s+", "", str(tgl_str).strip())
        tgl = None
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y"):
            try:
                tgl = datetime.strptime(tgl_cleaned, fmt).date()
                break
            except ValueError:
                continue
        if not tgl:
            ditolak += 1
            error_logs.append(f"Baris {idx}: Format tanggal '{tgl_str}' tidak valid.")
            continue

        # Normalisasi komoditas
        komoditas_std = KOMODITAS_MAP.get(komoditas_raw.lower().strip())
        if not komoditas_std:
            ditolak += 1
            error_logs.append(f"Baris {idx}: Komoditas '{komoditas_raw}' tidak dikenal.")
            continue

        # Validasi harga (jika kosong = libur/pasar tutup, lewati tanpa error)
        if not harga_raw or harga_raw.strip() == "-" or harga_raw.strip() == "":
            ditolak += 1
            continue

        try:
            h_clean = harga_raw.replace("Rp", "").replace("rp", "").strip()
            if "." in h_clean and len(h_clean.split(".")[-1]) == 3:
                h_clean = h_clean.replace(".", "")
            else:
                h_clean = h_clean.replace(",", ".").replace(".", "", h_clean.count(".") - 1)
            harga_num = float(h_clean)
            if harga_num <= 0:
                raise ValueError()
        except ValueError:
            ditolak += 1
            error_logs.append(f"Baris {idx}: Harga '{harga_raw}' tidak valid.")
            continue

        satuan = clean_row.get("satuan") or SATUAN_DEFAULT.get(komoditas_std, "kg")
        sumber = clean_row.get("sumber_data") or "PIHPS"

        # Cek apakah data sudah ada: jika ada, TIMPA/PERBARUI (jangan diskip)
        key = (tgl, komoditas_std, sumber)
        if key in existing_map:
            existing = existing_map[key]
            existing.harga = harga_num
            existing.satuan = satuan
            existing.is_dummy = is_dummy
            existing.updated_at = datetime.utcnow()
            duplikat += 1
            berhasil += 1
        else:
            new_p = Price(
                tanggal=tgl,
                wilayah=wilayah,
                komoditas=komoditas_std,
                harga=harga_num,
                satuan=satuan,
                sumber_data=sumber,
                jenis_pasar="Pasar Tradisional",
                is_dummy=is_dummy,
            )
            db.add(new_p)
            existing_map[key] = new_p
            berhasil += 1

    # Jika import data ASLI (is_dummy=False), bersihkan sisa data dummy untuk wilayah ini
    if not is_dummy:
        db.query(Price).filter(Price.wilayah == "Jawa Timur", Price.is_dummy == True).delete()
        db.query(Prediction).filter(Prediction.wilayah == "Jawa Timur", Prediction.is_dummy == True).delete()

    db.commit()

    # Impor harga tidak menimpa prediksi dan metrik hasil model.

    # Catat riwayat import
    history = ImportHistory(
        jenis_import="prices",
        nama_file=file.filename,
        total_baris=total,
        berhasil=berhasil,
        duplikat=duplikat,
        ditolak=ditolak,
        gagal=0,
        detail_error=json.dumps(error_logs[:50]),
        imported_by=admin.id,
        is_dummy=is_dummy,
    )
    db.add(history)
    db.commit()

    return {
        "status": "success",
        "pesan": f"Import selesai: {berhasil:,} data tersimpan/diperbarui, {duplikat:,} data lama ditimpa, {ditolak:,} baris libur/tidak valid dilewati.",
        "ringkasan": {
            "total_baris": total,
            "berhasil": berhasil,
            "duplikat": duplikat,
            "ditolak": ditolak,
            "is_dummy": is_dummy,
            "error_logs": error_logs[:20],
        },
    }


@router.get("/import/history")
def get_import_history(
    limit: int = 20,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Ambil riwayat upload impor CSV."""
    rows = db.query(ImportHistory).order_by(desc(ImportHistory.created_at)).limit(limit).all()
    return {
        "data": [
            {
                "id": r.id,
                "jenis_import": r.jenis_import,
                "nama_file": r.nama_file,
                "total_baris": r.total_baris,
                "berhasil": r.berhasil,
                "duplikat": r.duplikat,
                "ditolak": r.ditolak,
                "is_dummy": r.is_dummy,
                "created_at": r.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for r in rows
        ]
    }


# ─────────────────────────────────────────────────────────────
# 2. MANAJEMEN PENGGUNA
# ─────────────────────────────────────────────────────────────

class CreateUserSchema(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "user"
    user_type: str = "masyarakat_umum"


@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Daftar semua pengguna terdaftar."""
    users = db.query(User).order_by(User.id).all()
    return {
        "data": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "role": u.role,
                "user_type": u.user_type,
                "is_active": u.is_active,
                "created_at": u.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for u in users
        ]
    }


@router.post("/users")
def create_new_user(
    req: CreateUserSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Tambah akun pengguna baru oleh Administrator."""
    if db.query(User).filter(User.username == req.username.lower()).first():
        raise HTTPException(status_code=400, detail="Username sudah digunakan.")
    if db.query(User).filter(User.email == req.email.lower()).first():
        raise HTTPException(status_code=400, detail="Email sudah digunakan.")

    new_u = User(
        username=req.username.lower(),
        email=req.email.lower(),
        hashed_password=hash_password(req.password),
        role=req.role,
        user_type=req.user_type,
        is_active=True,
    )
    db.add(new_u)
    db.commit()
    db.refresh(new_u)
    return {"pesan": "Pengguna berhasil dibuat.", "user_id": new_u.id}


@router.patch("/users/{user_id}/toggle-status")
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Aktifkan atau nonaktifkan akun pengguna."""
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Tidak dapat menonaktifkan akun sendiri.")

    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")

    u.is_active = not u.is_active
    db.commit()
    return {"pesan": f"Status pengguna '{u.username}' diubah menjadi {'Aktif' if u.is_active else 'Nonaktif'}."}


@router.post("/users/{user_id}/reset-password")
def admin_reset_user_password(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Reset kata sandi pengguna menjadi kata sandi sementara (khusus Admin Pemerintah Daerah)."""
    import secrets
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")

    temp_pass = secrets.token_urlsafe(8)
    u.hashed_password = hash_password(temp_pass)
    db.commit()
    return {
        "pesan": f"Kata sandi untuk '{u.username}' berhasil direset.",
        "username": u.username,
        "temporary_password": temp_pass,
    }


# ─────────────────────────────────────────────────────────────
# 3. PENGATURAN EARLY WARNING
# ─────────────────────────────────────────────────────────────

class EWSettingSchema(BaseModel):
    threshold_waspada: float
    threshold_tinggi: float
    window_hari: int


@router.get("/settings/early-warning")
def get_ew_setting(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    setting = db.query(EarlyWarningSetting).first()
    if not setting:
        setting = EarlyWarningSetting()
    return {
        "threshold_waspada": setting.threshold_waspada,
        "threshold_tinggi": setting.threshold_tinggi,
        "window_hari": setting.window_hari,
        "updated_at": (setting.updated_at + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M WIB") if setting.updated_at else None,
    }


@router.put("/settings/early-warning")
def update_ew_setting(
    req: EWSettingSchema,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Ubah ambang batas early warning."""
    if req.threshold_waspada >= req.threshold_tinggi:
        raise HTTPException(status_code=400, detail="Threshold Waspada harus lebih kecil dari Threshold Tinggi.")

    setting = db.query(EarlyWarningSetting).first()
    if not setting:
        setting = EarlyWarningSetting()
        db.add(setting)

    setting.threshold_waspada = req.threshold_waspada
    setting.threshold_tinggi = req.threshold_tinggi
    setting.window_hari = req.window_hari
    setting.updated_by = admin.id
    setting.updated_at = datetime.utcnow()

    db.commit()
    return {"pesan": "Pengaturan Early Warning berhasil disimpan."}
