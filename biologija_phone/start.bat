@echo off
echo ============================================
echo   Biologija Pretraga - Instalacija
echo ============================================

python --version >nul 2>&1
if errorlevel 1 (
    echo [GRESKA] Python nije instaliran!
    echo Preuzmi sa: https://www.python.org/downloads/
    pause
    exit /b
)

echo Instaliram potrebne pakete...
python -m pip install flask Pillow --quiet

echo.
echo ============================================
echo   Pokrecem server...
echo   Otvori u browseru: http://localhost:5000
echo ============================================
echo.

python app.py
pause
