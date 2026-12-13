@echo off
title Install Driver MySQL (PyMySQL) untuk Laragon
color 0E

echo =====================================================================
echo   INSTALL DRIVER MYSQL (PyMySQL) — Food Price Intelligence System
echo =====================================================================
echo.
echo Driver ini diperlukan agar website bisa terhubung ke MySQL Laragon.
echo.

cd /d "%~dp0backend"

if exist "venv\Scripts\pip.exe" (
    echo [OK] Menggunakan pip dari virtual environment...
    venv\Scripts\pip.exe install PyMySQL cryptography
) else (
    echo [INFO] Menggunakan pip sistem...
    pip install PyMySQL cryptography
)

echo.
echo =====================================================================
echo Instalasi selesai!
echo.
echo LANGKAH SELANJUTNYA:
echo 1. Buka Laragon dan klik [Start All]
echo 2. Buka HeidiSQL di Laragon
echo 3. Buat database baru bernama: food_price_jatim
echo 4. Edit file backend/.env:
echo    Ganti DATABASE_URL=sqlite:///./food_price.db
echo    Menjadi: DATABASE_URL=mysql+pymysql://root:@localhost:3306/food_price_jatim
echo 5. Jalankan: IMPORT_DATA_ASLI.bat (untuk isi data ke MySQL)
echo =====================================================================
pause
