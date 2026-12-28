# Visual Control

Prototipo de interacción por visión artificial en Python. El repositorio separa el motor de manos, las funcionalidades, el entrenamiento y la futura interfaz.

## Ejecutar lo que ya existe

Desde la raíz del repositorio, con el entorno Python y las dependencias instaladas:

```powershell
python main.py --help
python main.py mouse
python main.py letras-numeros
python main.py lsc
python main.py numeros
python main.py dos-manos
```

Los modos se ejecutan por separado; el lanzador **no** es aún la aplicación gráfica integrada. El modo mouse actual utiliza Win32 y requiere Windows.

## Datos y entrenamiento

```powershell
python main.py capturar-lsc
python main.py entrenar-lsc
python -m training.auditar_lsc --holdout
```

El CSV original está en `training/datasets/datos_lsc.csv`. Los modelos existentes están en `models/`. La captura y el entrenamiento usan el mismo esquema de 63 características. La evaluación aleatoria actual puede sobreestimar la precisión si hay muestras consecutivas de la misma sesión; no debe utilizarse como validación independiente del producto.

## Pruebas offline

```powershell
python -m unittest discover -s tests -v
python -m compileall -q core application training experiments tests main.py
```

Las pruebas offline no necesitan cámara; sí requieren NumPy. Las pruebas con hardware y gestos deben realizarse en Windows.

## Estructura

- `core/`: cámara, MediaPipe y rutas centrales.
- `application/`: escritorio, LSC y espacios reservados para CAD y multimedia.
- `training/`: captura, esquema, dataset y entrenamiento.
- `models/`: modelos de inferencia.
- `app/`: futura interfaz y empaquetado.
- `website/`: futuro sitio de descarga.
- `experiments/`: pruebas manuales de cámara y manos.
- `tests/`: pruebas automatizadas.
- `docs/`: planificación y decisiones.

Para preparar una publicación descargable se incluirán únicamente módulos de ejecución, recursos y modelos necesarios; no datasets, experimentos ni código de entrenamiento.

Consulta [la auditoría inicial de LSC](docs/AUDITORIA_LSC.md) y [el plan de v0.1.0](docs/ROADMAP_v0.1.0.md).
