@echo off
title Menghentikan Food Price Intelligence System
color 0C

echo =====================================================================
echo    MENGHENTIKAN FOOD PRICE INTELLIGENCE SYSTEM...
echo =====================================================================

taskkill /F /FI "WINDOWTITLE eq Backend - Food Price Intel*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq Frontend - Food Price Intel*" >nul 2>&1
taskkill /F /IM uvicorn.exe >nul 2>&1
taskkill /F /IM node.exe >nul 2>&1

echo Server Backend dan Frontend telah dihentikan.
echo =====================================================================
timeout /t 3 > nul
exit
