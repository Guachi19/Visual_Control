# Visual Control — App
Versión de interfaz 0.1.0-alpha. Carcasa de escritorio con Python y Tkinter. No necesita dependencias adicionales ni inicia la cámara. El motor de visión se integra posteriormente.

## Ejecutar

Desde la raíz del repo, doble clic en `Visual_Control.bat`, o en PowerShell:

```powershell
.\.venv\Scripts\python.exe -m app
```

El BAT usa `pythonw.exe` cuando está disponible, para no dejar una consola visible en segundo plano. Si hay un error de arranque, usa el comando PowerShell anterior para ver el diagnóstico.

La app arranca con Mouse **seleccionado**, no ejecutando clics reales. El banco de pruebas `testing_modules.bat` sigue disponible por separado.

## Modos

Mouse, Lengua de señas, Teclado, Espacio 3D, Multimedia y Reposo. Solo un modo puede quedar seleccionado. Reposo recuerda el último modo. Ocultar la ventana no cambia el modo.

### Atajos de Windows

| Atajo | Acción |
|---|---|
| Ctrl + Alt + V | Mostrar/ocultar la ventana |
| Ctrl + Alt + N | Siguiente modo |
| Ctrl + Alt + 0 | Pausar/reanudar |
| Ctrl + Alt + 1–5 | Mouse, LSC, teclado, CAD, multimedia |

Se registran atajos específicos con Win32; no hay monitor de teclas. Si Windows no concede Ctrl+Alt+V, la app se minimiza en lugar de quedar oculta sin recuperación. En otros sistemas los atajos son locales a la ventana. El botón **Salir** termina el proceso; cerrar la ventana la oculta si se habilitó esa preferencia y el atajo está disponible. En modo oculto no se refrescan tarjetas ni se renderiza una vista de cámara.

Los tonos y el aviso de voz del sistema se reproducen al cambiar de modo, incluso con la interfaz oculta. La voz usa System.Speech de Windows si está disponible, con respaldo de tono; no depende de internet ni de un modelo generativo externo.

## Configuración

La aplicación persiste configuración localmente: Windows en `%APPDATA%\VisualControl\settings.json`; otros sistemas en `~/.config/VisualControl/settings.json` (o XDG_CONFIG_HOME).

- Mouse normal/Windows Ink, sensibilidad, área útil, suavizado.
- Confianza LSC y tiempo de confirmación de gestos.
- Incrementos discretos de volumen y rotación CAD.
- Tono, voz o silencio; cierre a segundo plano; sugerencia contextual futura.

Los campos relacionados con el motor están guardados, pero todavía no modifican el detector, Windows Ink, CAD ni el mouse del SO. Tono/voz, cierre y compuerta de eventos sí se aplican en esta carcasa.

## Comunidad

Reseñas, correcciones de reconocimiento, soporte de entrenamiento, sugerencias y bugs. Se pueden adjuntar hasta 8 archivos (30 MB cada uno, 60 MB en total). **Guardar borrador** genera JSON y copia los adjuntos seleccionados a una carpeta local `outbox/`. No sube datos ni archivos.

**Abrir en GitHub** pregunta antes de abrir un nuevo issue con el título y texto; el usuario debe revisarlo, autenticarse si hace falta y publicarlo personalmente. Los adjuntos nunca se incluyen automáticamente. No compartas imágenes de terceros sin permiso.

## Integración futura

El contrato `VisualControl.post_gesture_command(command, monotonic_time)` recibe un comando ya reconocido por el detector en un hilo externo. `None` significa liberación. La compuerta `GestureGate` mantiene el gesto estable durante el tiempo configurado y no lo repite hasta soltarlo.

| Comando lógico | Evento |
|---|---|
| `control_bimanual` | Alternar visibilidad |
| `siguiente_modo` / `modo_anterior` | Recorrer estados |
| `reposo` | Pausar/reanudar |

No se ha definido aún qué postura exacta reconocerá el detector como control bimanual. Tampoco se ejecuta detección automática de la aplicación en primer plano. El futuro motor debe aplicar los cambios de modo y la configuración sin abrir una segunda instancia de MediaPipe.

## Inventario

- `state.py`: FSM y compuerta de comandos, independientes de Tkinter.
- `ui.py`: ventanas, modos, formularios y configuración.
- `preferences.py`: validación, configuración persistente y borradores.
- `platform_services.py`: atajos de Windows y feedback sonoro.
- `icons.py`: iconos PNG embebidos, sin dependencia de Pillow/SVG.
- `assets/`: SVG originales de [Lucide](https://lucide.dev), con licencia incluida.
- `__main__.py`: entrada `python -m app`.
- `../Visual_Control.bat`: arranque por doble clic.
- `../tests/test_app.py`: pruebas offline de estados, datos y lógica.

Colores: #9C8BEE, #414152, #68687D, #FDDD37 y #921F17. Se añaden neutros de alto contraste para texto auxiliar; el rojo se utiliza como sombra fina en las tarjetas y para salir/acciones delicadas. El logo VC de la barra lateral es original.
