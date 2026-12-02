@echo off
setlocal
cd /d "%~dp0"
set PYEXE=
py -3.12 --version >nul 2>nul
if not errorlevel 1 set PYEXE=py -3.12
if "%PYEXE%"=="" (
  py -3.11 --version >nul 2>nul
  if not errorlevel 1 set PYEXE=py -3.11
)
if "%PYEXE%"=="" (
  py -3.10 --version >nul 2>nul
  if not errorlevel 1 set PYEXE=py -3.10
)
if "%PYEXE%"=="" (
  echo ASHA Web requires Python 3.10 or newer. Python 3.8 is preview-only.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe %PYEXE% -m venv .venv
if not exist .venv\Scripts\python.exe (
  echo Could not create the virtual environment.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if errorlevel 1 (
  pause
  exit /b 1
)
set ENVFILE=
if exist .env set ENVFILE=--env-file .env
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 %ENVFILE%
pause
