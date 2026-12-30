@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo No se encontro .venv. Instala Python 3.11 y ejecuta py -3.11 -m venv .venv
  pause
  exit /b 1
)
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0Visual_Control.pyw"
exit /b %errorlevel%
