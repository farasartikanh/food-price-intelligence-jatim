@echo off
title IMPORT DATA ASLI PANGAN JAWA TIMUR
color 0E

echo =====================================================================
echo    FOOD PRICE INTELLIGENCE SYSTEM (PROVINSI JAWA TIMUR)
echo    Import Data Asli (2021 - 2026) ke Database SQLite
echo =====================================================================
echo.

cd /d "%~dp0backend"

if exist ".\venv\Scripts\python.exe" (
    echo Menggunakan Python Virtual Environment...
    ".\venv\Scripts\python.exe" import_data_asli.py
) else (
    echo Virtual environment tidak ditemukan, mencoba python sistem...
    python import_data_asli.py
)

echo.
echo =====================================================================
echo Selesai! Tekan sembarang tombol untuk menutup jendela ini...
echo =====================================================================
pause
