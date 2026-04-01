@echo off
echo ==========================================
echo  BUILD - Generar ejecutable PowerShell
echo ==========================================
echo.

REM Verificar si Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado
    echo Descargalo de: https://python.org
    pause
    exit /b 1
)

echo Python detectado ✅
echo.

REM Instalar PyInstaller si no esta
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Instalando PyInstaller...
    pip install pyinstaller
) else (
    echo PyInstaller ya instalado ✅
)

echo.
echo Generando ejecutable...
echo Esto puede tardar unos minutos...
echo.

REM Crear el ejecutable
pyinstaller --onefile --name "PowerShell-Commands" --icon=NONE commands.py

if errorlevel 1 (
    echo.
    echo ERROR: Fallo la compilacion
    pause
    exit /b 1
)

echo.
echo ==========================================
echo  ✅ EJECUTABLE CREADO
 echo ==========================================
echo.
echo Archivo: dist\PowerShell-Commands.exe
echo.
echo Copia ese archivo donde quieras usarlo.
echo No necesita Python instalado para funcionar.
echo.
pause
