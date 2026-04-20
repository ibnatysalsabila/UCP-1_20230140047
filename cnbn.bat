@echo off
cd /d "%~dp0"

echo Sedang menjalankan crawling...
echo.

:: Menjalankan python dari folder .venv milikmu
".venv\Scripts\python.exe" cnbncrawling.py

echo.
echo Proses Selesai!
pause