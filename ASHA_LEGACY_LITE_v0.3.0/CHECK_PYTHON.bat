@echo off
setlocal
cd /d "%~dp0"
echo Checking ASHA Legacy Lite runtime...
python -c "import sys; print(sys.version); print('64-bit Python' if sys.maxsize > 2**32 else '32-bit Python'); sys.exit(0 if sys.version_info[:2] == (3,8) and sys.maxsize > 2**32 else 1)"
if errorlevel 1 (
  echo.
  echo Python 3.8.x was not found or is not the active Python.
  echo On Windows 7 SP1 use CPython 3.8.10 x64.
  echo Download: https://www.python.org/downloads/release/python-3810/
  echo.
  pause
  exit /b 1
)
python -c "import sqlite3, tkinter, xml.etree.ElementTree, zipfile; print('Standard library and Tkinter: OK')"
if errorlevel 1 (
  echo Tkinter or a standard library module is unavailable.
  pause
  exit /b 1
)
echo ASHA runtime check passed.
pause
