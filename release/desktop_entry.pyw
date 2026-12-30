"""Entrada del instalador de Windows con el intérprete privado."""
import ctypes
import os
from pathlib import Path
import sys
import traceback

root = Path(__file__).resolve().parent
# La copia instalada utiliza su propio intérprete. Los errores quedan en el perfil local del
# usuario.
log = Path(os.environ['LOCALAPPDATA']) / 'VisualControl' / 'startup.log'
os.chdir(root)
sys.path.insert(0, str(root))
os.environ.setdefault('MPLBACKEND', 'Agg')
# Limitar los hilos de BLAS evita que las operaciones numéricas pequeñas compitan por todos los
# núcleos.
os.environ['OPENBLAS_NUM_THREADS'] = '1'

try:
    log.parent.mkdir(parents=True, exist_ok=True)
    sys.stdout = sys.stderr = log.open('w', encoding='utf-8', buffering=1)
    from app.__main__ import main
    # El instalador solicita una preparación previa para detectar dependencias que falten antes
    # de activar la nueva versión.
    if '--prepare' in sys.argv:
        import webview
        import clr
        clr.AddReference('System.Windows.Forms')
        import cv2
        import mediapipe
        from application.lsc.lsc_clasificador import ClasificadorLSC
        from app.bridge import Session
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from core.paths import MODELS_DIR
        ClasificadorLSC.cargar()
        (MODELS_DIR/'hand_landmarker.task').stat()
    else:
        main()
except Exception as exc:
    if sys.stderr:
        traceback.print_exc()
    if '--prepare' not in sys.argv:
        ctypes.windll.user32.MessageBoxW(None, f'No se pudo abrir Visual Control.\n{exc}\n\nRegistro\n{log}', 'Visual Control', 16)
    sys.exit(1)
