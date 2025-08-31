@echo off
setlocal
cd /d %~dp0
if not exist .env (
  if exist env.example copy /Y env.example .env >nul
)
python -m pip install -r requirements.txt
python app_min.py
endlocal

