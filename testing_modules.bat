@echo off
rem Inicia el selector desde el directorio del proyecto para conservar las rutas relativas.
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" testing_modules.py
) else (
    python testing_modules.py
)
if errorlevel 1 pause
endlocal
