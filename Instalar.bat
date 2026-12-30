@echo off
rem Mantiene la configuracion de instalacion dentro de este archivo por lotes.
setlocal
rem Cambia al directorio de trabajo requerido.
cd /d "%~dp0"
rem Muestra un aviso en consola con Visual Control - Instalacion para Windows.
echo Visual Control - Instalacion para Windows
rem Evalua la condicion antes de continuar con exist ".venv\Scripts\python.exe" goto deps.
if exist ".venv\Scripts\python.exe" goto deps
rem Ejecuta el interprete de Python solicitado con -3.11 -m venv .venv.
py -3.11 -m venv .venv
rem Evalua la condicion antes de continuar con not errorlevel 1 goto deps.
if not errorlevel 1 goto deps
rem Evalua la condicion antes de continuar.
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" goto localpython
rem Muestra un aviso en consola con Se necesita Python 3.11. Instalando con WinGet....
echo Se necesita Python 3.11. Instalando con WinGet...
rem Instruccion de construccion winget en Instalar.bat.
winget install --exact --id Python.Python.3.11 --scope user
rem Evalua la condicion antes de continuar con errorlevel 1 goto failed.
if errorlevel 1 goto failed
rem Marca un destino para los saltos del script.
:localpython
rem Instruccion de construccion " LOCALAPPDATA \Programs\Python\Python311\python.exe" en Instalar.bat..
"%LOCALAPPDATA%\Programs\Python\Python311\python.exe" -m venv .venv
rem Evalua la condicion antes de continuar con errorlevel 1 goto failed.
if errorlevel 1 goto failed
rem Marca un destino para los saltos del script.
:deps
rem Instruccion de construccion ".venv\Scripts\python.exe" en Instalar.bat.
".venv\Scripts\python.exe" -m pip install -r release\requirements-dev.txt
rem Evalua la condicion antes de continuar con errorlevel 1 goto failed.
if errorlevel 1 goto failed
rem Establece el parametro powershell.exe -NoProfile -Command "$ErrorActionPreference.
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'Visual Control.lnk')); $s.TargetPath=(Resolve-Path '.venv\Scripts\pythonw.exe').Path; $s.WorkingDirectory=$pwd.Path; $s.Arguments='Visual_Control.pyw'; $s.IconLocation=(Resolve-Path 'src-tauri\icons\VisualControl.ico').Path + ',0'; $s.Save()"
rem Evalua la condicion antes de continuar con errorlevel 1 echo No se pudo crear el acceso directo. Usa
rem Visual_Contro....
if errorlevel 1 echo No se pudo crear el acceso directo. Usa Visual_Control.bat.
rem Instruccion de construccion call en Instalar.bat.
call Visual_Control.bat
rem Devuelve al invocador el codigo de salida con /b.
exit /b
rem Marca un destino para los saltos del script.
:failed
rem Muestra un aviso en consola con Instalacion incompleta. Revisa la conexion y Python 3.11 x64..
echo Instalacion incompleta. Revisa la conexion y Python 3.11 x64.
rem Espera una tecla para que se pueda leer el resultado.
pause
rem Devuelve al invocador el codigo de salida con /b 1.
exit /b 1
