# Actualizaciones de Visual Control

## Consultar versiones

Abre Visual_Control.bat. En Ajustes puedes consultar la versión y desactivar las consultas automáticas. Si sale «El canal de actualizaciones aún no está publicado», falta publicar el catálogo en main. La rama de prueba no anuncia versiones a otros equipos. No hace falta conectar Internet para usar las funciones locales una vez instalados los componentes.

En Windows y Android la app consulta el catálogo una sola vez al iniciarse, en segundo plano y únicamente si el sistema indica que hay Internet. Si está desconectada o falla la consulta, no se programan reintentos. Volver del modo oculto, cambiar de pantalla o recuperar la conexión tampoco dispara consultas. Para comprobar la versión en ese momento, pulsa **Buscar actualizaciones**. En Windows puedes desactivar la consulta de inicio desde Ajustes.

La consulta HTTPS descarga un JSON estático. No incluye imágenes, claves, título de ventana ni datos de los gestos. El servidor de descarga recibe los datos habituales de conexión, incluida la IP.

Cuando haya una actualización, toca **Actualizar**. En Windows la descarga se comprueba antes de ofrecer **Cerrar e instalar**. Guarda el trabajo y confirma para abrir el instalador. Los ajustes siguen en la carpeta de datos del usuario. Si eliges **Más tarde**, puedes retomar la actualización en Ajustes. La primera instalación que incorpora esta función requiere abrir el nuevo instalador una vez. Las versiones antiguas no consultan el canal.

En Android, **Actualizar** abre Google Play o el enlace HTTPS del APK para pruebas externas. Toca el archivo descargado y confirma en Android. No se solicitan permisos de instalación de paquetes ni se desactiva Play Protect. Se necesita red local o Bluetooth para usar la cámara del teléfono con el PC.

## Para publicar después de aprobar las pruebas

1. Define VERSION en app/__init__.py y revisa release/USO.txt. El empaquetado pasa esa versión a NSIS y deja el EXE junto al ZIP en release/dist. Prueba la actualización sobre la versión anterior con la app cerrada y comprueba que se mantengan tus ajustes. Firma el EXE con Authenticode antes de calcular su hash de distribución.
2. Para Android conserva co.visualcontrol.mobile, incrementa versionCode en AndroidManifest.xml y actualiza versionName. Usa el almacén privado correspondiente. VC_RELEASE=1 exige VC_KEYSTORE y VC_PASS. Conserva una copia segura de la clave fuera del repositorio. Un cambio de certificado sin una migración compatible impide actualizar encima. Comprueba la firma antes de distribuir. Las claves de desarrollo no son de producción.
3. Sube el instalador EXE final y, para pruebas externas, el APK firmado a ubicaciones HTTPS estables. Usar una pista de prueba de Play permite omitir la URL de Android. No anuncies una versión hasta que esté disponible para sus destinatarios.
4. Publica release/updates.json en main solo después de probar los enlaces y la descarga. La etiqueta por sí sola no activa las notificaciones. Mantén en null cada plataforma que aún no deba anunciarse. La fuente de confianza es la rama main de Guachi19/Visual_Control, protege sus escrituras y revisa los cambios del catálogo. La suma comprueba integridad contra ese catálogo, no sustituye la firma del editor.

Ejemplo ilustrativo sin enlaces de producción

```json
{
  "schema": 1,
  "windows": {
    "version": "0.1.2",
    "url": "https://example.org/Instalar-VisualControl-0.1.2-x64.exe",
    "size": 12345678,
    "sha256": "REEMPLAZAR_POR_64_DIGITOS_HEXADECIMALES_EN_MINUSCULAS"
  },
  "android": {
    "version": "0.1.2",
    "versionCode": 4,
    "url": "https://example.org/VisualControl-0.1.2.apk"
  }
}
```

Usa el tamaño exacto en bytes y la huella SHA-256 del EXE firmado, nunca las del ZIP. Windows rechaza versiones anteriores o iguales, metadatos incorrectos y descargas que no coincidan. El límite es 512 MiB. La aplicación no ejecuta instrucciones del catálogo.

El repositorio es público. Cualquier URL que publiques en él será visible. No pongas tokens ni enlaces privados en el catálogo. Para distribuir en privado utiliza un servicio autenticado o pruebas internas de Play. La descarga integrada de Windows solo admite acceso HTTPS directo sin credenciales. Mientras el canal esté pendiente, comparte instaladores solamente con las personas autorizadas.
