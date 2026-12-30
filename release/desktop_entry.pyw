# Documentación original de desktop_entry.pyw.
"""Entrada del instalador de Windows con el intérprete privado."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga sys para usarlo en este ámbito.
import sys
# Carga traceback para usarlo en este ámbito.
import traceback

# Asigna a «root» la referencia actual de «Path(__file__).resolve().parent».
root = Path(__file__).resolve().parent
# La copia instalada utiliza su propio intérprete. Los errores quedan en el perfil local del usuario.
log = Path(os.environ['LOCALAPPDATA']) / 'VisualControl' / 'startup.log'
# Llama a «os.chdir» con «root».
os.chdir(root)
# Llama a «sys.path.insert» con «0, str(root)».
sys.path.insert(0, str(root))
# Llama a «os.environ.setdefault» con «'MPLBACKEND', 'Agg'».
os.environ.setdefault('MPLBACKEND', 'Agg')
# Limitar los hilos de BLAS evita que las operaciones numéricas pequeñas compitan por todos los núcleos.
os.environ['OPENBLAS_NUM_THREADS'] = '1'

# Acota las instrucciones cuyos errores tratarán las ramas siguientes.
try:
    # Crea el directorio que recibirá los archivos mediante «log.parent.mkdir» con «parents=True,
    # exist_ok=True».
    log.parent.mkdir(parents=True, exist_ok=True)
    # Llama a «log.open» con «'w', encoding='utf-8', buffering=1». Asigna el resultado a «sys.stdout» y
    # «sys.stderr».
    sys.stdout = sys.stderr = log.open('w', encoding='utf-8', buffering=1)
    # Importa main desde app.__main__.
    from app.__main__ import main
    # El instalador solicita una preparación previa para detectar dependencias que falten antes de activar la
    # nueva versión.
    if '--prepare' in sys.argv:
        # Carga webview para usarlo en este ámbito.
        import webview
        # Carga clr para usarlo en este ámbito.
        import clr
        # Llama a «clr.AddReference» con «'System.Windows.Forms'».
        clr.AddReference('System.Windows.Forms')
        # Carga cv2 para usarlo en este ámbito.
        import cv2
        # Carga mediapipe para usarlo en este ámbito.
        import mediapipe
        # Importa ClasificadorLSC desde application.lsc.lsc_clasificador.
        from application.lsc.lsc_clasificador import ClasificadorLSC
        # Importa Session desde app.bridge.
        from app.bridge import Session
        # Importa AESGCM desde cryptography.hazmat.primitives.ciphers.aead.
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        # Importa MODELS_DIR desde core.paths.
        from core.paths import MODELS_DIR
        # Llama a «ClasificadorLSC.cargar» sin pasar argumentos.
        ClasificadorLSC.cargar()
        # Llama a «(MODELS_DIR / 'hand_landmarker.task').stat» sin pasar argumentos.
        (MODELS_DIR/'hand_landmarker.task').stat()
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Llama a «main» sin pasar argumentos.
        main()
# Atiende «Exception» en esta rama.
except Exception as exc:
    # Entra en esta rama si se cumple «sys.stderr».
    if sys.stderr:
        # Llama a «traceback.print_exc» sin pasar argumentos.
        traceback.print_exc()
    # Entra en esta rama si se cumple «'--prepare' not in sys.argv».
    if '--prepare' not in sys.argv:
        # Llama a «ctypes.windll.user32.MessageBoxW» con «None, f'No se pudo abrir Visual
        # Control.\n{exc}\n\n…, 'Visual Control', 16».
        ctypes.windll.user32.MessageBoxW(None, f'No se pudo abrir Visual Control.\n{exc}\n\nRegistro\n{log}', 'Visual Control', 16)
    # Llama a «sys.exit» con «1».
    sys.exit(1)
