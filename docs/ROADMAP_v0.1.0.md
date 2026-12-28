# Plan v0.1.0 — prototipo de evaluación

Meta: una primera versión descargable para amigos evaluadores (Windows), con navegación gestual, reconocimiento LSC y visor STL. El sitio de descarga y la interfaz deben indicar claramente el estado experimental. La fecha objetivo es la tarde del 28 de diciembre de 2026; no constituye una garantía de finalización.

## 1. Training
- [ ] Inventariar las muestras y etiquetas existentes; conservar dataset y modelos versionados.
- [ ] Validar esquema, etiquetas, distribución por clase y datos anómalos.
- [ ] Incorporar datos externos solo si su licencia, metodología y formato son compatibles.
- [ ] Separar evaluación por persona/sesión cuando existan metadatos; no afirmar generalización a otras personas sin medición.
- [ ] Añadir rechazo de señas desconocidas y estabilidad temporal.
- [ ] Exportar el modelo y documentar métricas, limitaciones y licencias.

## 2. Application
- [ ] Motor de cámara compartido; estado de ambas manos y activación de perfil.
- [ ] Mouse: calibración, suavizado, clics, scroll, pausa al perder seguimiento.
- [ ] Multimedia: volumen y reproducción, activación explícita.
- [ ] Visor STL: abrir archivos locales, órbita, pan y zoom gestuales; no alterar la geometría.
- [ ] LSC + entrada de teclado: confirmar letras y componer texto; lectura con voz española del sistema, según disponibilidad. La clonación de voz propia o voces externas queda para una fase posterior y requiere autorización/modelos licenciados.
- [ ] Adaptadores nativos de Fusion, Inventor y SOLIDWORKS se difieren hasta verificar APIs y disponer de sus instalaciones.

## 3. App
- [ ] Interfaz gráfica con selector de perfiles, estado de cámara, indicador de seguimiento y configuración.
- [ ] Pausa/escape accesibles; no emitir eventos de mouse/teclado cuando el control está desactivado.
- [ ] Medir CPU, RAM, FPS y latencia en Windows.
- [ ] Generar instalador o ejecutable portable independiente del dataset y experimentos. Probar instalación en una máquina Windows limpia.
- [ ] Web responsiva con instrucciones, compatibilidad, permisos de cámara y descarga; experiencia móvil web básica o guía. Control remoto por celular y app móvil nativa se difieren.
- [ ] Registrar feedback de evaluadores; no publicar hasta comprobar arranque y salida segura.

## Publicación
Etiquetar `v0.1.0` y asociar un artefacto descargable verificado a GitHub Releases cuando esté listo. No subir datasets ni herramientas de entrenamiento al paquete de ejecución.

## Ramas
- `Training`: datos y validación.
- `Application`: núcleo y módulos de ejecución.
- `App`: interfaz, empaquetado y sitio.
- `main`: integración estable. Usar pull requests y pruebas antes de integrar.
