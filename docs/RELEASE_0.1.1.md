# Visual Control 0.1.1 para Windows x64

## Cambios

- Guía contextual con fotos de LSC70ANH, diagramas y simulaciones. El botón Modo oculto está disponible en la cabecera y en la guía.
- Consulta de actualizaciones al abrir con Internet y búsqueda manual. No hay consultas periódicas ni reintentos en segundo plano.
- APK con versionCode 3. Verifica la firma antes de distribuir.
- [Cómo publicar los instaladores y activar el catálogo](ACTUALIZACIONES.md).

## Instalar

Extrae el ZIP y abre **Instalar-VisualControl-0.1.1-x64.exe**. En Windows 10 22H2 o Windows 11 x64, el asistente instala la app en `%LOCALAPPDATA%\Programs\VisualControl`, crea accesos en Inicio y el escritorio y registra el desinstalador. WebView2 requiere Internet si falta. Visual C++ puede pedir permisos de administrador. Los ajustes y los borradores se conservan en `%APPDATA%\VisualControl`.

El programa usa el mismo anfitrión WebView2 que Visual_Control.bat, con Python privado y las bibliotecas de Windows incluidas. El menú instalado ofrece Mouse, Multimedia y Teclado. El clasificador KNN se usa para las letras de los atajos. El modelo de escritura LSC70 sigue en desarrollo. No se requiere copiar los pesos privados ni cambiar de rama para usar este paquete. [Instrucciones para Android](../CELULAR.md).

## Generar el archivo

Desde la raíz de App, con Python 3.11 o posterior, uv y NSIS 3.11 en PATH, ejecuta en un entorno limpio con Internet

```sh
python release/build_installer.py
```

El script descarga CPython x64, las dependencias exactas de `release/windows-x64.txt` y los componentes de Microsoft. Si cambia la huella de un redistribuible, confirma el editor de la nueva versión antes de actualizar el valor en el script. Los archivos de salida en `release/dist/` son privados y están excluidos de Git. El script antiguo `build_windows.ps1` corresponde al prototipo Tauri con LSC70 y no produce este instalador.

## Comprobar en un PC Windows

1. Instala en un usuario sin Python ni entorno de desarrollo. Abre el acceso directo, inicia la webcam y prueba mover, pulsar y arrastrar.
2. Comprueba V + M, V + T, V + D y el retorno a Mouse al pulsar fuera del teclado flotante.
3. Cambia entre Niveles, Flechas y Reproductor y vuelve a ajustar ambas barras. Detén la cámara y vincula Android.
4. Abre la app sin Internet, recupera la conexión y verifica que solo se consulte al pulsar Buscar actualizaciones. Reinicia con Internet para comprobar la consulta de arranque.
5. Cierra la app, vuelve a instalar y comprueba que se conservan los ajustes. Desinstala desde Aplicaciones instaladas.

## Marcar la versión en main

Solo después de aprobar el instalador, ejecuta estos comandos desde el repositorio. Comprueba que el identificador de origin/App corresponde al código de la compilación antes de etiquetar.

```powershell
git fetch origin
git log -1 --oneline origin/App
git push --atomic origin origin/App:refs/heads/main origin/App:refs/tags/v0.1.1
```

El último comando actualiza main y publica la etiqueta en una sola operación. Si la rama ha divergido o la etiqueta ya existe, revisa el estado antes de continuar. Guarda el ZIP y su SHA-256 en almacenamiento privado junto al identificador del commit. El repositorio público conserva el código y la etiqueta. Una etiqueta no almacena instaladores.
