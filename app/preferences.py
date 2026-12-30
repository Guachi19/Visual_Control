"""Preferencias y borradores locales, sin telemetría ni credenciales."""
from app import VERSION
import json
import math
import os
from pathlib import Path
import shutil
import sys
import uuid
from datetime import datetime, timezone
from urllib.parse import urlencode


DEFAULTS = {
    "pointer_mode": "palm", "swap_hands": False,
    "mouse_backend": "normal",
    "mouse_sensitivity": 1.0,
    "mouse_area": 0.60,
    "mouse_smoothing": 0.30,
    "fps": 45, "area_x": .5, "area_y": .5, "resume": True,
    "dominant": "right", "clicks": "middle_ring", "click_layout": 2, "overlay_seconds": 3,
    "auto_updates": True, "lock_media": False, "keyboard_auto": True,
    "volume_step": 5,
    "cad_step": 5,
    "lsc_confidence": 0.75,
    "hold_ms": 450,
    "feedback": "tone",
    "context_suggestions": False,
    "close_hides": True,
}
CHOICES = {"pointer_mode":{"palm","index"}, "dominant":{"right","left"}, "clicks":{"middle_ring","index_middle","ring_middle"}, "mouse_backend": {"normal", "tablet", "ink"}, "feedback": {"tone", "voice", "silent"}}
RANGES = {"fps":(15,90),"area_x":(0,1),"area_y":(0,1),"overlay_seconds":(1,10), "mouse_sensitivity": (.5, 2.5), "mouse_area": (.35, .9),
          "mouse_smoothing": (0., .95), "volume_step": (1, 20),
          "cad_step": (1, 20), "lsc_confidence": (.5, .99), "hold_ms": (150, 1200)}
CATEGORIES = ("Reseña", "Corrección de reconocimiento", "Soporte de entrenamiento",
              "Sugerencia", "Reporte de bug")
MAX_ATTACHMENT_BYTES = 30 * 1024 * 1024
MAX_TOTAL_BYTES = 60 * 1024 * 1024


# Resuelve la carpeta de datos del usuario separada del programa instalado.
def data_dir():
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "VisualControl"


# Valida valores contra tipos, intervalos y listas permitidas antes de aplicarlos.
def normalize_settings(raw):
    result = dict(DEFAULTS)
    if not isinstance(raw, dict):
        return result
    for key, default in DEFAULTS.items():
        value = raw.get(key, default)
        if key in CHOICES:
            if isinstance(value, str) and value in CHOICES[key]:
                result[key] = value
        elif key in RANGES:
            if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
                lo, hi = RANGES[key]
                value = min(hi, max(lo, value))
                result[key] = int(round(value)) if isinstance(default, int) else round(value, 3)
        elif type(value) is type(default):
            result[key] = value
    # La opción antigua se mantiene sincronizada para configuraciones previas.
    result['resume']=result['mouse_backend']=='normal'
    return result


# Lee preferencias persistidas y recupera valores iniciales si faltan.
def load_settings(folder=None):
    path = (folder or data_dir()) / "settings.json"
    try:
        raw=json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw,dict) and raw.get('click_layout')!=2 and raw.get('clicks')=='ring_middle':
            raw['clicks']='middle_ring'
        return normalize_settings(raw)
    except (OSError, ValueError):
        return dict(DEFAULTS)


# Serializa los datos en disco en un formato legible.
def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


# Persiste la configuración del usuario.
def save_settings(settings, folder=None):
    clean = normalize_settings(settings)
    write_json((folder or data_dir()) / "settings.json", clean)
    return clean


# Compone la descripción del fallo con los datos que se incluirán en el reporte.
def build_report(category, title, details, mode, rating=None):
    title, details = title.strip(), details.strip()
    if category not in CATEGORIES or not title or not details:
        raise ValueError("Selecciona una categoría y completa el título y la descripción.")
    if len(title) > 120 or len(details) > 5000:
        raise ValueError("Máximo 120 caracteres en el título y 5000 en la descripción.")
    if rating is not None and rating not in range(1, 6):
        raise ValueError("La valoración debe estar entre 1 y 5.")
    return {"category": category, "title": title, "details": details, "mode": str(mode),
            "rating": rating, "created_at": datetime.now(timezone.utc).isoformat(),
            "app_version": VERSION, "status": "local_draft"}


# Conserva una copia local que se puede revisar antes de compartirla.
def save_report(report, files=(), folder=None):
    paths = tuple(Path(p) for p in files)
    if len(paths) > 8:
        raise ValueError("Máximo ocho archivos por borrador.")
    sizes = []
    for p in paths:
        if not p.is_file():
            raise ValueError(f"No se puede leer: {p.name}")
        size = p.stat().st_size
        if size > MAX_ATTACHMENT_BYTES:
            raise ValueError(f"{p.name}: máximo 30 MB por archivo.")
        sizes.append(size)
    if sum(sizes) > MAX_TOTAL_BYTES:
        raise ValueError("Máximo 60 MB en total.")
    identifier = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:10]
    target = (folder or data_dir()) / "outbox" / identifier
    target.mkdir(parents=True, exist_ok=False)
    try:
        copied = []
        for i, p in enumerate(paths, 1):
            name = f"{i:02d}_{p.name}"
            (target / "attachments").mkdir(exist_ok=True)
            shutil.copyfile(p, target / "attachments" / name)
            # Rutas relativas solamente; nunca revelar la ruta privada de origen.
            copied.append("attachments/" + name)
        write_json(target / "report.json", {**report, "attachments": copied})
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return target


# Codifica el título y el cuerpo para abrir un formulario de GitHub Issues.
def issue_url(report):
    body = (f"Categoría: {report['category']}\nModo: {report['mode']}\n"
            f"Versión: {report['app_version']}\n"
            + (f"Valoración: {report['rating']}/5\n" if report["rating"] else "")
            + "\n" + report["details"])
    return "https://github.com/Guachi19/Visual_Control/issues/new?" + urlencode(
        {"title": report["title"], "body": body})
