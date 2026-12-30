"""Inicio de desarrollo en Windows sin dejar abierta una consola."""
import ctypes
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parent
LOG = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'VisualControl' / 'startup.log'


# Busca el intérprete sin consola del entorno local, registra el arranque y resuelve
# dependencias antes de abrir la interfaz.
def launch():
    os.chdir(ROOT)
    env = ROOT / '.venv' / 'Scripts'
    if not (env / 'pythonw.exe').is_file():
        raise RuntimeError('Falta .venv. Ejecuta py -3.11 -m venv .venv en la carpeta del proyecto.')
    if Path(sys.executable).resolve() != (env / 'pythonw.exe').resolve():
        subprocess.Popen([str(env / 'pythonw.exe'), __file__], cwd=ROOT)
        return
    LOG.parent.mkdir(exist_ok=True, parents=True)
    sys.stdout = sys.stderr = LOG.open('w', encoding='utf-8', buffering=1)
    modules = ('webview', 'pycaw', 'screen_brightness_control', 'mediapipe', 'cv2', 'numpy', 'comtypes')
    try:
        media_missing = find_spec('winrt.windows.media.control') is None
    except ModuleNotFoundError:
        media_missing = True
    if media_missing or any(find_spec(name) is None for name in modules):
        ctypes.windll.user32.MessageBoxW(None, 'Se instalarán las dependencias que faltan en .venv. '
                                        'Visual Control se abrirá al terminar.', 'Visual Control', 64)
        subprocess.run([str(env / 'python.exe'), '-m', 'pip', 'install', '-r', 'release/requirements-dev.txt'],
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True,
                       stdout=sys.stdout, stderr=subprocess.STDOUT)
    from app.__main__ import main
    main()


if __name__ == '__main__':
    try:
        launch()
    except Exception as exc:
        if sys.stderr:
            traceback.print_exc()
        ctypes.windll.user32.MessageBoxW(None, f'No se pudo iniciar Visual Control.\n{exc}\n\nRegistro de inicio\n{LOG}',
                                        'Visual Control', 16)
