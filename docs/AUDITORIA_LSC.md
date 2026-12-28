# Auditoría inicial de datos LSC

Dataset: `training/datasets/datos_lsc.csv` (sin cambios de bytes respecto a main).
SHA de blob: `88a3707f8708918b3fb6eba5194072514e9817bd`.

## Inventario

- 9420 muestras; 26 clases (a-z, sin clase explícita ñ).
- 0 filas inválidas; 0 vectores exactamente repetidos; 0 conflictos exactos de etiqueta.
- 50 muestras con confianza de lateralidad menor a 0.8. Media = 98.25%. **No es precisión de clasificación.**
- No hay identificadores de persona ni sesión de captura.

## Referencia de evaluación

Se evaluó el clasificador 1-NN con distancia euclidiana de 63 características, separando según el orden del CSV el último ~20% de cada clase. Se usaron 7538 muestras para referencia y 1882 para prueba. Resultado: 1535/1882 (81.56%). Cálculo de referencia sobre el CSV original, no prueba con cámara ni validación independiente por usuario. Pueden existir muestras correlacionadas entre los conjuntos.

| Clase | Muestras | Holdout aciertos/total | Exactitud |
|---|---:|---:|---:|
| a | 254 | 36/51 | 70.6% |
| b | 331 | 66/66 | 100.0% |
| c | 324 | 64/65 | 98.5% |
| d | 333 | 66/67 | 98.5% |
| e | 273 | 55/55 | 100.0% |
| f | 697 | 111/139 | 79.9% |
| g | 281 | 50/56 | 89.3% |
| h | 507 | 94/101 | 93.1% |
| i | 269 | 54/54 | 100.0% |
| j | 232 | 46/46 | 100.0% |
| k | 355 | 65/71 | 91.5% |
| l | 222 | 44/44 | 100.0% |
| m | 323 | 65/65 | 100.0% |
| n | 292 | 58/58 | 100.0% |
| o | 270 | 45/54 | 83.3% |
| p | 409 | 47/82 | 57.3% |
| q | 285 | 57/57 | 100.0% |
| r | 466 | 47/93 | 50.5% |
| s | 487 | 77/97 | 79.4% |
| t | 307 | 59/61 | 96.7% |
| u | 342 | 68/68 | 100.0% |
| v | 649 | 14/130 | 10.8% |
| w | 291 | 58/58 | 100.0% |
| x | 616 | 73/123 | 59.3% |
| y | 282 | 56/56 | 100.0% |
| z | 323 | 60/65 | 92.3% |

Confusiones principales: v→h: 103; r→s: 46; f→l: 27; p→m: 22; s→r: 19; a→x: 15; x→f: 14; x→s: 14; p→n: 13; x→k: 8.

## Acciones antes de v0.1.0

- Priorizar V, R, P y X; la V se confunde con H en 103 de las 130 muestras de prueba.
- Capturar personas y sesiones distintas con consentimiento y guardar metadatos no identificables (ID de participante/sesión).
- Añadir clase desconocida/rechazo y comparar con modelos alternativos; no asumir que más datos idénticos resuelven el problema.
- Revisar señales que necesitan movimiento y la cobertura de Ñ con fuentes de LSC; no afirmar reconocimiento conversacional todavía.
- Reproducir el inventario con `python -m training.auditar_lsc` y el holdout de referencia con `python -m training.auditar_lsc --holdout`. La implementación de referencia en Python puede diferir mínimamente en empates numéricos.
