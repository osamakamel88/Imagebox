@echo off
title ImageBox - AI Image Studio (Recode Developments)
cd /d "%~dp0"

if not exist ".streamlit" mkdir ".streamlit"
echo [general] > ".streamlit\credentials.toml"
echo email = "" >> ".streamlit\credentials.toml"

start http://localhost:8502

if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe -m streamlit run webui/Main.py --server.port 8502 --browser.gatherUsageStats false
) else (
    python -m streamlit run webui/Main.py --server.port 8502 --browser.gatherUsageStats false
)
pause
