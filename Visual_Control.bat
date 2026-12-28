@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo No se encontro .venv. Instala Python 3.11 y ejecuta py -3.11 -m venv .venv
  pause
  exit /b 1
)
"%PY%" -c "import webview, pycaw, screen_brightness_control, mediapipe, cv2, numpy" >nul 2>&1
if errorlevel 1 (
  echo Se instalaran las dependencias de Windows en .venv
  "%PY%" -m pip install -r release/requirements-dev.txt
  if errorlevel 1 goto error
)
"%PY%" -m app
if errorlevel 1 goto error
exit /b 0
:error
pause
exit /b 1
