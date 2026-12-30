# Documentación original de preferences.py.
"""Preferencias y borradores locales, sin telemetría ni credenciales."""
# Importa VERSION desde app.
from app import VERSION
# Carga json para usarlo en este ámbito.
import json
# Carga math para usarlo en este ámbito.
import math
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga shutil para usarlo en este ámbito.
import shutil
# Carga sys para usarlo en este ámbito.
import sys
# Carga uuid para usarlo en este ámbito.
import uuid
# Importa datetime, timezone desde datetime.
from datetime import datetime, timezone
# Importa urlencode desde urllib.parse.
from urllib.parse import urlencode


# Agrupa 24 entradas en un diccionario. Asigna el resultado a «DEFAULTS».
DEFAULTS = {
    # Guarda en la clave «'swap_hands'» el valor «False».
    "pointer_mode": "palm", "swap_hands": False,
    # Guarda en la clave «'mouse_backend'» el valor «'normal'».
    "mouse_backend": "normal",
    # Guarda en la clave «'mouse_sensitivity'» el valor «1.0».
    "mouse_sensitivity": 1.0,
    # Guarda en la clave «'mouse_area'» el valor «0.6».
    "mouse_area": 0.60,
    # Guarda en la clave «'mouse_smoothing'» el valor «0.3».
    "mouse_smoothing": 0.30,
    # Guarda en la clave «'resume'» el valor «True».
    "fps": 45, "area_x": .5, "area_y": .5, "resume": True,
    # Guarda en la clave «'overlay_seconds'» el valor «3».
    "dominant": "right", "clicks": "middle_ring", "click_layout": 2, "overlay_seconds": 3,
    # Guarda en la clave «'keyboard_auto'» el valor «True».
    "auto_updates": True, "lock_media": False, "keyboard_auto": True,
    # Guarda en la clave «'volume_step'» el valor «5».
    "volume_step": 5,
    # Guarda en la clave «'cad_step'» el valor «5».
    "cad_step": 5,
    # Guarda en la clave «'lsc_confidence'» el valor «0.75».
    "lsc_confidence": 0.75,
    # Guarda en la clave «'hold_ms'» el valor «450».
    "hold_ms": 450,
    # Guarda en la clave «'feedback'» el valor «'tone'».
    "feedback": "tone",
    # Guarda en la clave «'context_suggestions'» el valor «False».
    "context_suggestions": False,
    # Guarda en la clave «'close_hides'» el valor «True».
    "close_hides": True,
# Termina la expresión abierta en las líneas anteriores.
}
# Agrupa 5 entradas en un diccionario. Asigna el resultado a «CHOICES».
CHOICES = {"pointer_mode":{"palm","index"}, "dominant":{"right","left"}, "clicks":{"middle_ring","index_middle","ring_middle"}, "mouse_backend": {"normal", "tablet", "ink"}, "feedback": {"tone", "voice", "silent"}}
# Agrupa 11 entradas en un diccionario. Asigna el resultado a «RANGES».
RANGES = {"fps":(15,90),"area_x":(0,1),"area_y":(0,1),"overlay_seconds":(1,10), "mouse_sensitivity": (.5, 2.5), "mouse_area": (.35, .9),
          # Guarda en la clave «'volume_step'» el valor «(1, 20)».
          "mouse_smoothing": (0., .95), "volume_step": (1, 20),
          # Guarda en la clave «'hold_ms'» el valor «(150, 1200)».
          "cad_step": (1, 20), "lsc_confidence": (.5, .99), "hold_ms": (150, 1200)}
# Usa «('Reseña', 'Corrección de reconocimiento', 'Soporte de entrenamiento', 'Sugerencia', 'R…». Asigna el
# resultado a «CATEGORIES».
CATEGORIES = ("Reseña", "Corrección de reconocimiento", "Soporte de entrenamiento",
              # Continúa la expresión de preferences.py con «"Sugerencia", "Reporte de bug")».
              "Sugerencia", "Reporte de bug")
# Multiplica «30 * 1024» y «1024». Asigna el resultado a «MAX_ATTACHMENT_BYTES».
MAX_ATTACHMENT_BYTES = 30 * 1024 * 1024
# Multiplica «60 * 1024» y «1024». Asigna el resultado a «MAX_TOTAL_BYTES».
MAX_TOTAL_BYTES = 60 * 1024 * 1024


# data_dir — Resuelve la carpeta de datos del usuario separada del programa instalado.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → Path, os.environ.get, Path.home.
# Retornos explícitos → base / 'VisualControl'.
def data_dir():
    # Entra en esta rama si se cumple «sys.platform == 'win32'».
    if sys.platform == "win32":
        # Llama a «Path» con «os.environ.get('APPDATA', Path.home() / 'AppD…». Asigna el resultado a «base».
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Llama a «Path» con «os.environ.get('XDG_CONFIG_HOME', Path.home()…». Asigna el resultado a «base».
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    # Entrega «base / 'VisualControl'» al código que llamó a la función.
    return base / "VisualControl"


# normalize_settings — Valida valores contra tipos, intervalos y listas permitidas antes de aplicarlos.
# Parámetro raw → valores recibidos antes de validar.
# Llamadas directas según la ruta que se tome → dict, isinstance, DEFAULTS.items, raw.get, math.isfinite, min,
# max, int, round, type.
# Retornos explícitos → result.
def normalize_settings(raw):
    # Crea un diccionario con «DEFAULTS». Asigna el resultado a «result».
    result = dict(DEFAULTS)
    # Entra en esta rama si se cumple «not isinstance(raw, dict)».
    if not isinstance(raw, dict):
        # Entrega «result» al código que llamó a la función.
        return result
    # Recorre «DEFAULTS.items()» y asigna cada elemento a «(key, default)».
    for key, default in DEFAULTS.items():
        # Llama a «raw.get» con «key, default». Asigna el resultado a «value».
        value = raw.get(key, default)
        # Entra en esta rama si se cumple «key in CHOICES».
        if key in CHOICES:
            # Entra en esta rama si se cumple «isinstance(value, str) and value in CHOICES[key]».
            if isinstance(value, str) and value in CHOICES[key]:
                # Asigna a «result[key]» la referencia actual de «value».
                result[key] = value
        # Si las ramas anteriores fallaron, comprueba «key in RANGES».
        elif key in RANGES:
            # Entra en esta rama si se cumple «isinstance(value, (int, float)) and (not isinstance(value,
            # bool)) and math.isfinite(val…».
            if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
                # Lee de «RANGES» la selección «key». Asigna el resultado a «(lo, hi)».
                lo, hi = RANGES[key]
                # Selecciona el mínimo de «hi, max(lo, value)». Asigna el resultado a «value».
                value = min(hi, max(lo, value))
                # Elige «int(round(value))» si se cumple «isinstance(default, int)» y en otro caso usa
                # «round(value, 3)». Asigna el resultado a «result[key]».
                result[key] = int(round(value)) if isinstance(default, int) else round(value, 3)
        # Si las ramas anteriores fallaron, comprueba «type(value) is type(default)».
        elif type(value) is type(default):
            # Asigna a «result[key]» la referencia actual de «value».
            result[key] = value
    # La opción antigua se mantiene sincronizada para configuraciones previas.
    # Evalúa la comparación «result['mouse_backend'] == 'normal'». Asigna el resultado a «result['resume']».
    result['resume']=result['mouse_backend']=='normal'
    # Entrega «result» al código que llamó a la función.
    return result


# load_settings — Lee preferencias persistidas y recupera valores iniciales si faltan.
# Parámetro folder por defecto None → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → data_dir, json.loads, path.read_text, isinstance, raw.get,
# normalize_settings, dict.
# Retornos explícitos → normalize_settings(raw) o dict(DEFAULTS).
def load_settings(folder=None):
    # Forma la ruta «(folder or data_dir()) / 'settings.json'». Asigna el resultado a «path».
    path = (folder or data_dir()) / "settings.json"
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Interpreta el texto JSON mediante «json.loads» con «path.read_text(encoding='utf-8')». Asigna el
        # resultado a «raw».
        raw=json.loads(path.read_text(encoding="utf-8"))
        # Entra en esta rama si se cumple «isinstance(raw, dict) and raw.get('click_layout') != 2 and
        # (raw.get('clicks') == 'ring_…».
        if isinstance(raw,dict) and raw.get('click_layout')!=2 and raw.get('clicks')=='ring_middle':
            # Asigna «'middle_ring'» a «raw['clicks']».
            raw['clicks']='middle_ring'
        # Llama a «normalize_settings» con «raw» y devuelve el resultado.
        return normalize_settings(raw)
    # Atiende «(OSError, ValueError)» en esta rama.
    except (OSError, ValueError):
        # Crea un diccionario con «DEFAULTS» y devuelve el resultado.
        return dict(DEFAULTS)


# write_json — Serializa los datos en disco en un formato legible.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro data → datos de entrada.
# Llamadas directas según la ruta que se tome → path.parent.mkdir, path.with_name, uuid.uuid4, tmp.write_text,
# json.dumps, tmp.replace, tmp.unlink.
# Al terminar normalmente devuelve None.
def write_json(path, data):
    # Crea el directorio que recibirá los archivos mediante «path.parent.mkdir» con «parents=True,
    # exist_ok=True».
    path.parent.mkdir(parents=True, exist_ok=True)
    # Llama a «path.with_name» con «path.name + '.' + uuid.uuid4().hex + '.tmp'». Asigna el resultado a «tmp».
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Guarda texto en disco mediante «tmp.write_text» con «json.dumps(data, ensure_ascii=False, indent=2),
        # encoding='utf-8'».
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        # Llama a «tmp.replace» con «path».
        tmp.replace(path)
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Llama a «tmp.unlink» con «missing_ok=True».
        tmp.unlink(missing_ok=True)


# save_settings — Persiste la configuración del usuario.
# Parámetro settings → ajustes de la aplicación.
# Parámetro folder por defecto None → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → normalize_settings, write_json, data_dir.
# Retornos explícitos → clean.
def save_settings(settings, folder=None):
    # Llama a «normalize_settings» con «raw ← settings». Asigna el resultado a «clean».
    clean = normalize_settings(settings)
    # Llama a «write_json» con «path ← (folder or data_dir()) / 'settings.json', data ← clean».
    write_json((folder or data_dir()) / "settings.json", clean)
    # Entrega «clean» al código que llamó a la función.
    return clean


# build_report — Compone la descripción del fallo con los datos que se incluirán en el reporte.
# Parámetro category → tipo de informe.
# Parámetro title → título que se muestra.
# Parámetro details → descripción aportada por el usuario.
# Parámetro mode → modo de trabajo.
# Parámetro rating por defecto None → valoración del usuario.
# Llamadas directas según la ruta que se tome → title.strip, details.strip, ValueError, len, range, str,
# datetime.now(timezone.utc).isoformat, datetime.now.
# Retornos explícitos → {'category': category, 'title': title, 'details': details, 'mode': str(mode),
# 'rating':…
def build_report(category, title, details, mode, rating=None):
    # Usa «(title.strip(), details.strip())». Asigna el resultado a «(title, details)».
    title, details = title.strip(), details.strip()
    # Entra en esta rama si se cumple «category not in CATEGORIES or not title or (not details)».
    if category not in CATEGORIES or not title or not details:
        # Interrumpe el flujo y comunica «ValueError('Selecciona una categoría y completa el título y la
        # descripción.')».
        raise ValueError("Selecciona una categoría y completa el título y la descripción.")
    # Entra en esta rama si se cumple «len(title) > 120 or len(details) > 5000».
    if len(title) > 120 or len(details) > 5000:
        # Interrumpe el flujo y comunica «ValueError('Máximo 120 caracteres en el título y 5000 en la
        # descripción.')».
        raise ValueError("Máximo 120 caracteres en el título y 5000 en la descripción.")
    # Entra en esta rama si se cumple «rating is not None and rating not in range(1, 6)».
    if rating is not None and rating not in range(1, 6):
        # Interrumpe el flujo y comunica «ValueError('La valoración debe estar entre 1 y 5.')».
        raise ValueError("La valoración debe estar entre 1 y 5.")
    # Entrega «{'category': category, 'title': title, 'details': details, 'mode': str(mode), 'rating':…» al
    # código que llamó a la función.
    return {"category": category, "title": title, "details": details, "mode": str(mode),
            # Guarda en la clave «'created_at'» el valor «datetime.now(timezone.utc).isoformat()».
            "rating": rating, "created_at": datetime.now(timezone.utc).isoformat(),
            # Guarda en la clave «'status'» el valor «'local_draft'».
            "app_version": VERSION, "status": "local_draft"}


# save_report — Conserva una copia local que se puede revisar antes de compartirla.
# Parámetro report → informe que se procesa.
# Parámetro files por defecto () → archivos adjuntos al informe.
# Parámetro folder por defecto None → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → tuple, Path, len, ValueError, p.is_file, p.stat, sizes.append,
# sum, datetime.now().strftime, datetime.now, uuid.uuid4, data_dir, target.mkdir, enumerate, (target /
# 'attachments').mkdir, shutil.copyfile, copied.append, write_json, shutil.rmtree.
# Retornos explícitos → target.
def save_report(report, files=(), folder=None):
    # Construye una tupla a partir de «(Path(p) for p in files)». Asigna el resultado a «paths».
    paths = tuple(Path(p) for p in files)
    # Entra en esta rama si se cumple «len(paths) > 8».
    if len(paths) > 8:
        # Interrumpe el flujo y comunica «ValueError('Máximo ocho archivos por borrador.')».
        raise ValueError("Máximo ocho archivos por borrador.")
    # Usa «[]». Asigna el resultado a «sizes».
    sizes = []
    # Recorre «paths» y asigna cada elemento a «p».
    for p in paths:
        # Entra en esta rama si se cumple «not p.is_file()».
        if not p.is_file():
            # Interrumpe el flujo y comunica «ValueError(f'No se puede leer: {p.name}')».
            raise ValueError(f"No se puede leer: {p.name}")
        # Asigna a «size» la referencia actual de «p.stat().st_size».
        size = p.stat().st_size
        # Entra en esta rama si se cumple «size > MAX_ATTACHMENT_BYTES».
        if size > MAX_ATTACHMENT_BYTES:
            # Interrumpe el flujo y comunica «ValueError(f'{p.name}: máximo 30 MB por archivo.')».
            raise ValueError(f"{p.name}: máximo 30 MB por archivo.")
        # Agrega a «sizes» el valor «size». Llamadas de esta línea → sizes.append(size).
        sizes.append(size)
    # Entra en esta rama si se cumple «sum(sizes) > MAX_TOTAL_BYTES».
    if sum(sizes) > MAX_TOTAL_BYTES:
        # Interrumpe el flujo y comunica «ValueError('Máximo 60 MB en total.')».
        raise ValueError("Máximo 60 MB en total.")
    # Combina «datetime.now().strftime('%Y%m%d_%H%M%S') + '_'» y «uuid.uuid4().hex[:10]». Asigna el resultado
    # a «identifier».
    identifier = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:10]
    # Forma la ruta «(folder or data_dir()) / 'outbox' / identifier». Asigna el resultado a «target».
    target = (folder or data_dir()) / "outbox" / identifier
    # Crea el directorio que recibirá los archivos mediante «target.mkdir» con «parents=True, exist_ok=False».
    target.mkdir(parents=True, exist_ok=False)
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Usa «[]». Asigna el resultado a «copied».
        copied = []
        # Recorre «enumerate(paths, 1)» y asigna cada elemento a «(i, p)».
        for i, p in enumerate(paths, 1):
            # Forma el texto sustituyendo las expresiones entre llaves en «f'{i:02d}_{p.name}'». Asigna el
            # resultado a «name».
            name = f"{i:02d}_{p.name}"
            # Crea el directorio que recibirá los archivos mediante «(target / 'attachments').mkdir» con
            # «exist_ok=True».
            (target / "attachments").mkdir(exist_ok=True)
            # Copia el archivo al destino indicado mediante «shutil.copyfile» con «p, target / 'attachments' /
            # name».
            shutil.copyfile(p, target / "attachments" / name)
            # Rutas relativas solamente; nunca revelar la ruta privada de origen.
            # Agrega a «copied» el valor «'attachments/' + name». Llamadas de esta línea →
            # copied.append('attachments/' + name).
            copied.append("attachments/" + name)
        # Llama a «write_json» con «path ← target / 'report.json', data ← {**report, 'attachments': copied}».
        write_json(target / "report.json", {**report, "attachments": copied})
    # Atiende «Exception» en esta rama.
    except Exception:
        # Llama a «shutil.rmtree» con «target, ignore_errors=True».
        shutil.rmtree(target, ignore_errors=True)
        # Vuelve a propagar el error recibido.
        raise
    # Entrega «target» al código que llamó a la función.
    return target


# issue_url — Codifica el título y el cuerpo para abrir un formulario de GitHub Issues.
# Parámetro report → informe que se procesa.
# Llamadas directas según la ruta que se tome → urlencode.
# Retornos explícitos → 'https://github.com/Guachi19/Visual_Control/issues/new?' + urlencode({'title':
# report['…
def issue_url(report):
    # Combina «f"Categoría: {report['category']}\nModo: {report['mode']}\nVersión: {report['app_versio…» y
    # «report['details']». Asigna el resultado a «body».
    body = (f"Categoría: {report['category']}\nModo: {report['mode']}\n"
            # Continúa la expresión de issue_url con «f"Versión: {report['app_version']}\n"».
            f"Versión: {report['app_version']}\n"
            # Continúa la expresión de issue_url con «+ (f"Valoración: {report['rating']}/5\n" if
            # report["rating"] else…».
            + (f"Valoración: {report['rating']}/5\n" if report["rating"] else "")
            # Continúa la expresión de issue_url con «+ "\n" + report["details"])».
            + "\n" + report["details"])
    # Entrega «'https://github.com/Guachi19/Visual_Control/issues/new?' + urlencode({'title': report['…» al
    # código que llamó a la función.
    return "https://github.com/Guachi19/Visual_Control/issues/new?" + urlencode(
        # Pasa «{'title': report['title'], 'body': body}» a «urlencode».
        {"title": report["title"], "body": body})
