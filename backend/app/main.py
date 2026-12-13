"""
Entry point utama aplikasi FastAPI.
Food Price Intelligence System — Backend API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import create_all_tables
from .routers import auth, metadata, dashboard, prices, comparisons, predictions, admin

app = FastAPI(
    title="Food Price Intelligence System API",
    description=(
        "API untuk sistem monitoring, visualisasi, analisis, dan prediksi "
        "harga pangan strategis di Provinsi Jawa Timur. "
        "Proyek Capstone S1 Teknik Informatika.\n\n"
        "**Sistem Pengguna:**\n"
        "- **Pemerintah Daerah** (admin): Mengelola data, import CSV, konfigurasi sistem\n"
        "- **Analis & Peneliti** (user): Akses analisis dan ekspor data\n"
        "- **Pelaku Usaha Pangan** (user): Monitoring harga pasar\n"
        "- **Masyarakat Umum** (user): Melihat informasi harga pangan"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    create_all_tables()
    print("✅ Database terhubung dan tabel siap.")
    print(f"🌍 Lingkungan: {settings.APP_ENV}")
    print("📖 Dokumentasi API: http://localhost:8000/docs")


# Daftarkan semua router
app.include_router(auth.router)
app.include_router(metadata.router)
app.include_router(dashboard.router)
app.include_router(prices.router)
app.include_router(comparisons.router)
app.include_router(predictions.router)
app.include_router(admin.router)


@app.get("/", tags=["Health Check"])
def root():
    return {
        "status": "ok",
        "aplikasi": "Food Price Intelligence System",
        "versi": "1.0.0",
        "pesan": "Backend berjalan. Buka /docs untuk dokumentasi API.",
    }


@app.get("/health", tags=["Health Check"])
def health_check():
    return {"status": "healthy"}
