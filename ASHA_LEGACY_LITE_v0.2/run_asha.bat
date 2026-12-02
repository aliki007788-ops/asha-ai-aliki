@echo off
cd /d "%~dp0"
python asha.py
if errorlevel 1 (
  echo.
  echo ASHA could not start. Run CHECK_PYTHON.bat and read README_FA.md.
  pause
)
