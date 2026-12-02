@echo off
cd /d "%~dp0"
python asha.py --cli
if errorlevel 1 pause
