@echo off
title Food Price Intelligence - Streamlit
echo ============================================================
echo   MENJALANKAN APLIKASI STREAMLIT (JAWA TIMUR)
echo   URL : http://localhost:8501
echo ============================================================
cd /d "%~dp0"
python -m streamlit run streamlit_app.py --server.port 8501
pause
