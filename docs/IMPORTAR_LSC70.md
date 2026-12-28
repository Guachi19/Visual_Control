# LSC70: importación local

Fuente: Jader Alejandro Muñoz Galindez, Leidy Verónica Villota Coral y Rubiel Vargas-Canas, *Speak in Colombian Sign Language: A Dynamic LSC70 Database*, v2, DOI 10.17632/9ssyn8tff5.2, CC BY 4.0 (https://data.mendeley.com/datasets/9ssyn8tff5/2). Artículo de referencia: https://doi.org/10.1016/j.dib.2024.111213.

## Entrada

```text
training/datasets/raw/LSC70/
├── LSC70AN/Per01/A/Per01A1.jpg ...
├── LSC70ANH/
└── LSC70W/
```

La ruta puede contener espacios y caracteres Unicode. Los nombres de carpeta son el identificador de participante y la etiqueta; no se adivinan etiquetas desconocidas. Se conservan únicamente secuencias completas con índices 0–5 o 1–6. Las imágenes no reconocidas y las secuencias incompletas se enumeran en el informe. El esquema se deriva de la documentación académica; revisar el informe de preflight para los nombres reales del dataset descargado.

```powershell
.\.venv\Scripts\python.exe -m training.importers.lsc70 --scan-only
.\.venv\Scripts\python.exe -m training.importers.lsc70
```

Opcional: `--source "C:\ruta\LSC70"` y `--output ruta.npz`. Para repetir una extracción existente, `--overwrite`. No se necesitan nuevas dependencias si el detector actual funciona (MediaPipe, OpenCV y NumPy).

## Salida (no distribuir ni publicar por defecto)

`training/datasets/processed/lsc70_an.npz` + informe `.json`.

| Campo | Forma | Significado |
|---|---|---|
| labels, participants, split, sequence_ids | N | Etiqueta original normalizada a minúsculas, ID de participante, partición y carpeta de secuencia. |
| frame_indices, image_paths | N × 6 | Orden original y rutas relativas a LSC70AN. |
| image_sizes | N × 6 × 2 | Ancho y alto del fotograma. |
| landmarks, world_landmarks | N × 6 × 2 × 21 × 3 | Coordenadas estimadas por MediaPipe, imagen espejada y coordenadas relativas 3D. |
| features | N × 6 × 2 × 63 | Características normalizadas con el mismo método del clasificador actual. |
| confidence, valid_mask | N × 6 × 2 | Confianza de lateralidad y presencia de landmarks válidos. |
| hand_slots | 2 | Der, Izq, con la misma convención del motor actual. |
| dynamic_alphabet | N | G, H, J, Ñ, S y Z marcadas para evaluación temporal. |

Las manos no detectadas se guardan como NaN y máscara falsa; no se inventan ni rellenan puntos. Las coordenadas relativas no son profundidad absoluta de cámara. La partición reproducible se hace por participante (~70/15/15, semilla 42), no por fotograma. No se combina LSC70AN con LSC70ANH porque son versiones de las mismas capturas; LSC70W se difiere. No se mezcla todavía con el CSV propio ni se reentrena ningún modelo.

## Estado

Comprobar la distribución y detección antes de entrenar. No considerar este dataset como validación de todos los usuarios o traducción conversacional. Para un modelo estático, excluir las señas temporales del entrenamiento estático; para uno dinámico, conservar el orden, la máscara y el movimiento relativo entre cuadros. Elegir hiperparámetros en validación, reservar test final por participante y documentar los errores por etiqueta.
