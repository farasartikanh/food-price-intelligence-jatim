@echo off
title MENYALAKAN FOOD PRICE INTELLIGENCE SYSTEM (JAWA TIMUR)
color 0A

echo =====================================================================
echo    FOOD PRICE INTELLIGENCE SYSTEM (JAWA TIMUR)
echo =====================================================================
echo.
echo [1/3] Menyalakan Backend Server (FastAPI Port 8000)...
start "BACKEND (Port 8000)" "%~dp01_JALANKAN_BACKEND.bat"

echo [2/3] Menyalakan Frontend Server (Vite Port 5173)...
start "FRONTEND (Port 5173)" "%~dp02_JALANKAN_FRONTEND.bat"

echo.
echo [3/3] Menunggu 5 detik agar kedua server selesai inisialisasi...
timeout /t 5 /nobreak > nul

echo Membuka browser: http://localhost:5173 ...
start http://localhost:5173

echo.
echo =====================================================================
echo  Kedua server telah berjalan di jendela terpisah!
echo  JANGAN TUTUP jendela hitam Backend dan Frontend agar web tetap aktif.
echo =====================================================================
pause
