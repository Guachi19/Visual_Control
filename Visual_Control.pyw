# Documentación original de Visual_Control.pyw.
"""Inicio de desarrollo en Windows sin dejar abierta una consola."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Importa find_spec desde importlib.util.
from importlib.util import find_spec
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga sys para usarlo en este ámbito.
import sys
# Carga traceback para usarlo en este ámbito.
import traceback

# Asigna a «ROOT» la referencia actual de «Path(__file__).resolve().parent».
ROOT = Path(__file__).resolve().parent
# Forma la ruta «Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'VisualContro…». Asigna el resultado a
# «LOG».
LOG = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'VisualControl' / 'startup.log'


# launch — Busca el intérprete sin consola del entorno local, registra el arranque y resuelve dependencias
# antes de abrir la interfaz.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → os.chdir, (env / 'pythonw.exe').is_file, RuntimeError,
# Path(sys.executable).resolve, Path, (env / 'pythonw.exe').resolve, subprocess.Popen, str, LOG.parent.mkdir,
# LOG.open, find_spec, any, ctypes.windll.user32.MessageBoxW, subprocess.run, main.
# Retornos explícitos → None.
def launch():
    # Llama a «os.chdir» con «ROOT».
    os.chdir(ROOT)
    # Forma la ruta «ROOT / '.venv' / 'Scripts'». Asigna el resultado a «env».
    env = ROOT / '.venv' / 'Scripts'
    # Entra en esta rama si se cumple «not (env / 'pythonw.exe').is_file()».
    if not (env / 'pythonw.exe').is_file():
        # Interrumpe el flujo y comunica «RuntimeError('Falta .venv. Ejecuta py -3.11 -m venv .venv en la
        # carpeta del proyecto.')».
        raise RuntimeError('Falta .venv. Ejecuta py -3.11 -m venv .venv en la carpeta del proyecto.')
    # Entra en esta rama si se cumple «Path(sys.executable).resolve() != (env / 'pythonw.exe').resolve()».
    if Path(sys.executable).resolve() != (env / 'pythonw.exe').resolve():
        # Llama a «subprocess.Popen» con «[str(env / 'pythonw.exe'), __file__], cwd=ROOT».
        subprocess.Popen([str(env / 'pythonw.exe'), __file__], cwd=ROOT)
        # Termina la función en este punto y devuelve None.
        return
    # Crea el directorio que recibirá los archivos mediante «LOG.parent.mkdir» con «exist_ok=True,
    # parents=True».
    LOG.parent.mkdir(exist_ok=True, parents=True)
    # Llama a «LOG.open» con «'w', encoding='utf-8', buffering=1». Asigna el resultado a «sys.stdout» y
    # «sys.stderr».
    sys.stdout = sys.stderr = LOG.open('w', encoding='utf-8', buffering=1)
    # Usa «('webview', 'pycaw', 'screen_brightness_control', 'mediapipe', 'cv2', 'numpy', 'comtype…». Asigna
    # el resultado a «modules».
    modules = ('webview', 'pycaw', 'screen_brightness_control', 'mediapipe', 'cv2', 'numpy', 'comtypes')
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Evalúa la comparación «find_spec('winrt.windows.media.control') is None». Asigna el resultado a
        # «media_missing».
        media_missing = find_spec('winrt.windows.media.control') is None
    # Atiende «ModuleNotFoundError» en esta rama.
    except ModuleNotFoundError:
        # Asigna «True» a «media_missing».
        media_missing = True
    # Entra en esta rama si se cumple «media_missing or any((find_spec(name) is None for name in modules))».
    if media_missing or any(find_spec(name) is None for name in modules):
        # Llama a «ctypes.windll.user32.MessageBoxW» con «None, 'Se instalarán las dependencias que faltan
        # en…, 'Visual Control', 64».
        ctypes.windll.user32.MessageBoxW(None, 'Se instalarán las dependencias que faltan en .venv. '
                                        # Pasa «64» a «ctypes.windll.user32.MessageBoxW».
                                        'Visual Control se abrirá al terminar.', 'Visual Control', 64)
        # Llama a «subprocess.run» con «[str(env / 'python.exe'), '-m', 'pip', 'insta…,
        # creationflags=subprocess.CREATE_NO_WINDOW, check=True, stdout=sys.stdout, stderr=subprocess.STDOUT».
        subprocess.run([str(env / 'python.exe'), '-m', 'pip', 'install', '-r', 'release/requirements-dev.txt'],
                       # Pasa el argumento check = «True» a «subprocess.run».
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True,
                       # Pasa el argumento stderr = «subprocess.STDOUT» a «subprocess.run».
                       stdout=sys.stdout, stderr=subprocess.STDOUT)
    # Importa main desde app.__main__.
    from app.__main__ import main
    # Llama a «main» sin pasar argumentos.
    main()


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == '__main__':
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «launch» sin pasar argumentos.
        launch()
    # Atiende «Exception» en esta rama.
    except Exception as exc:
        # Entra en esta rama si se cumple «sys.stderr».
        if sys.stderr:
            # Llama a «traceback.print_exc» sin pasar argumentos.
            traceback.print_exc()
        # Llama a «ctypes.windll.user32.MessageBoxW» con «None, f'No se pudo iniciar Visual
        # Control.\n{exc}\n…, 'Visual Control', 16».
        ctypes.windll.user32.MessageBoxW(None, f'No se pudo iniciar Visual Control.\n{exc}\n\nRegistro de inicio\n{LOG}',
                                        # Pasa «16» a «ctypes.windll.user32.MessageBoxW».
                                        'Visual Control', 16)
