@echo off
title Membuat File ZIP Website Pangan Jawa Timur
color 0D

echo =====================================================================
echo   MEMBUAT FILE ZIP — Food Price Intelligence System (Jawa Timur)
echo   Capstone Skripsi S1 Teknik Informatika
echo =====================================================================
echo.
echo Proses ini akan mengemas seluruh source code website ke dalam
echo satu file ZIP (tanpa venv, node_modules, dan database).
echo.

cd /d "%~dp0"

if exist "backend\venv\Scripts\python.exe" (
    echo [OK] Menggunakan Python dari virtual environment...
    "backend\venv\Scripts\python.exe" ZIP_WEBSITE.py
) else (
    echo [INFO] Menggunakan Python sistem...
    python ZIP_WEBSITE.py
)

echo.
echo =====================================================================
echo File ZIP selesai dibuat di folder: %~dp0
echo Cari file bernama: Food_Price_Intelligence_JawaTimur_*.zip
echo =====================================================================
pause
