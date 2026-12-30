// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// guideIllustrations — Proporciona dibujos y fotografías que explican las posturas sin activar la cámara.
// Parámetros → ic → función que genera los iconos.
// Retornos con valor → { hand, pose, pair, picture }.
function guideIllustrations(ic) {
  // Las listas representan articulaciones de referencia para dibujar gestos. No son datos de la cámara del
  // usuario.
  const raw = {
    // Define el campo «v».
    v: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0.0, 0.0, 0.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-22.8, -11.7, -23.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-34.3, -32.3, -44.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-12.2, -41.0, -62.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [16.4, -49.3, -80.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-28.3, -97.2, -42.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-53.2, -139.9, -64.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-67.8, -167.8, -77.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-76.1, -193.8, -86.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [2.9, -100.0, -43.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [26.8, -142.4, -65.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [50.8, -171.1, -76.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [73.3, -197.6, -82.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [25.3, -87.3, -46.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [34.4, -80.4, -67.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [18.1, -50.9, -66.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [8.8, -35.7, -60.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43.3, -67.9, -51.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43.8, -53.9, -66.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [27.8, -34.3, -62.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [17.2, -23.4, -56.0],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «m».
    m: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0.0, 0.0, 0.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-50.5, 22.5, -20.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-88.0, 45.4, -38.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-99.6, 80.5, -54.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-96.0, 110.5, -72.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-128.4, -8.2, -57.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-126.4, 63.1, -82.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-113.8, 108.2, -94.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-103.9, 140.9, -101.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-97.6, -21.8, -59.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-92.1, 61.2, -86.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-81.6, 114.9, -99.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-73.2, 152.9, -108.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-61.4, -22.4, -61.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-60.5, 63.0, -89.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-56.3, 114.0, -98.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-50.3, 146.9, -102.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-26.2, -12.1, -63.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-32.0, 59.0, -86.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-36.9, 100.1, -91.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-40.6, 127.4, -91.9],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «d».
    d: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0.0, 0.0, 0.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-44.0, -6.5, 7.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-74.0, -22.2, 3.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-102.4, -26.6, -6.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-127.2, -35.5, -17.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-53.3, -86.3, 14.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-72.4, -113.1, 7.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-79.5, -131.4, 1.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-84.8, -146.9, -4.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-45.7, -89.0, 1.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-99.0, -98.0, -10.7],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-121.9, -75.4, -19.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-129.0, -55.4, -24.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-41.3, -84.7, -12.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-93.4, -92.4, -24.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-116.8, -68.6, -29.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-124.8, -47.4, -29.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-41.0, -74.2, -25.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-83.8, -77.7, -34.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-105.5, -65.3, -36.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-116.0, -50.3, -36.2],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «t».
    t: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0.0, 0.0, 0.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-30.3, -8.4, -5.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-57.5, -26.9, -12.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-79.8, -38.3, -22.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-101.2, -42.0, -31.7],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-56.3, -74.4, 1.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-77.6, -69.6, -15.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-93.7, -57.7, -32.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-102.7, -48.0, -42.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-45.6, -89.0, -6.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-68.8, -123.4, -16.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-82.6, -149.5, -27.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-91.6, -172.8, -34.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-28.0, -92.7, -17.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-25.1, -137.0, -32.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-23.6, -165.1, -43.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-24.1, -188.8, -49.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-8.6, -84.6, -28.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [8.7, -118.3, -40.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [20.9, -141.1, -43.7],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [29.2, -160.3, -45.5],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «p».
    p: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0.0, 0.0, 0.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-14.8, 37.9, 4.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-32.5, 69.0, -1.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-39.3, 96.7, -11.2],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-43.5, 123.5, -19.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-92.7, 49.9, -1.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-126.4, 73.5, -19.4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-121.1, 98.5, -28.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-107.8, 111.3, -32.3],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-91.2, 41.0, -12.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-108.1, 91.6, -27.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-96.2, 112.6, -29.5],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-88.5, 120.1, -28.7],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-78.6, 37.7, -25.6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-60.6, 90.2, -37.0],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-44.2, 80.2, -32.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-43.6, 65.5, -27.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-60.6, 38.8, -38.8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-38.1, 77.0, -45.9],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-24.0, 76.3, -43.1],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [-25.8, 71.3, -40.4],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
  // Cierra el bloque o la expresión de guideIllustrations.
  }
  // Asocia «handShapes» con «{ palm: [ [101, 204], [73, 179], [48, 145], [28, 127], [15, 103], [56, 103],
  // [50».
  const handShapes = {
    // Define el campo «palm».
    palm: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [101, 204],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [73, 179],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [48, 145],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [28, 127],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [15, 103],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [56, 103],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [50, 68],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [46, 43],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43, 22],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 92],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 55],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 28],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [119, 95],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [124, 60],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [127, 36],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [130, 18],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [145, 110],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [156, 86],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [162, 71],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [167, 57],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «fist».
    fist: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [101, 204],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [70, 180],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43, 157],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [71, 144],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [103, 144],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [53, 106],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [66, 117],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [69, 139],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [69, 159],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [86, 101],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [94, 114],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [96, 137],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [96, 158],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [119, 106],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [123, 117],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [122, 141],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [121, 160],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [148, 115],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [149, 125],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [146, 143],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [144, 158],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «change».
    change: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [101, 204],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [70, 175],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [58, 146],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [86, 138],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [113, 133],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [56, 103],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [50, 68],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [46, 43],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43, 22],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 92],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 55],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 28],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [119, 95],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [124, 60],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [127, 36],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [130, 18],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [145, 110],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [147, 125],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [130, 128],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [114, 133],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «level».
    level: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [101, 204],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [69, 185],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [42, 162],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [23, 136],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [8, 120],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [56, 103],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [51, 67],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [45, 43],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [42, 22],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [86, 101],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [94, 114],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [96, 137],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [96, 158],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [119, 106],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [123, 117],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [122, 141],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [121, 160],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [148, 115],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [149, 125],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [146, 143],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [144, 158],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
    // Define el campo «pinch».
    pinch: [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [101, 204],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [70, 182],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [43, 159],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [20, 140],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [13, 116],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [56, 103],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [35, 73],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [13, 84],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [13, 111],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 92],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 55],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 28],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [88, 6],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [119, 95],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [124, 60],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [127, 36],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [130, 18],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [145, 110],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [156, 86],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [162, 71],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [167, 57],
    // Cierra el bloque o la expresión de guideIllustrations.
    ],
  // Cierra el bloque o la expresión de guideIllustrations.
  }
  // Asocia «defs» con «{ v: [8, 12], m: [8, 12, 16], t: [4, 8], d: [8], p: [8, 12], pinch: [4, 8], leve».
  const defs = {
    // Define el campo «v».
    v: [8, 12],
    // Define el campo «m».
    m: [8, 12, 16],
    // Define el campo «t».
    t: [4, 8],
    // Define el campo «d».
    d: [8],
    // Define el campo «p».
    p: [8, 12],
    // Define el campo «pinch».
    pinch: [4, 8],
    // Define el campo «level».
    level: [4, 8],
    // Define el campo «change».
    change: [4, 20],
    // Define el campo «palm».
    palm: [],
    // Define el campo «fist».
    fist: [],
  // Cierra el bloque o la expresión de guideIllustrations.
  }
  // hand — Construye los puntos de una mano de prueba.
  // Parámetros → type → postura que se dibuja. left = false → indica si se representa la mano izquierda. opts
  // = {} → opciones de dibujo.
  // Llamadas posibles → (raw[type] || handShapes[type]).map, pts.splice, pts.map, Math.max, Math.min, skin,
  // flesh.forEach, chains .map( (id) => '<polyline points="' + link(id)…, chains .map, pp.forEach, link, dot,
  // glow, defs[type].forEach.
  // Devuelve el marcado que se inserta en la vista.
  function hand(type, left = false, opts = {}) {
    // Asocia «pts» con «(raw[type] || handShapes[type]).map(([x, y, z]) => [left ? -x : x, y])». Transforma
    // cada elemento para construir una lista nueva. Escoge la alternativa según «left». Operaciones (raw[type]
    // || handShapes[type]).map(función de respuesta).
    let pts = (raw[type] || handShapes[type]).map(([x, y, z]) => [left ? -x : x, y])
    // Evalúa «type === 'level' && opts.gap != null» antes de entrar en esta rama.
    if (type === 'level' && opts.gap != null) {
      // Asocia «g» con «opts.gap / 100».
      let g = opts.gap / 100,
        // Asocia «sg» con «left ? -1 : 1». Escoge la alternativa según «left».
        sg = left ? -1 : 1
      // Operaciones pts.splice(2, 7, [sg * 42, 157], [sg * (21 - 6 * g), 128 + g * 17], [sg * (13 - 17 * g),
      // 106 + g * …
      pts.splice(
        // Parte de la geometría que se transforma en una ilustración de la postura.
        2,
        // Parte de la geometría que se transforma en una ilustración de la postura.
        7,
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * 42, 157],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * (21 - 6 * g), 128 + g * 17],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * (13 - 17 * g), 106 + g * 30],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * 56, 103],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * (33 + 28 * g), 66],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * (13 + 40 * g), 67 - 28 * g],
        // Parte de la geometría que se transforma en una ilustración de la postura.
        [sg * (13 + 40 * g), 94 - 83 * g],
      // Cierra el bloque o la expresión de hand.
      )
    // Cierra el bloque o la expresión de hand.
    }
    // Asocia «X» con «pts.map((p) => p[0])». Transforma cada elemento para construir una lista nueva.
    // Operaciones pts.map(función de respuesta).
    const X = pts.map((p) => p[0]),
      // Asocia «Y» con «pts.map((p) => p[1])». Transforma cada elemento para construir una lista nueva.
      // Operaciones pts.map(función de respuesta).
      Y = pts.map((p) => p[1]),
      // Asocia «wid» con «Math.max(...X) - Math.min(...X)». Operaciones Math.max(...X) · Math.min(...X).
      wid = Math.max(...X) - Math.min(...X),
      // Asocia «ht» con «Math.max(...Y) - Math.min(...Y)». Operaciones Math.max(...Y) · Math.min(...Y).
      ht = Math.max(...Y) - Math.min(...Y)
    // Asocia «k» con «Math.min(196 / wid, 184 / ht, 1.18)». Operaciones Math.min(196 / wid, 184 / ht, 1.18).
    const k = Math.min(196 / wid, 184 / ht, 1.18),
      // Asocia «cx» con «(Math.max(...X) + Math.min(...X)) / 2». Operaciones Math.max(...X) · Math.min(...X).
      cx = (Math.max(...X) + Math.min(...X)) / 2,
      // Asocia «cy» con «(Math.max(...Y) + Math.min(...Y)) / 2». Operaciones Math.max(...Y) · Math.min(...Y).
      cy = (Math.max(...Y) + Math.min(...Y)) / 2
    // Asocia «pp» con «pts.map(([x, y]) => [+((x - cx) * k + 133).toFixed(2), +((y - cy) * k + 113).toF».
    // Transforma cada elemento para construir una lista nueva. Formatea el número con precisión fija.
    // Operaciones pts.map(función de respuesta) · ((x - cx) * k + 133).toFixed(2) · ((y - cy) * k +
    // 113).toFixed(2).
    const pp = pts.map(([x, y]) => [+((x - cx) * k + 133).toFixed(2), +((y - cy) * k + 113).toFixed(2)])
    // link — Une las coordenadas de las articulaciones para trazar un dedo. Operaciones ids.map((i) =>
    // pp[i].join(',')).join(' ') · ids.map(función de respuesta) · pp[i].join(',').
    // Parámetros → ids → índices de articulaciones conectadas.
    // Llamadas posibles → ids.map((i) => pp[i].join(',')).join, ids.map.
    // Retornos con valor → ids.map((i) => pp[i].join(',')).join(' ').
    const link = (ids) => ids.map((i) => pp[i].join(',')).join(' '),
      // dot — Dibuja una articulación en las coordenadas de la ilustración.
      // Parámetros → p → centro del círculo. r → radio del punto. fill → relleno de la figura. extra = '' →
      // atributos o cabeceras opcionales.
      // Retornos con valor → '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="' + r + '" fill="' + fill …
      dot = (p, r, fill, extra = '') =>
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="' + r + '" fill="' + fill + '" ' + extra + '/>'
    // Asocia «chains» con «[ [0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [0, 17, 1».
    const chains = [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0, 1, 2, 3, 4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0, 5, 6, 7, 8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [9, 10, 11, 12],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [13, 14, 15, 16],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0, 17, 18, 19, 20],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [5, 9, 13, 17],
    // Cierra el bloque o la expresión de hand.
    ]
    // Asocia «flesh» con «[ [0, 1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [17, 18, 19,».
    const flesh = [
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [0, 1, 2, 3, 4],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [5, 6, 7, 8],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [9, 10, 11, 12],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [13, 14, 15, 16],
      // Coordenadas de referencia para situar un punto de la mano en la ilustración.
      [17, 18, 19, 20],
    // Cierra el bloque o la expresión de hand.
    ]
    // Asocia «palm» con «[0, 1, 2, 5, 9, 13, 17, 0]».
    const palm = [0, 1, 2, 5, 9, 13, 17, 0]
    // skin — Dibuja el contorno de la mano con el ancho y color solicitados.
    // Parámetros → color → color del trazo. w → ancho del trazo.
    // Llamadas posibles → link, flesh .map( (f, i) => '<polyline points="' + link(f)…, flesh .map.
    // Retornos con valor → '<polygon points="' + link(palm) + '" fill="' + color + '" stroke="' + col…
    const skin = (color, w) =>
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<polygon points="' +
      // Operaciones link(palm).
      link(palm) +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      '" fill="' +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      color +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      '" stroke="' +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      color +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      '" stroke-width="' +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      (24 + w) +
      // Concatena este fragmento con el siguiente al generar la vista de skin.
      '"/>' +
      // Transforma cada elemento para construir una lista nueva. Operaciones flesh .map(función de respuesta).
      flesh
        // Ejecuta «.map» dentro de skin.
        .map(
          // Parte de la geometría que se transforma en una ilustración de la postura.
          (f, i) =>
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '<polyline points="' +
            // Operaciones link(f).
            link(f) +
            // Concatena este fragmento con el siguiente al generar la vista de skin.
            '" fill="none" stroke="' +
            // Concatena este fragmento con el siguiente al generar la vista de skin.
            color +
            // Concatena este fragmento con el siguiente al generar la vista de skin.
            '" stroke-width="' +
            // Escoge la alternativa según «i === 4». Escoge la alternativa según «i === 0».
            ((i === 4 ? 20 : i === 0 ? 24 : 22) + w) +
            // Parte de la geometría que se transforma en una ilustración de la postura.
            '"/>',
        // Cierra el bloque o la expresión de skin.
        )
        // Ejecuta «.join» dentro de skin.
        .join('')
    // Asocia «s» con «'<svg aria-hidden="true" class="hand" viewBox="0 0 266 226"><ellipse cx="133" cy».
    let s =
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<svg aria-hidden="true" class="hand" viewBox="0 0 266 226"><ellipse cx="133" cy="113" rx="107" ry="107" fill="#9c8bee09" stroke="#b8a6ed26" stroke-dasharray="2 6"/>' +
      // Operaciones skin('#beafff', 3).
      skin('#beafff', 3) +
      // Operaciones skin('#7566bb', 0).
      skin('#7566bb', 0)
    // Aplica la función a cada entrada. Operaciones flesh.forEach(función de respuesta).
    flesh.forEach(
      // Parte de la geometría que se transforma en una ilustración de la postura.
      (f, i) =>
        // Actualiza «s» a partir de «'<polyline points="' + link(f) + '" stroke="' + (i ? '#9585df' :
        // '#a292ee') + '"». Combina el valor anterior de «s» con «'<polyline points="' + link(f) + '"
        // stroke="' + (i ? '#9585df' : …» mediante +=.
        (s +=
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<polyline points="' +
          // Operaciones link(f).
          link(f) +
          // Concatena este fragmento con el siguiente al generar la vista de hand.
          '" stroke="' +
          // Escoge la alternativa según «i».
          (i ? '#9585df' : '#a292ee') +
          // Concatena este fragmento con el siguiente al generar la vista de hand.
          '" stroke-width="' +
          // Escoge la alternativa según «i === 4».
          (i === 4 ? 17 : 19) +
          // Parte de la geometría que se transforma en una ilustración de la postura.
          '" fill="none"/>'),
    // Cierra el bloque o la expresión de hand.
    )
    // Actualiza «s» a partir de «chains .map( (id) => '<polyline points="' + link(id) + '" stroke="#e9e3ff"
    // strok». Transforma cada elemento para construir una lista nueva. Combina el valor anterior de «s» con
    // «chains .map( (id) => '<polyline points="' + link(id) + '" stroke=…» mediante +=. Operaciones chains
    // .map(función de respuesta).
    s += chains
      // Ejecuta «.map» dentro de hand.
      .map(
        // Parte de la geometría que se transforma en una ilustración de la postura.
        (id) =>
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<polyline points="' +
          // Operaciones link(id).
          link(id) +
          // Parte de la geometría que se transforma en una ilustración de la postura.
          '" stroke="#e9e3ff" stroke-width="2.4" opacity=".88" fill="none"/>',
      // Cierra el bloque o la expresión de hand.
      )
      // Ejecuta «.join» dentro de hand.
      .join('')
    // Aplica la función a cada entrada. Operaciones pp.forEach(función de respuesta).
    pp.forEach((p, i) => {
      // Evalúa «!defs[type].includes(i)» antes de entrar en esta rama. Operaciones defs[type].includes(i).
      if (!defs[type].includes(i))
        // Actualiza «s» a partir de «dot(p, i === 0 ? 5.8 : 3.7, '#f7f4ff', 'stroke="#554887"
        // stroke-width="1.2"')». Escoge la alternativa según «i === 0». Combina el valor anterior de «s» con
        // «dot(p, i === 0 ? 5.8 : 3.7, '#f7f4ff', 'stroke="#554887" stroke-w…» mediante +=. Operaciones dot(p,
        // i === 0 ? 5.8 : 3.7, '#f7f4ff', 'stroke="#554887" stroke-width="1.2"').
        s += dot(p, i === 0 ? 5.8 : 3.7, '#f7f4ff', 'stroke="#554887" stroke-width="1.2"')
    // Cierra el bloque o la expresión de hand.
    })
    // glow — Resalta la yema relevante para identificar el gesto.
    // Parámetros → p → punto que se resalta.
    // Llamadas posibles → dot.
    // Retornos con valor → dot(p, 14, '#fddd3730') + dot(p, 7.1, '#fddd37', 'stroke="#403343" stroke-…
    const glow = (p) =>
      // Operaciones dot(p, 14, '#fddd3730') · dot(p, 7.1, '#fddd37', 'stroke="#403343" stroke-width="1.5"').
      dot(p, 14, '#fddd3730') + dot(p, 7.1, '#fddd37', 'stroke="#403343" stroke-width="1.5"')
    // Evalúa «type === 'level'» antes de entrar en esta rama.
    if (type === 'level')
      // Actualiza «s» a partir de «'<polyline points="' + link([4, 8]) + '" fill="none" stroke="#fddd37"
      // stroke-wid». Combina el valor anterior de «s» con «'<polyline points="' + link([4, 8]) + '"
      // fill="none" stroke="#fdd…» mediante +=.
      s +=
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '<polyline points="' +
        // Operaciones link([4, 8]).
        link([4, 8]) +
        // Parte de la geometría que se transforma en una ilustración de la postura.
        '" fill="none" stroke="#fddd37" stroke-width="2.5" stroke-dasharray="4 5"/>'
    // Evalúa «type === 'palm' && opts.center !== false» antes de entrar en esta rama.
    if (type === 'palm' && opts.center !== false) {
      // Asocia «p» con «[(pp[5][0] + pp[17][0] + pp[0][0]) / 3, (pp[9][1] + pp[0][1]) / 2]».
      let p = [(pp[5][0] + pp[17][0] + pp[0][0]) / 3, (pp[9][1] + pp[0][1]) / 2]
      // Actualiza «s» a partir de «dot(p, 20, '#fddd3710', 'stroke="#ffea7e" stroke-width="1.5"') + glow(p)».
      // Combina el valor anterior de «s» con «dot(p, 20, '#fddd3710', 'stroke="#ffea7e" stroke-width="1.5"') +
      // …» mediante +=. Operaciones dot(p, 20, '#fddd3710', 'stroke="#ffea7e" stroke-width="1.5"') · glow(p).
      s += dot(p, 20, '#fddd3710', 'stroke="#ffea7e" stroke-width="1.5"') + glow(p)
    // Cierra el bloque o la expresión de hand.
    }
    // Aplica la función a cada entrada. Actualiza «s» a partir de «glow(pp[i])». Combina el valor anterior de
    // «s» con «glow(pp[i])» mediante +=. Operaciones defs[type].forEach(función de respuesta) · glow(pp[i]).
    defs[type].forEach((i) => (s += glow(pp[i])))
    // Devuelve «s + '</svg>'».
    return s + '</svg>'
  // Cierra el bloque o la expresión de hand.
  }
  // Las ocho fotografías son fotogramas LSC70ANH. Ver guide/CREDITOS.txt.
  // picture — Busca la imagen que representa la postura y el lado elegidos.
  // Parámetros → type → postura que se dibuja. left → indica si se representa la mano izquierda.
  // Devuelve el marcado que se inserta en la vista.
  function picture(type, left) {
    // Asocia «name» con «type === 'pinch' ? 't' : type». Escoge la alternativa según «type === 'pinch'».
    const name = type === 'pinch' ? 't' : type
    // Devuelve «'<span role="img" aria-label="Mano ' + (left ? 'izquierda' : 'derecha') + '" cla».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<span role="img" aria-label="Mano ' +
      // Escoge la alternativa según «left».
      (left ? 'izquierda' : 'derecha') +
      // Concatena este fragmento con el siguiente al generar la vista de picture.
      '" class="photo ref-' +
      // Concatena este fragmento con el siguiente al generar la vista de picture.
      name +
      // Escoge la alternativa según «left».
      (left ? '' : ' reflected') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '"></span>'
    // Cierra el bloque o la expresión de picture.
    )
  // Cierra el bloque o la expresión de picture.
  }
  // pose — Combina imagen, lateralidad y explicación de la postura.
  // Parámetros → type → postura que se dibuja. left → indica si se representa la mano izquierda. label →
  // etiqueta visible. caption → descripción bajo la imagen. letter = '' → letra de referencia. opts = {} →
  // opciones de dibujo.
  // Llamadas posibles → hand, picture.
  // Devuelve el marcado que se inserta en la vista.
  function pose(type, left, label, caption, letter = '', opts = {}) {
    // Asocia «draw» con «hand(type, left, opts)». Operaciones hand(type, left, opts).
    const draw = hand(type, left, opts)
    // Asocia «photo» con «type === 'change' ? '' : picture(type, left)». Escoge la alternativa según «type ===
    // 'change'». Operaciones picture(type, left).
    const photo = type === 'change' ? '' : picture(type, left)
    // Devuelve «'<div class="pose"><div class="visual">' + photo + draw + '</div>' + '<label>' +».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="pose"><div class="visual">' +
      // Concatena este fragmento con el siguiente al generar la vista de pose.
      photo +
      // Concatena este fragmento con el siguiente al generar la vista de pose.
      draw +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div>' +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<label>' +
      // Escoge la alternativa según «letter».
      (letter ? '<span class="letter">' + letter + '</span>' : '') +
      // Concatena este fragmento con el siguiente al generar la vista de pose.
      label +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</label><p>' +
      // Concatena este fragmento con el siguiente al generar la vista de pose.
      caption +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</p></div>'
    // Cierra el bloque o la expresión de pose.
    )
  // Cierra el bloque o la expresión de pose.
  }
  // pair — Sitúa dos señas juntas para explicar un comando bimanual.
  // Parámetros → a → primera mano. b → segunda mano. plus = false → muestra el signo de combinación.
  // Llamadas posibles → ic.
  // Devuelve el marcado que se inserta en la vista.
  function pair(a, b, plus = false) {
    // Devuelve «'<div class="pair">' + a + '<div class="mid">' + (plus ? '+' : ic('right')) + '<».
    return (
      // Escoge la alternativa según «plus». Operaciones ic('right').
      '<div class="pair">' + a + '<div class="mid">' + (plus ? '+' : ic('right')) + '</div>' + b + '</div>'
    // Cierra el bloque o la expresión de pair.
    )
  // Cierra el bloque o la expresión de pair.
  }

  // Devuelve «{ hand, pose, pair, picture }». Define el campo «hand». Define el campo «pose».
  return { hand, pose, pair, picture }
// Cierra el bloque o la expresión de guideIllustrations.
}
