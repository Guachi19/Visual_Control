# Documentación original de launcher.py.
"""Entrada del ejecutable y validación de modelos antes de distribuir."""
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Carga json para usarlo en este ámbito.
import json
# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR

# verify_models — Comprueba los recursos de inferencia que espera el lanzador.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → json.loads, (root / 'manifest.json').read_text, manifest.get,
# (root / 'ATTRIBUTION.md').is_file, ValueError, hashlib.sha256(path.read_bytes()).hexdigest, hashlib.sha256,
# path.read_bytes, Candidate, (MODELS_DIR / 'hand_landmarker.task').is_file, FileNotFoundError.
# Al terminar normalmente devuelve None.
def verify_models():
    # Importa Candidate desde application.lsc.lsc70_inference.
    from application.lsc.lsc70_inference import Candidate
    # Forma la ruta «MODELS_DIR / 'lsc70'». Asigna el resultado a «root».
    root=MODELS_DIR/"lsc70"
    # Interpreta el texto JSON mediante «json.loads» con «(root / 'manifest.json').read_text(encoding='…».
    # Asigna el resultado a «manifest».
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    # Entra en esta rama si se cumple «manifest.get('schema_version') != 1 or not (root /
    # 'ATTRIBUTION.md').is_file()».
    if manifest.get("schema_version")!=1 or not (root/"ATTRIBUTION.md").is_file():
        # Interrumpe el flujo y comunica «ValueError('Exportación LSC70 incompleta.')».
        raise ValueError("Exportación LSC70 incompleta.")
    # Recorre «('static', 'temporal')» y asigna cada elemento a «route».
    for route in ("static","temporal"):
        # Divide «root» por «route + '_candidate.npz'». Asigna el resultado a «path».
        path=root/(route+"_candidate.npz")
        # Entra en esta rama si se cumple «manifest['models'][route]['sha256'] !=
        # hashlib.sha256(path.read_bytes()).hexdigest()».
        if manifest["models"][route]["sha256"]!=hashlib.sha256(path.read_bytes()).hexdigest():
            # Interrumpe el flujo y comunica «ValueError('El modelo no coincide con el manifiesto: ' +
            # route)».
            raise ValueError("El modelo no coincide con el manifiesto: "+route)
        # Llama a «Candidate» con «path, expected_route ← route». Asigna el resultado a «c».
        c=Candidate(path,route)
        # Entra en esta rama si se cumple «c.model_type not in ('ridge', 'rff_ridge', 'centroid')».
        if c.model_type not in ("ridge","rff_ridge","centroid"):
            # Interrumpe el flujo y comunica «ValueError('El paquete no admite datos de entrenamiento KNN.')».
            raise ValueError("El paquete no admite datos de entrenamiento KNN.")
    # Entra en esta rama si se cumple «not (MODELS_DIR / 'hand_landmarker.task').is_file()».
    if not (MODELS_DIR/"hand_landmarker.task").is_file():
        # Interrumpe el flujo y comunica «FileNotFoundError('Falta el detector de manos.')».
        raise FileNotFoundError("Falta el detector de manos.")

# self_test — Ejercita el arranque sin iniciar una sesión de usuario completa.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → verify_models, vision.HandLandmarker.create_from_options,
# vision.HandLandmarkerOptions, python.BaseOptions, str, detector.close.
# Al terminar normalmente devuelve None.
def self_test():
    # Carga cv2 para usarlo en este ámbito.
    import cv2
    # Carga mediapipe para usarlo en este ámbito.
    import mediapipe
    # Carga pycaw.pycaw para usarlo en este ámbito.
    import pycaw.pycaw
    # Carga screen_brightness_control para usarlo en este ámbito.
    import screen_brightness_control
    # Importa python desde mediapipe.tasks.
    from mediapipe.tasks import python
    # Importa vision desde mediapipe.tasks.python.
    from mediapipe.tasks.python import vision
    # Llama a «verify_models» sin pasar argumentos.
    verify_models()
    # Llama a «vision.HandLandmarker.create_from_options» con
    # «vision.HandLandmarkerOptions(base_options=pyt…». Asigna el resultado a «detector».
    detector=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        # Pasa el argumento base_options = «python.BaseOptions(model_asset_path=str(MODELS_DIR /
        # 'hand_landma…» a «vision.HandLandmarkerOptions».
        base_options=python.BaseOptions(model_asset_path=str(MODELS_DIR/"hand_landmarker.task")),
        # Pasa el argumento num_hands = «2» a «vision.HandLandmarkerOptions».
        running_mode=vision.RunningMode.VIDEO,num_hands=2))
    # Llama a «detector.close» sin pasar argumentos.
    detector.close()
    # Carga app.bridge para usarlo en este ámbito.
    import app.bridge

# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Carga sys para usarlo en este ámbito.
    import sys
    # Entra en esta rama si se cumple «'--self-test' in sys.argv».
    if "--self-test" in sys.argv:
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes. Llama a «self_test» sin pasar
        # argumentos.
        try:self_test()
        # Atiende «Exception» en esta rama.
        except Exception as exc:
            # Escribe en la salida «f'Self-test falló: {exc}', file=sys.stderr». Llamadas de esta línea →
            # print(f'Self-test falló: {exc}', file=sys.stderr).
            print(f"Self-test falló: {exc}",file=sys.stderr)
            # Interrumpe el flujo y comunica «SystemExit(1)».
            raise SystemExit(1)
    # Si las ramas anteriores fallaron, comprueba «'--verify-models' in sys.argv».
    elif "--verify-models" in sys.argv:
        # Llama a «verify_models» sin pasar argumentos.
        verify_models()
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Importa serve desde app.bridge.
        from app.bridge import serve
        # Llama a «serve» sin pasar argumentos.
        serve()
