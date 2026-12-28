@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" -m app
) else if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m app
) else (
    where pythonw.exe >nul 2>&1
    if errorlevel 1 (
        python -m app
    ) else (
        start "" pythonw.exe -m app
    )
)
if errorlevel 1 pause
endlocal
