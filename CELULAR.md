# Visual Control para Android y Windows

## Primer inicio

1. Extrae el ZIP de Windows en una carpeta permanente y abre **Instalar.bat**. Requiere internet, Windows de 64 bits y WebView2. El instalador usa Python 3.11, intenta instalarlo con WinGet si falta y crea un acceso directo en el escritorio. También puedes abrir **Visual_Control.bat**. Conserva la carpeta.
2. Instala **VisualControl.apk** en Android 8 o superior y abre Visual Control en horizontal. Esta compilación tiene firma de desarrollo. Solo utiliza la cámara frontal mientras la pantalla de cámara está abierta.
3. Con la cámara del PC detenida, pulsa **Celular** en el pie de la ventana. Los clics controlan Windows por defecto. Abre **Mouse → Ver clics** para ver los contadores. Para practicar sin mover el cursor ni enviar acciones, marca **Solo simular gestos, sin controlar Windows** antes de conectar. Pulsa **Activar control real** para salir de la simulación.

## Conexión

- **Wi-Fi**. Conecta ambos equipos a la misma red privada, pulsa **Recibir por Wi-Fi** y permite el acceso de Python en redes privadas si Windows lo solicita. Copia en Android los valores **IP del PC** y **Código del PC** del panel Celular. El código de cuatro grupos aparece al pulsar **Recibir por Wi-Fi** en el PC. Pulsa **Wi-Fi** y concede acceso a la cámara. Si hay varias IP, identifica la de Wi-Fi con ipconfig. Usa TCP 48731 sin redirigir puertos del router.
- **Bluetooth clásico**. Vincula el teléfono y el PC desde los ajustes de ambos equipos. En Windows abre Más opciones de Bluetooth, Puertos COM, Agregar, Entrante. Introduce ese puerto (por ejemplo COM5) en Visual Control y pulsa **Recibir por Bluetooth**. En Android solo escribe el código, pulsa **Bluetooth**, concede los permisos y elige el PC. Requiere un adaptador con perfil serie SPP. Usa menor resolución y compresión más alta. Si el controlador no ofrece COM entrante, usa Wi-Fi.
- Para cambiar de conexión, detén la cámara, espera a que termine y vuelve a **Celular**. Se genera un código diferente. Si cierras el panel durante la espera, puedes reabrirlo o pulsar **Cancelar**. No compartas el código. Solo se acepta un cliente por sesión.

## Gestos y vista

En el PC puedes cambiar entre **Lineal** (retoma el último punto), **Tableta** (salta al punto de entrada sin hacer clic) y **Dibujo** (mantén cerrado el puño izquierdo para trazar). El selector está en **Celular** antes de conectar y en **Mouse** durante la sesión.

El marco verde representa el monitor principal y respeta la posición y el tamaño ajustados en Mouse. El círculo blanco indica el cursor calculado por el motor. La cámara es espejo. Mueve la palma izquierda, cierra el puño del lado del botón y ábrelo para soltar. Si lo mantienes cerrado mientras mueves la izquierda, podrás arrastrar. Si la lateralidad aparece invertida, usa Ajustes → Invertir manos.

Con la configuración predeterminada, mantén V con la izquierda y forma con la derecha M (mouse), D (multimedia), T (teclado), L (LSC), P (pausa) o V (ocultar o mostrar). Suelta la V entre órdenes. Ctrl + Alt + V recupera la ventana. En escritura LSC se conservan las reglas originales de puño y palma.

El teléfono envía un JPEG cifrado por turno. MediaPipe y las FSM se ejecutan en Windows. La respuesta incluye nodos, modo, contadores, resolución y cursor. No se graba vídeo. La red y la inferencia añaden retardo. **Desconectar** o pasar a otra app cierra la cámara. El PC libera el arrastre al detectar pérdida de conexión.

El ZIP incluye el modelo básico KNN para atajos. La escritura LSC70 completa necesita los modelos entrenados en models/lsc70 (static_candidate.npz, temporal_candidate.npz y manifest.json). Si ya los tienes, conserva esa carpeta. El modelo básico no reemplaza el entrenamiento temporal.

## Compilar Android

En Linux con JDK 17, zip y Android SDK 35 con Build Tools 35.0.0, define ANDROID_HOME y ejecuta bash android/build.sh. El resultado queda en android/build/VisualControl.apk. Para conservar la firma entre versiones define VC_KEYSTORE y VC_PASS con tu almacén y contraseña privados. Sin ellos se crea una clave local de desarrollo en el directorio personal. El icono provisional está en android/res/drawable/logo.xml.

En Niveles, usa índice y pulgar con los otros tres dedos doblados. Regula brillo con la izquierda en el tercio izquierdo y volumen con la derecha en el derecho. Abre y cierra la mano opuesta para confirmar.

En Multimedia junta pulgar y meñique de una misma mano durante 0,14 s en cualquier tercio y suelta para recorrer Niveles → Flechas → Reproductor. Con Visual Control oculto, Flechas y Reproductor suspenden el mouse gestual. V + M recupera el mouse, V + T abre el teclado y V + D vuelve a Multimedia.

En Reproductor oculto, desplaza la palma izquierda desde el centro para cambiar de pista o ciérrala en el centro para pausar o seguir. La derecha salta 10 segundos si la aplicación lo admite.

En Flechas con la ventana oculta, usa la palma izquierda desde el tercio central hacia un lado para enviar ← o →. Con Visual Control en modo oculto, la palma derecha recorre pestañas de la ventana activa (Ctrl + Av Pág o Ctrl + Re Pág) y V derecha + palma izquierda cambia de tarea como Alt + Tab. Vuelve al centro para repetir.
