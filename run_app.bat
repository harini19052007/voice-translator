@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Missing .venv\Scripts\python.exe
  pause
  exit /b 1
)

start "Voice Translator Server" /min ".venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8000

timeout /t 2 /nobreak >nul
start "" msedge --app=http://127.0.0.1:8000
