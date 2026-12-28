# Visual Control 0.1.0-rc.2 · prueba de escritorio

Desde la raíz de App, abre Visual_Control.bat. Reutiliza .venv e instala las dependencias
que falten. El lanzador usa pythonw.exe para que la consola se cierre al arrancar.
Con la asociación de archivos .pyw de Python también puedes abrir Visual_Control.pyw directamente.
Consulta %LOCALAPPDATA%\VisualControl\startup.log si falla el arranque. Requiere Windows con WebView2 y Python compatible con MediaPipe.
El motor carga models/hand_landmarker.task al iniciar la cámara y los pesos locales
de models/lsc70/ para las señas. No hace falta repetir el entrenamiento.

## Controles

El menú tiene Mouse, Multimedia, Teclado y LSC. Volver regresa al menú. Pulsa Iniciar cámara.
Por defecto la izquierda controla y la derecha apunta y deletrea. En Ajustes puedes invertir las manos, cambiar las pinzas,
el tiempo de confirmación y los FPS. El objetivo inicial es 45 FPS. El valor medido depende de la cámara y del equipo.

- Mouse: apunta con el índice. Pulgar y medio hacen clic izquierdo, pulgar y anular hacen clic derecho.
  Pulgar e índice con desplazamiento vertical hacen scroll. Ajusta el área en la cuadrícula y observa el cursor
  en la pantalla pequeña. Al perder el dedo, se conserva el último punto. El modo Dibujo mantiene
  pulsado el botón izquierdo durante la pinza. No inyecta presión ni eventos de lápiz Windows Ink.
- Multimedia: la mano principal sigue apuntando. Con la otra, junta pulgar y medio durante 250 ms
  a la izquierda para brillo o a la derecha para volumen. Separa para subir, junta para bajar y
  vuelve al centro para terminar. Pulgar e índice alternan Niveles y Flechas. Vuelve al centro entre pistas.
  En modo oculto, lleva el cursor a un lateral del monitor principal. Ambas barras aparecen y se ocultan
  al alejarte tras 3 segundos configurables. El brillo depende del primer monitor compatible detectado.
- Teclado: escribe en el cuadro local o usa «Usar en Windows» y enfoca un campo de otra aplicación.
  Mayús cambia la siguiente letra. 123 alterna entre letras y símbolos. F11 actúa en el modo flotante.
  El teclado flotante envía las teclas a la ventana activa. Prueba primero en el Bloc de notas.
- LSC: pulsa Activar escritura o repite V + L dentro de LSC. Con el cursor de texto activo,
  cierra la mano de control y deletrea con la principal. Al abrir la mano de control se emite un
  espacio si ya escribiste letras. Para repetir una letra, retira la mano principal un segundo.
  Estática muestra una vista previa. La escritura espera una secuencia de seis muestras y confirmación.
  Si falta static_candidate.npz o temporal_candidate.npz, revisa la carpeta models/lsc70.
  La escritura por señas se limita al editor local. Al ocultar o pausar se desactiva.
- STL y Comunidad siguen en la barra inferior. El visor admite giro por arrastre o pinza índice-pulgar.
  Los adjuntos solo se guardan en el borrador local. GitHub recibe el texto al abrir un issue.

## Atajos

Enciende la cámara y mantén las muñecas separadas, sin cruzar las manos. Revisa los indicadores
Control y Principal. Para la V extiende y separa índice y medio, con anular y meñique doblados.
Mantén la V con la mano de control y forma una letra estática con la mano principal.
El gesto se confirma tras 450 ms por defecto. Suelta la V antes de repetir.
M = Mouse, D = Multimedia, T = Teclado, L = LSC, P = pausa/reanudar, V = ocultar/mostrar.
V + V se detecta por la geometría de ambas manos. Los demás usan static_candidate.npz.
La S conserva su función en el alfabeto temporal de escritura.

Si Windows reserva Ctrl + Alt + V para otra aplicación, queda un botón flotante Mostrar.
Cuando está disponible, Ctrl + Alt + V recupera la ventana. Ctrl + Alt + 0 pausa acciones, sin cerrar la cámara.
Ctrl + Alt + 1/2/3/4 elige cada modo. Detener cámara libera el dispositivo.

## Código

- frontend/ contiene el HTML, CSS y JavaScript común a las dos formas de ejecución.
- app/__main__.py abre WebView2 para probar desde el entorno local sin compilar Rust.
- src-tauri/ es el anfitrión de escritorio del build de distribución. Se comunica por entrada/salida
  estándar con el motor, sin servidor HTTP externo.
- app/bridge.py coordina las ventanas, los eventos, los reportes y la configuración.
- application/runtime.py procesa una cámara. application/controls.py implementa los gestos.
- application/desktop/system_io.py gestiona teclado, brillo y audio de Windows.
- app/ui.py y app/stl_view.py son código histórico de Tkinter, fuera del arranque y del build nuevo.
- Para empaquetar consulta docs/RELEASE_0.1.0.md.
