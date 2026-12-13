@echo off
title Backend Server - Food Price Intelligence (Port 8000)
color 0A
cd /d "%~dp0backend"

echo =====================================================================
echo   BACKEND SERVER: FastAPI Uvicorn (Port 8000)
echo =====================================================================
echo.

if exist "venv\Scripts\python.exe" (
    echo [OK] Menggunakan Python Virtual Environment backend\venv...
    venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000 --host 127.0.0.1
) else (
    echo [INFO] Mencoba Python sistem...
    python -m uvicorn app.main:app --reload --port 8000 --host 127.0.0.1
)

echo.
echo =====================================================================
echo PERINGATAN: Server Backend berhenti!
echo Jika ada error di atas, jangan tutup jendela ini agar bisa dilihat.
echo =====================================================================
pause
