@echo off
rem Inicia el selector desde el directorio del proyecto para conservar las rutas relativas.
setlocal
rem Cambia al directorio de trabajo requerido.
cd /d "%~dp0"
rem Evalua la condicion antes de continuar con exist ".venv\Scripts\python.exe"  .
if exist ".venv\Scripts\python.exe" (
    rem Instruccion de construccion ".venv\Scripts\python.exe" en testing_modules.bat.
    ".venv\Scripts\python.exe" testing_modules.py
rem Instruccion de construccion   en testing_modules.bat.
) else (
    rem Instruccion de construccion python en testing_modules.bat.
    python testing_modules.py
rem Cierra la estructura abierta en las lineas anteriores.
)
rem Evalua la condicion antes de continuar con errorlevel 1 pause.
if errorlevel 1 pause
rem Instruccion de construccion endlocal en testing_modules.bat.
endlocal
