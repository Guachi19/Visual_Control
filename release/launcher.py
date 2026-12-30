"""Entrada del ejecutable y validación de modelos antes de distribuir."""
import hashlib
import json
from core.paths import MODELS_DIR

# Comprueba los recursos de inferencia que espera el lanzador.
def verify_models():
    from application.lsc.lsc70_inference import Candidate
    root=MODELS_DIR/"lsc70"
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version")!=1 or not (root/"ATTRIBUTION.md").is_file():
        raise ValueError("Exportación LSC70 incompleta.")
    for route in ("static","temporal"):
        path=root/(route+"_candidate.npz")
        if manifest["models"][route]["sha256"]!=hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("El modelo no coincide con el manifiesto: "+route)
        c=Candidate(path,route)
        if c.model_type not in ("ridge","rff_ridge","centroid"):
            raise ValueError("El paquete no admite datos de entrenamiento KNN.")
    if not (MODELS_DIR/"hand_landmarker.task").is_file():
        raise FileNotFoundError("Falta el detector de manos.")

# Ejercita el arranque sin iniciar una sesión de usuario completa.
def self_test():
    import cv2
    import mediapipe
    import pycaw.pycaw
    import screen_brightness_control
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    verify_models()
    detector=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(MODELS_DIR/"hand_landmarker.task")),
        running_mode=vision.RunningMode.VIDEO,num_hands=2))
    detector.close()
    import app.bridge

if __name__=="__main__":
    import sys
    if "--self-test" in sys.argv:
        try:self_test()
        except Exception as exc:
            print(f"Self-test falló: {exc}",file=sys.stderr)
            raise SystemExit(1)
    elif "--verify-models" in sys.argv:
        verify_models()
    else:
        from app.bridge import serve
        serve()
