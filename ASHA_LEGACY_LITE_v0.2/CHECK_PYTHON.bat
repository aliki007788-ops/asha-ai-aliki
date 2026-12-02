@echo off
setlocal
python --version
if errorlevel 1 (
  echo Python was not found in PATH.
  echo For Windows 7 SP1 use official CPython 3.8.10 64-bit.
  echo Tkinter should be selected during installation for the desktop interface.
) else (
  echo ASHA targets Python 3.8 or newer. Windows 7 requires a compatible runtime.
)
echo.
pause
