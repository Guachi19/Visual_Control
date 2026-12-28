# Visual Control

Prototipo de interacción por visión artificial en Python. Utiliza una cámara y MediaPipe para reconocer manos y distribuir sus resultados a módulos independientes. El objetivo de la v0.1.0 es una aplicación descargable; todavía no es una versión publicada.

## Banco de pruebas (recomendado)

En Windows, haz doble clic en **testing_modules.bat**. Si existe un entorno virtual `.venv`, el lanzador lo usa automáticamente. También puedes abrir `testing_modules.py` desde VS Code con el intérprete de tu entorno.

Desde PowerShell, en la raíz:

```powershell
.\.venv\Scripts\python.exe testing_modules.py
```

El selector muestra 14 opciones. Selecciona con el mouse, doble clic, escribe el número o el identificador y pulsa Enter. Cada prueba se ejecuta en un proceso con el mismo intérprete del selector, y la salida y errores aparecen en el panel. Se permite una sola prueba a la vez para evitar que varios procesos abran la cámara. Pulsa Q dentro de la ventana de cámara para volver al selector.

El entrenamiento y la captura requieren confirmación, porque escriben el modelo o dataset. Para usar el menú en consola si no hay Tkinter, añade `--terminal`. Con `--list` solo se imprimen las opciones.

## Ejecutar módulos por línea de comandos

Activa primero tu entorno de Python:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py --help
python main.py mouse
python main.py letras-numeros
python main.py lsc
python main.py numeros
python main.py dos-manos
```

No ejecutes directamente archivos internos como `core/detector_comun.py`: el punto de entrada es `testing_modules.py` o `main.py`. Si no puedes activar el entorno, utiliza `.\.venv\Scripts\python.exe main.py mouse`.

Los modos se ejecutan por separado; el banco de pruebas **no** es todavía la interfaz de usuario final. El modo mouse actual utiliza Win32 y requiere Windows.

## Directorios

| Carpeta | Contenido |
|---|---|
| `core/` | Motor común: captura de cámara, detección MediaPipe y rutas de recursos. |
| `application/` | Módulos de ejecución de la aplicación, independientes del entrenamiento. |
| `application/desktop/` | Gestos y acciones de escritorio, incluyendo mouse. |
| `application/lsc/` | Clasificador de letras y números, y control de sus modos. |
| `application/cad/` | Espacio reservado para visor STL y adaptadores CAD; aún sin implementación. |
| `application/multimedia/` | Espacio reservado para control multimedia; aún sin implementación. |
| `training/` | Captura, esquema del CSV, auditoría y entrenamiento LSC. |
| `training/datasets/` | Dataset bruto de entrenamiento, excluido del instalador. |
| `training/importers/` | Importadores reproducibles de datasets externos. |
| `models/` | Modelos entrenados que utilizan la ejecución y entrenamiento. |
| `experiments/` | Pruebas manuales de cámara y detección de manos. |
| `tests/` | Pruebas automáticas offline y del selector. |
| `app/` | Futura interfaz gráfica de usuario y empaquetado Windows. |
| `website/` | Futura web de descarga y tutoriales. |
| `docs/` | Auditorías, planificación y documentación. |
| `.vscode/` | Ajustes de desarrollo de Visual Studio Code. |

## Inventario de archivos

**Original** = material que existía en main antes de la reorganización (movido/adaptado cuando es necesario). **Nuevo** = archivo incorporado en la rama de reorganización. Se conservaron los dos modelos binarios y el CSV original sin cambiar sus bytes.

| Archivo actual | Origen | Qué hace |
|---|---|---|
| `main.py` | Nuevo | Lanza un módulo por nombre, sin cargar el resto de dependencias. |
| `testing_modules.py` | Nuevo | Selector gráfico y terminal de 14 pruebas; ejecuta módulos en subprocesos y muestra resultados. |
| `testing_modules.bat` | Nuevo | Abre el selector con doble clic en Windows, usando `.venv` si existe. |
| `core/detector_comun.py` | Original | Abre/cierra la cámara, espeja la imagen, ejecuta MediaPipe y entrega cada frame al módulo seleccionado. |
| `core/paths.py` | Nuevo | Centraliza las rutas absolutas del proyecto, modelos y dataset. |
| `application/desktop/gestos1.py` | Original | Interpreta mano izquierda: porcentaje, abierta/cerrada, flechas y control de cursor/clics en Windows. |
| `application/lsc/lsc.py` | Original (`LSC.py`) | Dibuja la mano derecha y reconoce la letra estática mediante el clasificador. |
| `application/lsc/lsc_clasificador.py` | Original | Normalización de los 21 puntos (63 coordenadas) y clasificación 1-NN. |
| `application/lsc/numeros.py` | Original | Interpreta cinco dedos extendidos como cinco bits (0–31). |
| `application/lsc/letras_numeros.py` | Original | Alterna el procesamiento LSC y numérico según los gestos y permite cerrar con Q. |
| `training/capturar_lsc.py` | Original | Captura ejemplos etiquetados y guarda landmarks y confianza en el CSV. |
| `training/entrenar_lsc.py` | Original | Valida datos, evalúa mediante partición aleatoria y escribe el modelo NPZ. |
| `training/dataset.py` | Nuevo | Define la ruta y columnas compartidas por captura, entrenamiento y auditoría. |
| `training/auditar_lsc.py` | Nuevo | Revisa distribución, filas inválidas, duplicados y evaluación ordinal 1-NN opcional. |
| `training/importers/lsc70.py` | Nuevo | Verifica LSC70AN, agrupa seis fotogramas y exporta landmarks por participante. |
| `training/importers/__init__.py` | Nuevo | Declara el paquete de importadores. |
| `training/datasets/datos_lsc.csv` | Original | Dataset de landmarks y etiquetas LSC (9.420 filas en la auditoría inicial). |
| `models/hand_landmarker.task` | Original | Modelo preentrenado MediaPipe para detectar manos y landmarks. |
| `models/lsc_knn.npz` | Original | Archivo de características y etiquetas del clasificador LSC. |
| `experiments/prueba_camara.py` | Original | Comprueba que sea posible abrir la cámara. |
| `experiments/detectar_mano.py` | Original | Ejemplo básico de detección de una mano. |
| `experiments/detectar_dos_manos.py` | Original | Ejemplo de detección de ambas manos y lateralidad. |
| `tests/test_core.py` | Nuevo | Pruebas de rutas, importaciones, normalización, clasificación y entrenamiento offline. |
| `tests/test_testing_modules.py` | Nuevo | Pruebas del selector, búsqueda por nombre/número e intérprete correcto. |
| `tests/test_lsc70_importer.py` | Nuevo | Pruebas de nombres, orden, secuencias incompletas, partición y exportación NPZ. |
| `app/README.md` | Nuevo | Estado y objetivo de la futura interfaz gráfica/instalador. |
| `website/README.md` | Nuevo | Estado y objetivo del futuro sitio público. |
| `docs/ROADMAP_v0.1.0.md` | Nuevo | Plan de funcionalidades, integración, empaquetado y publicación. |
| `docs/AUDITORIA_LSC.md` | Nuevo | Resultados y limitaciones de la auditoría inicial del dataset. |
| `requirements.txt` | Original | Dependencias Python registradas antes del refactor; pendiente de depuración para distribución. |
| `.gitignore` | Original, ampliado | Excluye entorno virtual, cachés y salidas de construcción. |
| `.vscode/settings.json` | Original | Configuración local del editor. |
| `README.md` | Nuevo | Guía principal e inventario del repositorio. |

Los archivos `__init__.py` de `core/`, `application/`, `application/desktop/`, `application/lsc/`, `application/cad/`, `application/multimedia/`, `training/`, `experiments/` y `tests/` definen paquetes de Python y documentan su propósito. Son nuevos y no abren la cámara ni cargan modelos al importar el paquete.

## Datos y entrenamiento

Desde el selector, utiliza Capturar ejemplos LSC, Entrenar clasificador LSC, Auditar dataset o Evaluación ordinal. También se pueden ejecutar directamente:

```powershell
python main.py capturar-lsc
python main.py entrenar-lsc
python -m training.auditar_lsc --holdout
```

El CSV original está en `training/datasets/datos_lsc.csv`. Los modelos existentes están en `models/`. La captura y el entrenamiento usan el mismo esquema de 63 características. La evaluación aleatoria actual puede sobreestimar la precisión si hay muestras consecutivas de la misma sesión; la evaluación ordinal tampoco sustituye una validación con personas y sesiones independientes.

## Importar LSC70 (Training)

Descarga [LSC70 v2](https://data.mendeley.com/datasets/9ssyn8tff5/2) y deja la carpeta `LSC70` con sus tres subcarpetas en `training/datasets/raw/LSC70/`. No subas las imágenes ni las salidas al repositorio. El importador también detecta `LSC70` en la raíz o directamente en `training/datasets/`.

En el banco de pruebas, ejecuta primero **Verificar carpeta LSC70**, luego **Importar landmarks LSC70**. Por consola:

```powershell
.\.venv\Scripts\python.exe -m training.importers.lsc70 --scan-only
.\.venv\Scripts\python.exe -m training.importers.lsc70
```

El importador procesa únicamente `LSC70AN` para evitar duplicar las capturas recortadas de `LSC70ANH`; `LSC70W` se reserva para vocabulario. Escribe `training/datasets/processed/lsc70_an.npz` y `lsc70_an.json`. No cambia `datos_lsc.csv` ni `models/lsc_knn.npz`. Consulta [el esquema y limitaciones](docs/IMPORTAR_LSC70.md).

## Pruebas offline

```powershell
python -m unittest discover -s tests -v
python -m compileall -q core application training experiments tests main.py testing_modules.py
```

Las pruebas offline no necesitan cámara; sí requieren NumPy. Las pruebas con hardware y gestos deben realizarse en Windows.

## Publicación

Para preparar una versión descargable se incluirán únicamente módulos de ejecución, recursos y modelos necesarios; no datasets, experimentos, selector de desarrollo ni código de entrenamiento.

Consulta [la auditoría inicial de LSC](docs/AUDITORIA_LSC.md) y [el plan de v0.1.0](docs/ROADMAP_v0.1.0.md).

## Entrenamiento nocturno (Training)

En `testing_modules.bat` selecciona **15 — Entrenamiento nocturno (4 h)**, o ejecuta:

```powershell
.\.venv\Scripts\python.exe -m training.overnight --hours 4
```

La cola importa LSC70AN si no existe el NPZ, audita detecciones, verifica que ningún participante esté en dos particiones, y compara centroide, k-NN y ridge con varios hiperparámetros. Compara un vector estático (sin las letras dinámicas) y uno temporal (seis fotogramas ordenados, desplazamiento de muñeca y máscara de detección). Elige por F1 macro de validación y evalúa únicamente los ganadores en test. No necesita GPU ni nuevos paquetes aparte de los del proyecto. Limita los hilos BLAS a dos, sin imponer un límite absoluto de RAM.

Resultados locales en `training/runs/overnight_.../`: `status.json`, `benchmark.json`, logs por etapa y hasta dos candidatos `*_candidate.npz`. No se modifica `models/lsc_knn.npz`. Los candidatos aún no se pueden usar directamente en el modo de cámara.

El límite de cuatro horas es máximo, no una duración obligatoria. Si termina antes no sigue trabajando artificialmente. Mantén el equipo conectado, sin suspensión y no ejecutes simultáneamente otra importación del mismo dataset. La ventana gráfica no permite terminar el supervisor a la fuerza para evitar dejar hijos huérfanos; para cancelar de forma manual inicia por PowerShell y usa Ctrl+C. Una importación interrumpida deberá reanudarse desde el comienzo.

| Archivo/carpeta | Contenido |
|---|---|
| `training/overnight.py` | Supervisor con límite global, logs y estado de cada fase. |
| `training/benchmark_lsc70.py` | Auditoría, características estáticas/temporales, comparación de modelos y métricas independientes. |
| `training/runs/` | Resultados privados locales; se excluyen de Git y del instalador. |
| `tests/test_lsc70_benchmark.py` | Pruebas sintéticas del benchmark, aislamiento de participantes y supervisor. |

Más adelante: validar en cámara real, entrenar un clasificador temporal recurrente o convolucional si los datos lo justifican, y preparar un importador separado para LSC70W. No se combinan los datos recortados ANH con AN como si fueran ejemplos independientes.

## Prueba en vivo de los modelos LSC70

Después de terminar la cola nocturna, abre `testing_modules.bat` y selecciona **16 — Probar LSC70 entrenado en cámara**. Equivalente:

```powershell
.\.venv\Scripts\python.exe -m training.live_lsc70
```

Busca la última ejecución `overnight_*` completa que contenga ambos candidatos. También puedes indicar `--run "training/runs/overnight_..."`. No vuelve a entrenar ni modifica el modelo original.

La ventana muestra las dos predicciones, alternativas, margen (diferencia de puntuación, no probabilidad calibrada), mano dominante y cantidad de cuadros válidos. Replica exactamente el preprocesamiento LSC70AN del benchmark: seis cuadros, normalización por palma, reflejo de la mano izquierda, desplazamiento de muñeca, interpolación de cuadros faltantes, y las medias y desviaciones originales. Por ahora es un prototipo sin rechazo de gestos ajenos a LSC. El modelo estático no incluye las letras dinámicas; para estas observa el temporal.

- **A/D:** cambia la letra objetivo. **ESPACIO:** inicia un ensayo; tras una breve preparación muestra HAZ AHORA. Mantén una postura estática o ejecuta el movimiento durante la ventana. Cada ensayo se registra una sola vez, incluso si no detecta la mano.
- **R:** limpia la ventana rodante. **Q:** sale de la cámara.
- N~ representa Ñ en la pantalla de OpenCV.
- `--sample-ms 240` (predeterminado) toma seis muestras separadas aproximadamente por 240 ms; puedes probar 80 o 400 ms para adaptar el ritmo. La duración exacta de las muestras originales no se conoce.

Haz varias repeticiones por letra y alterna distancia, iluminación y mano. Las pruebas individuales quedan en `training/runs/live_.../session.json`, con aciertos y fallos separados por modelo; no guardan imágenes ni vídeos. Un ensayo sin predicción cuenta como error, y una letra ausente del modelo no se incluye en su denominador. No equivalen a una evaluación poblacional de precisión.

- `application/lsc/lsc70_inference.py`: carga y ejecuta candidatos sin dataset; transforma las secuencias.
- `training/live_lsc70.py`: cámara de evaluación, selección y registro de ensayos.
- `tests/test_live_lsc70.py`: comprueba paridad de características y predicciones con el benchmark.

### Guía visual de letras

La opción 16 muestra un panel lateral con una referencia local de la letra objetivo: una foto para las estáticas y seis imágenes ordenadas en bucle para las dinámicas. A/D actualiza la referencia; al iniciar un ensayo, la animación se sincroniza con la ventana de captura. Se priorizan secuencias de entrenamiento del NPZ procesado con detecciones válidas y se recorta la mano manteniendo un encuadre común en el movimiento. Si falta el índice, se buscan secuencias de entrenamiento en el dataset bruto. Si no existe LSC70AN local, la prueba sigue funcionando sin referencia y muestra un aviso. Puedes indicar `--source "RUTA_A_LSC70"`. No se copian ni publican fotos. `training/lsc70_guide.py` implementa la selección de ejemplos, la animación y el panel; `tests/test_lsc70_guide.py` verifica el orden, las rutas, la selección y el respaldo sin dataset.

## Correcciones LSC70 y regresión Ridge

El antiguo capturador (opción 8) y entrenamiento 1-NN (opción 9) solo utilizan `datos_lsc.csv`, independiente de LSC70. No se borra ni se mezcla ese CSV con el entrenamiento nuevo.

- **17 — Capturar correcciones LSC70**: elige M (modo estático/temporal), A/D (recorrer letras) o Enter para escribir la etiqueta. [ representa Ñ. C o Espacio inicia una captura; se deben observar al menos cinco de seis muestras de la misma mano. Esc cancela y Q sale. En estático, mantiene la postura; en temporal, realiza el movimiento o mantén la postura si se trata de una letra estática. La guía incluye la animación y seis miniaturas numeradas para las letras dinámicas. Por defecto comienza en temporal H; las letras dinámicas no se pueden etiquetar como estáticas.
- **18 — Reentrenar Ridge con correcciones**: compara Ridge con distintos pesos para las correcciones y distintos coeficientes de regularización. Las capturas se usan exclusivamente en el train de su ruta; el val y test original de LSC70 por participante permanece intacto. Selecciona por recuperación media de las letras corregidas en validación, admitiendo hasta 0.03 puntos absolutos de pérdida F1 macro; si ninguna variante cumple, conserva el candidato anterior. El test se consulta solo después de seleccionar. Si una ruta no tiene capturas, se copia su candidato base sin modificarlo.
- **16 — Probar LSC70 entrenado en cámara**: carga la última ejecución completa (original o corregida), con posibilidad de volver a la base usando `--run "training/runs/overnight_..."`. Para un objetivo dinámico, el panel estático indica que no aplica.

Ejemplo por consola:

```powershell
.\.venv\Scripts\python.exe -m training.capturar_lsc70 --mode temporal --target h
.\.venv\Scripts\python.exe -m training.retrain_lsc70
.\.venv\Scripts\python.exe -m training.live_lsc70
```

Las capturas guardan únicamente coordenadas, máscaras, tamaños, etiqueta, modo y datos de sesión en archivos NPZ separados bajo `training/datasets/processed/lsc70_corrections/` (ignorado por Git). No se guardan fotos ni vídeos. Se generan candidatos aislados en `training/runs/corrected_.../` y un `correction_report.json` comparando la base y la versión corregida; no se sustituyen los modelos originales. Para H/K, captura ambas letras en temporal y repite con la misma velocidad y distintas sesiones; solo captura K en estático si quieres corregir esa ruta también. No se garantiza una mejora en cámara hasta probarla con ensayos nuevos.

- `training/lsc70_corrections.py`: esquema y almacenamiento de secuencias correctivas.
- `training/capturar_lsc70.py`: captura por modo y letra, con guía visual.
- `training/retrain_lsc70.py`: reentrenamiento Ridge, validación y protección de candidatos originales.
- `tests/test_lsc70_corrections.py`: pruebas offline de almacenamiento, selección de ruta y reentrenamiento.

### Retirar o recuperar una captura

En la opción 17, usa el botón **Eliminar última (Z)** o la tecla Z para retirar la última captura válida de la letra y el modo seleccionados, incluso de una sesión previa. **Restaurar (U)** recupera la última captura retirada de esa letra y modo. Los archivos retirados se mueven a `training/datasets/processed/lsc70_corrections/discarded/`, que no se consulta durante el entrenamiento. No se borran ni se editan LSC70, el CSV antiguo ni los modelos. El contador se actualiza inmediatamente. Durante un ensayo en curso, Esc cancela la captura sin guardarla; durante la edición de letras o un ensayo los botones de retirada no actúan. Cierra la cámara antes de actualizar el código.

## Estabilidad y optimización de señas dinámicas

Las opciones 16 y 17 usan ahora 240 ms entre muestras (seis cuadros durante aproximadamente 1,2 s). Las teclas **+/-** modifican el intervalo en pasos de 40 ms, entre 80 y 500 ms, antes del ensayo. Las capturas guardan el intervalo individual. La guía usa la misma duración.

En la opción 16, **TEMPORAL** es la lectura estabilizada y **raw** la salida instantánea del clasificador. Se requieren dos ventanas coincidentes por defecto. Una seña dinámica confirmada se retiene al detener el movimiento, aunque raw cambie. Se rearma tras detectar otro movimiento después de una pausa, un cambio de mano, pérdida de mano durante aproximadamente 0,65 s o R. La compuerta estima movimiento de muñeca y cambios de postura en unidades de palma; sus umbrales son iniciales y requieren validación en cámara. No usa la letra objetivo para decidir el resultado. Los ensayos de Espacio siguen evaluando el clasificador sin el filtro para que las métricas sean comparables. `--confirmations 1` permite probar una confirmación más rápida.

**19 — Optimizar modelo temporal LSC70** compara 27 configuraciones, usando solo la partición de entrenamiento y las capturas correctivas temporales. Evalúa características originales y derivadas de velocidad/trayectoria, deformaciones monotónicas del ritmo, mayor peso para G/H/J/Ñ/S/Z y una capa no lineal compacta RFF con Ridge. No necesita volver a extraer las imágenes ni instalar paquetes adicionales. Selecciona por F1 macro de las letras dinámicas en validación con hasta dos puntos porcentuales de pérdida de F1 global; si no supera a la base bajo ese criterio, conserva la base y guarda el mejor candidato experimental por separado. El modelo estático se copia intacto. Consulta `training/runs/temporal_.../temporal_report.json` para ver el antes/después por letra. La opción 16 carga la última ejecución completa y permite seleccionar una anterior con `--run`. Cuando exista un `temporal_experimental.npz`, se puede probar explícitamente mediante `--temporal-model "RUTA_AL_ARCHIVO"`.

```powershell
.\.venv\Scripts\python.exe -m training.optimize_temporal
.\.venv\Scripts\python.exe -m training.live_lsc70 --sample-ms 320
```

Los resultados de test son comparaciones sobre la partición fija previa, por lo que la comprobación definitiva requiere ensayos nuevos en cámara, idealmente con otros usuarios. Las variaciones de ritmo interpolan seis cuadros originales; no generan gestos nuevos ni garantizan una mejora. 

- `application/lsc/temporal_features.py`: características, Fourier aleatorias, compuerta temporal y deformación cronológica.
- `application/lsc/lsc70_inference.py`: compatibilidad con candidatos originales y esquema 2.
- `training/optimize_temporal.py`: búsqueda de modelos y métricas por letra.
- `tests/test_temporal_optimization.py`: pruebas de retención, rearme, transformación, inferencia y preservación de candidatos.
