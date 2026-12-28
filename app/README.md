# App Visual Control
Interfaz Tkinter para Windows, v0.1.0-rc.1. Arranca con `Visual_Control.bat` o `python -m app`.
Selecciona Mouse al abrir; pulsa Iniciar cámara de manera explícita. Puedes ocultar la ventana
sin dibujar la cámara. Ctrl+Alt+V muestra, Ctrl+Alt+N cambia el modo y Ctrl+Alt+0 pausa acciones.
Dos pinzas pulgar/meñique muestran u ocultan; dos pinzas pulgar/índice cambian modo.
Mantén el gesto el tiempo configurado y suéltalo antes de repetir.
- ui.py: máquina de estados, configuración, composición de texto, reportes, cámara y visor.
- state.py: modos exclusivos, compuerta de confirmación de gestos.
- preferences.py: preferencias y reportes locales.
- platform_services.py: atajos globales, tonos y voz de Windows.
- stl_view.py: visor de malla local.
- icons.py y assets/: iconos Lucide, licencia incluida.
- application/runtime.py: único hilo de cámara y despacho de acciones.
- application/live_gestures.py: perfiles gestuales separados.
- application/lsc/: extracción e inferencia sin dataset.
El detector y los pesos LSC70 se cargan desde models/. Consulta docs/RELEASE_0.1.0.md.
No se envían imágenes ni acciones de teclado a otras apps; el texto se copia explícitamente.
