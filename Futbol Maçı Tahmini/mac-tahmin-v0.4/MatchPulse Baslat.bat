@echo off
setlocal
cd /d "%~dp0" || exit /b 1
title MatchPulse AI v0.4
echo MatchPulse AI baslatiliyor...
python3.11 -V >nul 2>&1
if not errorlevel 1 (
  python3.11 baslat.py
) else (
  py -3.11 baslat.py
)
if errorlevel 1 (
  echo Uygulama acilamadi. Python 3.11 ve requirements.txt paketlerini kontrol edin.
  pause
)
