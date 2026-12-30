@echo off
rem Mantiene la configuracion de instalacion dentro de este archivo por lotes.
setlocal
cd /d "%~dp0"
echo Visual Control - Instalacion para Windows
if exist ".venv\Scripts\python.exe" goto deps
py -3.11 -m venv .venv
if not errorlevel 1 goto deps
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" goto localpython
echo Se necesita Python 3.11. Instalando con WinGet...
winget install --exact --id Python.Python.3.11 --scope user
if errorlevel 1 goto failed
:localpython
"%LOCALAPPDATA%\Programs\Python\Python311\python.exe" -m venv .venv
if errorlevel 1 goto failed
:deps
".venv\Scripts\python.exe" -m pip install -r release\requirements-dev.txt
if errorlevel 1 goto failed
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'Visual Control.lnk')); $s.TargetPath=(Resolve-Path '.venv\Scripts\pythonw.exe').Path; $s.WorkingDirectory=$pwd.Path; $s.Arguments='Visual_Control.pyw'; $s.IconLocation=(Resolve-Path 'src-tauri\icons\VisualControl.ico').Path + ',0'; $s.Save()"
if errorlevel 1 echo No se pudo crear el acceso directo. Usa Visual_Control.bat.
call Visual_Control.bat
exit /b
:failed
echo Instalacion incompleta. Revisa la conexion y Python 3.11 x64.
pause
exit /b 1
