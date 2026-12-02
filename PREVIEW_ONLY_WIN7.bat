@echo off
setlocal
cd /d "%~dp0"
echo.
echo ASHA Web - Visual Preview (Win7 / Python 3.8)
echo This starts the FRONTEND ONLY. Chat, memory and backend APIs will not work in preview mode.
echo Keep this window open while viewing the page.
echo.
start "" http://127.0.0.1:8080
py -3.8 -m http.server 8080 --directory frontend
if errorlevel 1 (
  echo.
  echo Python Launcher failed. Trying the 'python' command...
  python -m http.server 8080 --directory frontend
)
pause
