@echo off
rem Limita los cambios de entorno a este proceso de arranque.
setlocal
rem Cambia a la unidad y carpeta del archivo incluso si se abrio desde otro directorio.
cd /d "%~dp0"
rem Comprueba el interprete sin consola que necesita la interfaz de escritorio.
if not exist ".venv\Scripts\pythonw.exe" (
  rem Muestra un aviso en consola con No se encontro .venv. Instala Python 3.11 y ejecuta py -3.11 -m venv
  rem .v....
  echo No se encontro .venv. Instala Python 3.11 y ejecuta py -3.11 -m venv .venv
  rem Espera una tecla para que se pueda leer el resultado.
  pause
  rem Devuelve al invocador el codigo de salida con /b 1.
  exit /b 1
rem Cierra la estructura abierta en las lineas anteriores.
)
rem Arranca la aplicacion en su propio proceso para que esta ventana pueda cerrarse.
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0Visual_Control.pyw"
rem Devuelve al invocador el codigo de salida.
exit /b %errorlevel%
