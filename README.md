# Visual Control

Control gestual de Windows con webcam o cámara Android. El [instalador de Windows x64](docs/RELEASE_0.1.1.md) incluye Mouse, Multimedia y Teclado. [Vincular Android](CELULAR.md). La escritura LSC está disponible en desarrollo con los pesos locales.

## Guía y actualizaciones

Abre **Visual_Control.bat** desde esta rama y pulsa **Guía**. En Multimedia se abre el submodo seleccionado. **Modo oculto** oculta la ventana real y **V + V** o **Ctrl + Alt + V** permiten recuperarla. Los ejemplos interactivos son locales. Los gestos de cámara siguen activos.

**Ajustes → Buscar actualizaciones** consulta el canal estable. La aplicación funciona sin Internet después de instalar sus dependencias. [Cómo preparar una actualización](docs/ACTUALIZACIONES.md). Solo hay una consulta automática al abrir la aplicación con Internet. Para consultar después, usa el botón de búsqueda manual.

## Probar Visual Control 0.1.1 en Windows

En la rama App abre **Visual_Control.bat** con tu entorno .venv. Se instalarán las dependencias necesarias en el primer arranque. La interfaz usa HTML, CSS y JavaScript. El lanzador de desarrollo usa WebView2 y el instalador usa el mismo anfitrión WebView2 con un entorno privado. Tauri se conserva como alternativa experimental.

[Guía de gestos y controles](app/README.md) · [Peso de modelos y compilación](docs/RELEASE_0.1.1.md)

En **Mouse → Cursor** elige **Lineal** para retomar el último punto, **Tableta** para saltar al punto de entrada o **Dibujo** para trazar con el puño cerrado. **Ver clics** muestra los contadores mientras controlas Windows.

Mantén la V con la mano de control y usa M, D, T o L para Mouse, Multimedia, Teclado o LSC. Usa V + V para recuperar la ventana y V + P para pausar. El objetivo predeterminado es 45 FPS.

## Banco de pruebas de desarrollo

En Windows, haz doble clic en **testing_modules.bat**. Si existe un entorno virtual `.venv`, el lanzador lo usa automáticamente. También puedes abrir `testing_modules.py` desde VS Code con el intérprete de tu entorno.

Desde PowerShell, en la raíz:

```powershell
.\.venv\Scripts\python.exe testing_modules.py
```

El selector muestra 13 opciones. La opción 13 abre el panel de clics de la app y controla Windows en tiempo real. Selecciona con el mouse, doble clic, escribe el número o el identificador y pulsa Enter. Cada prueba se ejecuta en un proceso con el mismo intérprete del selector, y la salida y errores aparecen en el panel. Se permite una sola prueba a la vez para evitar que varios procesos abran la cámara. Pulsa Q dentro de la ventana de cámara para volver al selector.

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
| `models/` | Modelos entrenados que utilizan la ejecución y entrenamiento. |
| `experiments/` | Pruebas manuales de cámara y detección de manos. |
| `tests/` | Pruebas automáticas offline y del selector. |
| `app/` | Control de ventanas y conexión entre interfaz y motor. |
| `website/` | Futura web de descarga y tutoriales. |
| `docs/` | Auditorías, planificación y documentación. |
| `.vscode/` | Ajustes de desarrollo de Visual Studio Code. |

## Inventario de archivos

**Original** = material que existía en main antes de la reorganización (movido/adaptado cuando es necesario). **Nuevo** = archivo incorporado en la rama de reorganización. Se conservaron los dos modelos binarios y el CSV original sin cambiar sus bytes.

| Archivo actual | Origen | Qué hace |
|---|---|---|
| `main.py` | Nuevo | Lanza un módulo por nombre, sin cargar el resto de dependencias. |
| `testing_modules.py` | Nuevo | Selector gráfico y terminal de 12 pruebas; ejecuta módulos en subprocesos y muestra resultados. |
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
| `training/datasets/datos_lsc.csv` | Original | Dataset de landmarks y etiquetas LSC (9.420 filas en la auditoría inicial). |
| `models/hand_landmarker.task` | Original | Modelo preentrenado MediaPipe para detectar manos y landmarks. |
| `models/lsc_knn.npz` | Original | Archivo de características y etiquetas del clasificador LSC. |
| `experiments/prueba_camara.py` | Original | Comprueba que sea posible abrir la cámara. |
| `experiments/detectar_mano.py` | Original | Ejemplo básico de detección de una mano. |
| `experiments/detectar_dos_manos.py` | Original | Ejemplo de detección de ambas manos y lateralidad. |
| `tests/test_core.py` | Nuevo | Pruebas de rutas, importaciones, normalización, clasificación y entrenamiento offline. |
| `tests/test_testing_modules.py` | Nuevo | Pruebas del selector, búsqueda por nombre/número e intérprete correcto. |
| `app/README.md` | Nuevo | Guía de la interfaz y los gestos. |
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

## Pruebas offline

```powershell
python -m unittest discover -s tests -v
python -m compileall -q core application training experiments tests main.py testing_modules.py
```

Las pruebas offline no necesitan cámara; sí requieren NumPy. Las pruebas con hardware y gestos deben realizarse en Windows.

## Publicación

Para preparar una versión descargable se incluirán únicamente módulos de ejecución, recursos y modelos necesarios; no datasets, experimentos, selector de desarrollo ni código de entrenamiento.

Consulta [la auditoría inicial de LSC](docs/AUDITORIA_LSC.md) y [el plan de v0.1.0](docs/ROADMAP_v0.1.0.md).

