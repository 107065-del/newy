@echo off
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py
%PY% --version >nul 2>nul || (echo Please install Python from https://www.python.org/downloads/ ^(check "Add to PATH"^) & pause & exit /b)
if exist site\data\market.json (%PY% fetch.py) else (%PY% fetch.py --backfill)
if errorlevel 1 echo *** DOWNLOAD FAILED - please take a photo of the messages above ***
start "" http://localhost:8000
echo Keep this window open while playing.
%PY% -m http.server 8000 --bind 127.0.0.1 -d site
pause
