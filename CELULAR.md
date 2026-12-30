# Visual Control para Android y Windows

## Visual Control 0.1.1 para Android

1. Abre Visual Control en Windows. Para instalar encima de otra APK, Android necesita el mismo paquete, una firma compatible y un código de versión superior. Conserva la versión anterior si aún no has verificado la firma.
2. Con la cámara de Windows detenida, abre **Celular → Recibir por Wi-Fi**. Para practicar antes de empezar, marca **Solo simular gestos** antes de pulsar Recibir. Usa la misma red privada en ambos equipos.
3. Abre Visual Control en Android y pulsa el nombre de tu PC. Concede acceso a la cámara. Escribe en el celular las cuatro cifras que aparecen en el PC y pulsa **Continuar**.
4. Copia en el PC las cuatro cifras que aparecen en el celular y pulsa **Conectar**. La cámara se abre tras completar ambos pasos. Dispones de dos minutos por código. Si te equivocas, vuelve a pulsar Recibir y elige el PC de nuevo.

## Conexión

- El PC responde a la búsqueda durante tres minutos al pulsar Recibir. Si no aparece, pulsa **Buscar de nuevo** o usa **IP manual** y consulta en el PC **Mi PC no aparece en la lista**. Permite Visual Control o Python en el firewall de la red privada. La búsqueda usa UDP 48731 y la sesión TCP 48731. Algunas VPN y redes de invitados aíslan los dispositivos.
- Por **Bluetooth clásico**, vincula los equipos en Ajustes. En Windows crea un puerto COM entrante en Más opciones de Bluetooth → Puertos COM → Agregar → Entrante. Pon ese puerto en **Celular → Recibir por Bluetooth**. En Android elige **Bluetooth**, concede los permisos y selecciona el PC. Completa los mismos dos pasos. Requiere perfil serie SPP.
- Solo se admite un celular por sesión. Los equipos usan claves efímeras ECDH P-256 y HKDF-SHA256 para obtener claves AES-GCM por dirección y cifras de verificación. Los números se verifican localmente y caducan con la sesión. La búsqueda solo devuelve el nombre del equipo. Pulsa **Desconectar** o sal de la app para detener la cámara.

## Gestos y vista

En el PC puedes cambiar entre **Lineal** (retoma el último punto), **Tableta** (salta al punto de entrada sin hacer clic) y **Dibujo** (mantén cerrado el puño izquierdo para trazar). El selector está en **Celular** antes de conectar y en **Mouse** durante la sesión.

El marco violeta representa el monitor principal y respeta la posición y el tamaño ajustados en Mouse. El círculo blanco indica el cursor calculado por el motor. La cámara es espejo. Mueve la palma izquierda, cierra el puño del lado del botón y ábrelo para soltar. Si lo mantienes cerrado mientras mueves la izquierda, podrás arrastrar. Si la lateralidad aparece invertida, usa Ajustes → Invertir manos.

Con la configuración predeterminada, mantén V con la izquierda y forma con la derecha M (mouse), D (multimedia), T (teclado), L (LSC), P (pausa) o V (ocultar o mostrar). Suelta la V entre órdenes. Ctrl + Alt + V recupera la ventana. En escritura LSC se conservan las reglas originales de puño y palma.

El teléfono envía un JPEG cifrado por turno. MediaPipe y las FSM se ejecutan en Windows. La respuesta incluye nodos, modo, contadores, resolución y cursor. El letrero semitransparente muestra el modo y el título de la ventana activa, que suele incluir la pestaña o el archivo abierto. Windows puede omitir esa información. El PC deja de enviar el título durante el bloqueo. No se graba vídeo. La red y la inferencia añaden retardo. **Desconectar** o pasar a otra app cierra la cámara. El PC libera el arrastre al detectar pérdida de conexión.

La rama App incluye el modelo básico KNN para atajos. La escritura LSC70 completa necesita los modelos entrenados en models/lsc70 (static_candidate.npz, temporal_candidate.npz y manifest.json). Si ya los tienes, conserva esa carpeta. El modelo básico no reemplaza el entrenamiento temporal.

## Compilar Android

En Linux con JDK 17, zip y Android SDK 35 con Build Tools 35.0.0, define ANDROID_HOME y ejecuta bash android/build.sh. El resultado queda en android/build/VisualControl.apk. Para conservar la firma entre versiones define VC_KEYSTORE y VC_PASS con tu almacén y contraseña privados. Sin ellos se crea una clave local de desarrollo en el directorio personal. El script incorpora frontend/Logo.png como icono adaptativo y marca de la interfaz.

## Uso en modo oculto

En el teclado flotante, un clic fuera o el botón **Ocultar** devuelve el control a Mouse. Si activaste la apertura automática, el siguiente clic en un campo de texto puede abrirlo de nuevo.

En Niveles, usa índice y pulgar con los otros tres dedos doblados. Regula brillo con la izquierda en el tercio izquierdo y volumen con la derecha en el derecho. Abre y cierra la mano opuesta para confirmar.

En Multimedia junta pulgar y meñique de una misma mano durante 0,14 s en cualquier tercio y suelta para recorrer Niveles → Flechas → Reproductor. Con Visual Control oculto, Flechas y Reproductor suspenden el mouse gestual. V + M recupera el mouse, V + T abre el teclado y V + D vuelve a Multimedia.

En Reproductor oculto, desplaza la palma izquierda desde el centro para cambiar de pista o ciérrala en el centro para pausar o seguir. La derecha salta 10 segundos si la aplicación lo admite.

En Flechas con la ventana oculta, usa la palma izquierda desde el tercio central hacia un lado para enviar ← o →. Con Visual Control en modo oculto, la palma derecha recorre pestañas de la ventana activa (Ctrl + Av Pág o Ctrl + Re Pág) y V derecha + palma izquierda cambia de tarea como Alt + Tab. Vuelve al centro para repetir.

## Actualizaciones

Al abrir la aplicación se consulta una vez el canal estable si Android confirma que hay Internet. Volver al inicio, buscar equipos o recuperar la red no repite la consulta. Puedes pulsar «Buscar actualizaciones» cuando quieras. La cámara local no necesita acceso a Internet. Para distribución, usa VC_RELEASE=1 con la clave de firma y contraseña privadas. Si falta la clave se detiene el proceso. [Preparación y límites del canal](docs/ACTUALIZACIONES.md).
