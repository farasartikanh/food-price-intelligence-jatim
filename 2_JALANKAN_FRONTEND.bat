@echo off
title Frontend Server - Food Price Intelligence (Port 5173)
color 0B
cd /d "%~dp0frontend"

echo =====================================================================
echo   FRONTEND SERVER: Vite Dev Server (Port 5173)
echo =====================================================================
echo.

call npm run dev -- --host 127.0.0.1

echo.
echo =====================================================================
echo PERINGATAN: Server Frontend berhenti!
echo Jika ada error di atas, jangan tutup jendela ini agar bisa dilihat.
echo =====================================================================
pause
