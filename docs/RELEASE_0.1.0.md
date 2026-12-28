# Preparar v0.1.0
Estado: candidato 0.1.0-rc.1, todavía no publicado. La rama Training conserva pruebas y fuentes.
Application contiene inferencia y acciones. App incluye el motor, interfaz, sitio y empaquetador.
No se necesita copiar ni fusionar todas las herramientas de entrenamiento.

## Exportación local (desde Training)
```powershell
git switch Training
git pull origin Training
.\.venv\Scripts\python.exe -m training.export_runtime
```
El directorio models/lsc70/ contendrá únicamente static_candidate.npz, temporal_candidate.npz,
manifest.json y ATTRIBUTION.md. No subas LSC70, training/datasets/raw, processed ni runs.
Si existe una exportación anterior, usa --output distinto o guarda la anterior en otra carpeta.
Para seleccionar una ejecución concreta: --run training/runs/temporal_FECHA.

## Probar App
```powershell
git switch App
git pull origin App
.\Visual_Control.bat
```
Los pesos exportados sin seguimiento se mantienen en el directorio al cambiar de rama.
Si Git avisa que un archivo local se sobrescribiría, no fuerces el cambio; respalda el directorio.
Inicia cámara explícitamente. Confirma que solamente hay un módulo activo y que reposo detiene
acciones, no la cámara. Si no quieres cámara en segundo plano, usa Detener cámara.

## Windows descargable
Necesitas Python 3.11 x64 y acceso a instalar dependencias (solo en el equipo de compilación).
```powershell
powershell -ExecutionPolicy Bypass -File .\release\build_windows.ps1
```
El build comprueba modelos e inicializa MediaPipe tanto antes como después de empaquetar.
Produce release/dist/VisualControl-v0.1.0-rc.1-Windows.zip; descomprimir completo.
No incluye dataset ni entorno virtual ni herramientas de Training.

## Pruebas antes de lanzar
- [ ] Exportar el último modelo efectivamente probado y comprobar su manifiesto.
- [ ] Cámara, clics, scroll y límites del rectángulo en Windows.
- [ ] LSC estático y dinámico: G/H/J/Ñ/S/Z, K; letra estable al quedarse quieto.
- [ ] Texto y voz instalada de Windows.
- [ ] Multimedia: volumen y reproducción, sin repetición al sostener.
- [ ] STL binario y ASCII: abrir, rotar y cerrar.
- [ ] Mostrar/ocultar, modo siguiente, reposo y recuperación con teclado.
- [ ] RAM/CPU reales en reposo, activo y oculto, en dos PCs; sin prometer cifras.
- [ ] Ejecutar ZIP en un PC Windows sin Python instalado.
- [ ] Publicar tag v0.1.0 + ZIP + SHA256 en GitHub Releases después de validar.
- [ ] Confirmar que la rama de publicación no lleva datos de entrenamiento, y publicar página.

Alcance: Windows de escritorio. El sitio es adaptable al móvil; la aplicación móvil nativa,
Windows Ink, selección contextual, integración Fusion/Inventor/SolidWorks, traducción de frases
LSC y voz personalizada quedan para más adelante. El compositor confirma letras manualmente.
