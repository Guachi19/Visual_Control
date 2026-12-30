# Visual Control 0.1.0 · prueba de escritorio

Desde la raíz de App, abre Visual_Control.bat. Reutiliza .venv e instala las dependencias
que falten. El lanzador usa pythonw.exe para que la consola se cierre al arrancar.
Con la asociación de archivos .pyw de Python también puedes abrir Visual_Control.pyw directamente.
Consulta %LOCALAPPDATA%\VisualControl\startup.log si falla el arranque. Requiere Windows con WebView2 y Python compatible con MediaPipe.
El motor carga models/hand_landmarker.task al iniciar la cámara y los pesos locales
de models/lsc70/ para las señas. No hace falta repetir el entrenamiento.

## Ver cámara

Pulsa **Ver cámara** en la barra superior. Si la cámara está apagada, el botón la inicia.
La vista usa la misma captura y el mismo detector que los controles. **Las acciones se ejecutan en Windows**.
En **Mouse → Ver clics** puedes ver los contadores mientras controlas Windows.

- La imagen muestra los 21 puntos de cada mano detectada, las conexiones y el lado asignado.
  El marco y el punto amarillo indican el área de trabajo y la posición de la mano que apunta.
- El panel resalta el modo activo. Elige uno de los cuatro botones o mantén la V de control
  mientras haces la letra con la otra mano. Observa la barra de confirmación y el último atajo.
- En Mouse se cuentan clics. En Multimedia se muestran brillo, volumen y controles de reproducción.
  En Teclado puedes escribir debajo de la imagen. En LSC puedes activar la escritura y ver el texto reciente.
- **Cerrar vista** conserva la cámara y el modo seleccionado. **Detener cámara** libera el dispositivo.
  Al ocultar la aplicación se suspende la vista y al mostrarla se recupera. Pausar permite seguir
  viendo las manos y reconocer V + P para reanudar.

La vista se genera en memoria a un máximo de 10 imágenes por segundo para limitar la carga.
El indicador de FPS mide la frecuencia del detector. La app no graba el vídeo ni lo envía a Internet.

## Modos del cursor

Selecciona un botón en **Mouse → Cursor**. También están en **Ver cámara** con Mouse activo,
en **Ajustes** y en el panel **Celular** del PC. La elección se guarda y se aplica en el menú, Mouse, Teclado, Multimedia y LSC mientras el puntero está activo.

- **Lineal** mueve el cursor proporcionalmente al desplazamiento de la mano dentro del marco.
  Si sales y vuelves a entrar, continúas desde la última posición. Para recorrer el ancho del monitor
  con el ancho del marco, ajusta la sensibilidad a 1. Se conserva el valor de instalaciones previas.
- **Tableta** asigna cada punto del marco a un punto de la pantalla. Al volver a entrar con la mano
  abierta, el cursor salta allí sin hacer clic. Los puños siguen disponibles para hacer clic.
- **Dibujo** usa el mismo mapa que Tableta y mantiene presionado el botón izquierdo con el puño
  cerrado. Abre la mano o sal del marco para soltarlo. Usa el mouse de Windows y carece de presión de lápiz.

En los tres perfiles, apunta con la izquierda y cierra el puño del lado del botón.
Windows recibe la pulsación al cerrar y la liberación al abrir. Para arrastrar, mueve
la izquierda con el puño correspondiente cerrado. Con el perfil de índice mantén la pinza.
En Lineal y Tableta se filtra el temblor inicial. Dibujo permite movimientos finos desde el inicio.

Los botones y teclas de Visual Control se activan al soltar sobre el elemento inicial.
Las barras y los controles arrastrables responden durante el movimiento.
Cada aplicación externa interpreta los eventos de su propio modo. Si se pierde la mano,
sales del marco o cambias de modo, se libera el botón que estaba presionado.

## Teclado sobre Windows

1. Inicia la cámara y oculta la ventana con **V + V** desde Inicio, Mouse, Multimedia o Teclado.
2. Pulsa la pestaña inferior, arrástrala hacia arriba o haz **V + T**. El mouse conserva su perfil.
3. Pulsa **Ocultar** para recoger el teclado. Por defecto, al hacer clic en un campo de texto
   con el puño izquierdo o el mouse físico, el teclado vuelve a abrirse si Windows reconoce el campo.
   Puedes desactivar esa opción en Teclado. **Volver** muestra la ventana principal.
4. Flechas y Reproductor reservan los gestos para Multimedia. **V + T** sale de esos controles
   y abre el teclado. **V + M** recupera el mouse con el teclado recogido.

El teclado semitransparente ocupa todo el ancho y el 47 % de la altura útil del monitor principal.
Cambia de borde al acercarse la línea de escritura. La detección consulta la posición del cursor
de texto y el tipo de control mediante Win32 y UI Automation. No lee el texto del campo.
Si el programa no expone esos datos, **V + T** o **Ctrl + Alt + 3** vuelve a mostrar el teclado.
Usa **Mover arriba** o **Mover abajo** para elegir el borde manualmente.

## Verificar manos y clics

Al pulsar **Mouse → Ver clics**, se inicia la cámara y se muestran los puntos de cada mano,
las etiquetas y los dos contadores. Los clics se envían a Windows incluso con este panel abierto.

1. Muestra primero la izquierda y comprueba la etiqueta. Repite con la derecha. Si salen al revés,
   cambia **Invertir manos de la cámara**. El ajuste se guarda y se aplica a toda la app.
   **Mano que deletrea en LSC** asigna funciones y es independiente de esta corrección.
2. En Lineal, abre ambas manos y apunta con la palma izquierda dentro del rectángulo.
   Cierra el puño izquierdo sobre una línea del Bloc de notas y muévelo para seleccionar texto.
   Abre la mano para soltar. Cierra y abre el puño derecho para abrir el menú contextual.
   Comprueba que cada contador haya subido una vez. Abre la mano antes de repetir.
3. **Ocultar clics** cierra el panel y mantiene el control activo. **Pausar** suspende las acciones.

Solo al conectar el celular puedes marcar **Solo simular gestos, sin controlar Windows**.
Para salir de la simulación pulsa **Activar control real**.

También puedes cerrar la app y abrir **testing_modules.bat** en la rama App.

| Número | Prueba | Archivo |
| --- | --- | --- |
| 1 | Mouse clásico con pinzas y clics reales | application/desktop/gestos1.py |
| 7 | Puntos y lateralidad original de ambas manos | experiments/detectar_dos_manos.py |
| 13 | Mouse de la app, vídeo, contadores y clics reales | application/mouse_diagnostics.py y application/controls.py |

## Controles

El menú tiene Mouse, Multimedia, Teclado y LSC. Volver regresa al menú. Pulsa Iniciar cámara.
Por defecto la mano izquierda apunta y la derecha deletrea. En Ajustes puedes invertir las manos para LSC y
los atajos, elegir el control anterior de índice y pinzas, cambiar el tiempo de confirmación y ajustar los FPS.
El objetivo inicial es 45 FPS. El valor medido depende de la cámara y del equipo.

- El mouse sigue el centro de la palma izquierda. Abre la mano y cierra el puño de ese lado para
  hacer clic izquierdo o derecho. Abre antes de repetir. Mantén la izquierda en el área activa.
  Pulgar e índice izquierdos con desplazamiento vertical hacen scroll. En Lineal, al perder la mano se conserva
  la última posición. En Dibujo, el puño izquierdo mantiene presionado el botón hasta abrir o salir del área.
- En Multimedia, Niveles usa la izquierda en el tercio izquierdo para el brillo y la derecha en el derecho para el volumen.
  Dobla medio, anular y meñique durante 0,2 s. La distancia inicial entre índice y pulgar conserva el nivel actual.
  Sepáralos para subir o acércalos para bajar. Abre la otra mano y cierra el puño para fijar el valor sin hacer clic en Windows.
  Retira la mano que regula durante más de medio segundo sin confirmar para cancelar. Suelta la postura antes de repetir.

- La ventana visible permite configurar Mouse, Teclado y Multimedia con el puntero. En oculto,
  **V + M** recupera el mouse y **V + D** vuelve al último control multimedia de la sesión.
  En Multimedia, junta **pulgar y meñique de la misma mano** en cualquier tercio durante 0,14 s y suelta para recorrer
  **Niveles → Flechas → Reproductor → Niveles**. Deja los otros tres dedos extendidos para distinguir la pinza de la V.
  Ver cámara indica qué mano se detecta y muestra el progreso de la pinza. Separa las puntas para repetir.
  Durante un ajuste de brillo o volumen, primero confirma o cancela el ajuste.
  En Mouse oculto, con el teclado recogido, la pinza derecha en el centro entra en Niveles. Allí el mouse queda
  disponible salvo al ajustar o confirmar un nivel. Flechas y Reproductor suspenden el mouse gestual.
- En Flechas, con la ventana oculta, divide la imagen espejo en tres tercios iguales. Mantén la palma abierta en el centro
  durante 120 ms y desplázala a un tercio lateral durante 120 ms. Vuelve al centro para cada acción.
  - **Izquierda** envía la tecla ← o → a la ventana activa, igual que los botones de flechas.
  - **Derecha**, con la app oculta, avanza de pestaña con Ctrl + Av Pág y retrocede con Ctrl + Re Pág.
  - **V derecha + palma izquierda**, en oculto, envía Alt + Tab o Mayús + Alt + Tab para cambiar
    de tarea. Conserva el gesto V + V para mostrar u ocultar la app.

- En **Reproductor** oculto, mueve la palma izquierda desde el centro para ir a la pista anterior
  o siguiente. Ábrela y ciérrala en el centro para pausar o reanudar. La palma derecha pide un salto
  de 10 segundos atrás o adelante si el reproductor lo permite. Vuelve al centro antes de repetir.
  En la ventana visible, elige **Automático** o **Actualizar** y selecciona una aplicación que
  Windows detecte. La selección se conserva durante la sesión. Si la aplicación se cierra, elige otra
  o vuelve a Automático. Las pestañas de un mismo navegador pueden compartir identificador.
  Las barras laterales aparecen al enviar una orden o acercar el cursor al borde.

  **Diagnóstico en oculto.** Una franja semitransparente ocupa el ancho del monitor, cerca del borde
  inferior. Los puntos I (amarillo) y D (azul) son los centros de cada palma en las coordenadas
  normalizadas de la cámara. El aro verde indica que la mano pasó por el centro y está lista.
  La franja no captura clics ni activa una ventana. El contador aumenta por cada orden emitida.
  Enviada indica que SendInput aceptó la orden. Cambio confirmado indica que cambió el identificador
  de la ventana activa. Si el foco no cambia en 650 ms, aparece Enviado · sin cambio de ventana.
  También se muestran errores de envío. Solo se consulta el título de la ventana en pantalla,
  sin guardar ni transmitir el título. Para pestañas, «Cambió el título» indica que cambió el texto
  de la misma ventana. Si no se puede comprobar, la franja muestra «Enviado · sin verificación».
  Prueba la palma derecha con ChatGPT y YouTube abiertos en dos pestañas de Chrome. Para volver
  a Spotify desde Chrome, mantén la V derecha y mueve la palma izquierda como al usar Alt + Tab.

- Teclado: escribe en el cuadro local o usa «Usar en Windows» y enfoca un campo de otra aplicación.
  Mayús cambia la siguiente letra. 123 alterna entre letras y símbolos. F11 actúa en el modo flotante.
  El teclado flotante envía las teclas a la ventana activa. Prueba primero en el Bloc de notas.
- En LSC puedes apuntar y hacer clic hasta pulsar Activar escritura o repetir V + L.
  Al escribir, el mouse y los atajos gestuales quedan suspendidos. Cierra la izquierda y
  deletrea con la derecha. Abre la izquierda para añadir un espacio después de cada palabra.
  Para repetir una letra, retira la derecha un segundo manteniendo la izquierda cerrada.
  Detén la escritura con Esc, el botón o dejando solo la palma izquierda abierta durante dos segundos.
  Si cambias la mano de escritura en Ajustes se invierten estos roles en LSC.
  El modelo estático evalúa la postura media de seis muestras. El temporal interviene en trayectorias
  con movimiento en al menos dos intervalos. Se requieren dos confirmaciones antes de escribir.
  La pantalla muestra la ejecución indicada en manifest.json para compararla con el módulo 16.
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

- frontend/index.html carga la interfaz. app.js y style.css contienen la ventana principal y los controles compartidos.
- frontend/keyboard.js define las teclas, Mayús, símbolos, escritura y edición.
- frontend/overlays.js y frontend/overlays.css dibujan el teclado flotante, las barras y los tercios.
- frontend/Logo.png identifica la aplicación en Inicio y en los controles para volver a la ventana.
- src-tauri/icons/VisualControl.ico contiene el mismo logo en nueve tamaños para la ventana de Windows, el acceso directo y el ejecutable.
- app/__main__.py abre WebView2 para probar desde el entorno local sin compilar Rust.
- src-tauri/ es el anfitrión de escritorio del build de distribución. Se comunica por entrada/salida
  estándar con el motor, sin servidor HTTP externo.
- app/bridge.py coordina las ventanas, los eventos, los reportes y la configuración.
- application/runtime.py procesa una cámara. application/controls.py implementa los gestos.
- application/desktop/system_io.py gestiona teclado, brillo y audio de Windows.
- app/ui.py y app/stl_view.py son código histórico de Tkinter, fuera del arranque y del build nuevo.
- Para empaquetar consulta docs/RELEASE_0.1.0.md.

## Multimedia durante el bloqueo de Windows

En Ajustes o Multimedia abre **Bloqueo e inicio de sesión**. Activa **Multimedia con Win + L** solo si quieres mantener la cámara encendida mientras Windows está bloqueado. Cualquier persona delante de la cámara podrá usar estos gestos. La opción viene desactivada.

1. Inicia música en un reproductor compatible con los controles de Windows, activa la cámara y selecciona Multimedia. Deja el PC despierto y pulsa Win + L.
2. Abre la palma izquierda en el tercio central y llévala a la derecha o izquierda para avanzar o retroceder. Vuelve al centro para repetir. Abre la palma y cierra el puño izquierdo para pausar o reanudar.
3. Usa los mismos gestos de Niveles. El puño que confirma el ajuste no pausa la música.

El módulo application/desktop/lock_session.py comprueba la sesión y usa el reproductor seleccionado o el actual de Windows mediante WinRT. Durante el bloqueo, Visual Control oculta las ventanas y suspende clics, escritura, navegación y atajos. Si no activaste la opción o no estabas en Multimedia, libera la cámara. Al volver al escritorio intenta reanudar la cámara local si estaba activa. Vuelve a habilitar la escritura de LSC de forma manual. Si se desconectó el celular, vuelve a vincularlo.

La compatibilidad depende del controlador de cámara, el monitor y el reproductor. La suspensión del PC detiene el procesamiento. Si Windows Hello necesita la misma cámara, desactiva Multimedia con Win + L.

Los botones de inicio de sesión abren herramientas nativas en el escritorio desbloqueado. Para el reconocimiento facial, completa el registro de Windows Hello con una cámara infrarroja compatible. En Windows 11 puedes probar Acceso por voz y habilitar su inicio antes de iniciar sesión en Ajustes de voz. En la pantalla de acceso di «Mostrar teclado» y usa las etiquetas. Windows gestiona el PIN. Visual Control no lo solicita ni lo guarda.

## Guía interactiva

Abre **Guía** en la cabecera. Desde Inicio verás el índice. Desde Mouse o Teclado entras en su sección. En Multimedia se abre Niveles, Flechas o Reproductor según lo que tengas seleccionado. Los botones de simulación no envían comandos al sistema. La cámara activa sigue interpretando gestos reales. **Modo oculto** sí oculta la ventana. Para volver usa V + V o Ctrl + Alt + V.

Las ocho fotos corresponden a LSC70ANH, versión 2, de Jader Alejandro Muñoz Galindez, Leidy Verónica Villota Coral y Rubiel Vargas-Canas. [Datos originales](https://doi.org/10.17632/9ssyn8tff5.2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Referencias y uso del espejo](../frontend/guide/CREDITOS.txt). Para la pinza de meñique y pulgar se dibujan las articulaciones. No se carga el dataset.
