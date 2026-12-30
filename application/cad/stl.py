"""Lee STL de forma local y devuelve una malla de visualización simplificada."""
from pathlib import Path
import struct
import re
import numpy as np

MAX_BYTES = 50 * 1024 * 1024
VERTEX = re.compile(rb"^\s*vertex\s+(\S+)\s+(\S+)\s+(\S+)\s*$",re.M|re.I)

# Lee triángulos STL distinguiendo la representación binaria de la textual.
def read_stl(path, max_triangles=2500):
    path=Path(path)
    if max_triangles<1 or path.stat().st_size>MAX_BYTES:
        raise ValueError("STL supera el límite del visor (50 MB).")
    raw=path.read_bytes()
    count=struct.unpack_from("<I",raw,80)[0] if len(raw)>=84 else 0
    if count and 84+50*count==len(raw):
        record=np.dtype([("normal","<f4",3),("vertices","<f4",(3,3)),("attribute","<u2")])
        all_vertices=np.frombuffer(raw,dtype=record,offset=84,count=count)["vertices"]
    else:
        matches=VERTEX.findall(raw)
        if not matches or len(matches)%3:
            raise ValueError("STL inválido o formato no compatible.")
        all_vertices=np.asarray(matches,dtype=np.float32).reshape(-1,3,3)
        count=len(all_vertices)
    if not np.isfinite(all_vertices).all():
        raise ValueError("El STL contiene coordenadas inválidas.")
    lo=all_vertices.min(axis=(0,1)).astype(np.float64)
    hi=all_vertices.max(axis=(0,1)).astype(np.float64)
    radius=float(np.max(hi-lo))
    if radius<=0:raise ValueError("STL sin dimensiones.")
    idx=np.linspace(0,count-1,min(count,max_triangles),dtype=int)
    mesh=((all_vertices[idx].astype(np.float64)-(lo+hi)/2)/radius).astype(np.float32)
    return mesh,count
