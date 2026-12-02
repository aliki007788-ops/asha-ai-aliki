@echo off
setlocal
cd /d "%~dp0"
python -c "import sys; sys.exit(0 if sys.version_info[:2] == (3,8) and sys.maxsize > 2**32 else 1)" >nul 2>&1
if errorlevel 1 (
  echo ASHA Legacy Lite 0.3 requires Python 3.8.x on Windows 7.
  echo Run CHECK_PYTHON.bat for details.
  pause
  exit /b 1
)
python asha.py
if errorlevel 1 (
  echo.
  echo ASHA could not start. Run CHECK_PYTHON.bat and read README_FA.md.
  pause
)
