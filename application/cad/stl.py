# Documentación original de stl.py.
"""Lee STL de forma local y devuelve una malla de visualización simplificada."""
# Importa Path desde pathlib.
from pathlib import Path
# Carga struct para usarlo en este ámbito.
import struct
# Carga re para usarlo en este ámbito.
import re
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Multiplica «50 * 1024» y «1024». Asigna el resultado a «MAX_BYTES».
MAX_BYTES = 50 * 1024 * 1024
# Llama a «re.compile» con «b'^\\s*vertex\\s+(\\S+)\\s+(\\S+)\\s+(\\S+)\\…, re.M | re.I». Asigna el resultado
# a «VERTEX».
VERTEX = re.compile(rb"^\s*vertex\s+(\S+)\s+(\S+)\s+(\S+)\s*$",re.M|re.I)

# read_stl — Lee triángulos STL distinguiendo la representación binaria de la textual.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro max_triangles por defecto 2500 → límite de caras de la malla.
# Llamadas directas según la ruta que se tome → Path, path.stat, ValueError, path.read_bytes, len,
# struct.unpack_from, np.dtype, np.frombuffer, VERTEX.findall, np.asarray(matches, dtype=np.float32).reshape,
# np.asarray, np.isfinite(all_vertices).all, np.isfinite, all_vertices.min(axis=(0, 1)).astype,
# all_vertices.min, all_vertices.max(axis=(0, 1)).astype, all_vertices.max, float, np.max, np.linspace, min,
# ((all_vertices[idx].astype(np.float64) - (lo + hi) / 2) / radius).astype, all_vertices[idx].astype.
# Retornos explícitos → (mesh, count).
def read_stl(path, max_triangles=2500):
    # Llama a «Path» con «path». Asigna el resultado a «path».
    path=Path(path)
    # Entra en esta rama si se cumple «max_triangles < 1 or path.stat().st_size > MAX_BYTES».
    if max_triangles<1 or path.stat().st_size>MAX_BYTES:
        # Interrumpe el flujo y comunica «ValueError('STL supera el límite del visor (50 MB).')».
        raise ValueError("STL supera el límite del visor (50 MB).")
    # Lee el archivo como bytes mediante «path.read_bytes». Asigna el resultado a «raw».
    raw=path.read_bytes()
    # Elige «struct.unpack_from('<I', raw, 80)[0]» si se cumple «len(raw) >= 84» y en otro caso usa «0».
    # Asigna el resultado a «count».
    count=struct.unpack_from("<I",raw,80)[0] if len(raw)>=84 else 0
    # Entra en esta rama si se cumple «count and 84 + 50 * count == len(raw)».
    if count and 84+50*count==len(raw):
        # Llama a «np.dtype» con «[('normal', '<f4', 3), ('vertices', '<f4', (3…». Asigna el resultado a
        # «record».
        record=np.dtype([("normal","<f4",3),("vertices","<f4",(3,3)),("attribute","<u2")])
        # Lee de «np.frombuffer(raw, dtype=record, offset=84, count=count)» la selección «'vertices'». Asigna
        # el resultado a «all_vertices».
        all_vertices=np.frombuffer(raw,dtype=record,offset=84,count=count)["vertices"]
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Llama a «VERTEX.findall» con «raw». Asigna el resultado a «matches».
        matches=VERTEX.findall(raw)
        # Entra en esta rama si se cumple «not matches or len(matches) % 3».
        if not matches or len(matches)%3:
            # Interrumpe el flujo y comunica «ValueError('STL inválido o formato no compatible.')».
            raise ValueError("STL inválido o formato no compatible.")
        # Reorganiza las dimensiones sin cambiar el orden de las muestras mediante «np.asarray(matches,
        # dtype=np.float32).reshape» con «-1, 3, 3». Asigna el resultado a «all_vertices».
        all_vertices=np.asarray(matches,dtype=np.float32).reshape(-1,3,3)
        # Cuenta los elementos mediante «len» con «all_vertices». Asigna el resultado a «count».
        count=len(all_vertices)
    # Entra en esta rama si se cumple «not np.isfinite(all_vertices).all()».
    if not np.isfinite(all_vertices).all():
        # Interrumpe el flujo y comunica «ValueError('El STL contiene coordenadas inválidas.')».
        raise ValueError("El STL contiene coordenadas inválidas.")
    # Convierte el tipo de los elementos del arreglo mediante «all_vertices.min(axis=(0, 1)).astype» con
    # «np.float64». Asigna el resultado a «lo».
    lo=all_vertices.min(axis=(0,1)).astype(np.float64)
    # Convierte el tipo de los elementos del arreglo mediante «all_vertices.max(axis=(0, 1)).astype» con
    # «np.float64». Asigna el resultado a «hi».
    hi=all_vertices.max(axis=(0,1)).astype(np.float64)
    # Interpreta el valor como número de punto flotante mediante «float» con «np.max(hi - lo)». Asigna el
    # resultado a «radius».
    radius=float(np.max(hi-lo))
    # Entra en esta rama si se cumple «radius <= 0». Interrumpe el flujo y comunica «ValueError('STL sin
    # dimensiones.')».
    if radius<=0:raise ValueError("STL sin dimensiones.")
    # Llama a «np.linspace» con «0, count - 1, min(count, max_triangles), dtype=int». Asigna el resultado a
    # «idx».
    idx=np.linspace(0,count-1,min(count,max_triangles),dtype=int)
    # Convierte el tipo de los elementos del arreglo mediante «((all_vertices[idx].astype(np.float64) - (lo +
    # hi) / 2) / radius).astype» con «np.float32». Asigna el resultado a «mesh».
    mesh=((all_vertices[idx].astype(np.float64)-(lo+hi)/2)/radius).astype(np.float32)
    # Entrega «(mesh, count)» al código que llamó a la función.
    return mesh,count
