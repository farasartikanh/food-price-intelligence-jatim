# 🌾 Food Price Intelligence System

Sistem berbasis web untuk **monitoring, visualisasi, analisis, prediksi harga pangan strategis** di Provinsi Jawa Tengah. Sumber: PIHPS Nasional, Bank Indonesia.

---

## Sistem Pengguna

| Tipe | Role | Hak Akses |
|------|------|-----------|
| 🏛️ **Pemerintah Daerah** | `admin` | Kelola data, import CSV, konfigurasi, manajemen akun |
| 🔬 **Analis & Peneliti** | `user` | Analisis historis, ekspor data, visualisasi |
| 🏪 **Pelaku Usaha Pangan** | `user` | Monitor harga, perbandingan wilayah |
| 👥 **Masyarakat Umum** | `user` | Lihat harga, early warning |

---

## Akun Demo

| Tipe | Username | Password |
|------|----------|----------|
| Pemerintah Daerah | `pemda` | `Pemda123!` |
| Analis & Peneliti | `analis` | `Analis123!` |
| Pelaku Usaha | `pelaku_usaha` | `Usaha123!` |
| Masyarakat Umum | `pengguna` | `User123!` |

> ⚠️ Ganti semua password sebelum deployment!

---

## Cara Menjalankan

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python scripts/init_db.py
python scripts/create_admin.py
python scripts/seed_dummy.py   # Data dummy untuk demo
uvicorn app.main:app --reload
```

Backend: http://localhost:8000 | Docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

---

## Fitur

- ✅ Dashboard Monitoring Harga Terkini
- ✅ Business Intelligence Dashboard (BI) dengan grafik interaktif
- ✅ Autentikasi JWT dengan 4 tipe pengguna
- ✅ Perbedaan akses Pemerintah Daerah vs Pengguna Umum
- ✅ Early Warning berbasis ambang batas
- ✅ Dummy data banner
- 🚧 Analisis Historis (Tahap 4)
- 🚧 Perbandingan Harga (Tahap 5)
- 🚧 Prediksi ML (Tahap 6)
- 🚧 Import CSV Admin (Tahap 7)

---

*Proyek Capstone S1 Teknik Informatika*
