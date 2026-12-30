'use strict'
// Proporciona dibujos y fotografías que explican las posturas sin activar la cámara.
function guideIllustrations(ic) {
  // Las listas representan articulaciones de referencia para dibujar gestos. No son datos de la
  // cámara del usuario.
  const raw = {
    v: [
      [0.0, 0.0, 0.0],
      [-22.8, -11.7, -23.9],
      [-34.3, -32.3, -44.0],
      [-12.2, -41.0, -62.8],
      [16.4, -49.3, -80.5],
      [-28.3, -97.2, -42.1],
      [-53.2, -139.9, -64.5],
      [-67.8, -167.8, -77.4],
      [-76.1, -193.8, -86.0],
      [2.9, -100.0, -43.6],
      [26.8, -142.4, -65.8],
      [50.8, -171.1, -76.8],
      [73.3, -197.6, -82.1],
      [25.3, -87.3, -46.1],
      [34.4, -80.4, -67.6],
      [18.1, -50.9, -66.2],
      [8.8, -35.7, -60.2],
      [43.3, -67.9, -51.2],
      [43.8, -53.9, -66.3],
      [27.8, -34.3, -62.5],
      [17.2, -23.4, -56.0],
    ],
    m: [
      [0.0, 0.0, 0.0],
      [-50.5, 22.5, -20.3],
      [-88.0, 45.4, -38.9],
      [-99.6, 80.5, -54.4],
      [-96.0, 110.5, -72.6],
      [-128.4, -8.2, -57.1],
      [-126.4, 63.1, -82.3],
      [-113.8, 108.2, -94.8],
      [-103.9, 140.9, -101.5],
      [-97.6, -21.8, -59.6],
      [-92.1, 61.2, -86.6],
      [-81.6, 114.9, -99.6],
      [-73.2, 152.9, -108.3],
      [-61.4, -22.4, -61.4],
      [-60.5, 63.0, -89.0],
      [-56.3, 114.0, -98.6],
      [-50.3, 146.9, -102.6],
      [-26.2, -12.1, -63.1],
      [-32.0, 59.0, -86.0],
      [-36.9, 100.1, -91.1],
      [-40.6, 127.4, -91.9],
    ],
    d: [
      [0.0, 0.0, 0.0],
      [-44.0, -6.5, 7.0],
      [-74.0, -22.2, 3.1],
      [-102.4, -26.6, -6.6],
      [-127.2, -35.5, -17.0],
      [-53.3, -86.3, 14.5],
      [-72.4, -113.1, 7.8],
      [-79.5, -131.4, 1.1],
      [-84.8, -146.9, -4.3],
      [-45.7, -89.0, 1.5],
      [-99.0, -98.0, -10.7],
      [-121.9, -75.4, -19.9],
      [-129.0, -55.4, -24.3],
      [-41.3, -84.7, -12.4],
      [-93.4, -92.4, -24.9],
      [-116.8, -68.6, -29.2],
      [-124.8, -47.4, -29.4],
      [-41.0, -74.2, -25.9],
      [-83.8, -77.7, -34.8],
      [-105.5, -65.3, -36.8],
      [-116.0, -50.3, -36.2],
    ],
    t: [
      [0.0, 0.0, 0.0],
      [-30.3, -8.4, -5.8],
      [-57.5, -26.9, -12.9],
      [-79.8, -38.3, -22.0],
      [-101.2, -42.0, -31.7],
      [-56.3, -74.4, 1.5],
      [-77.6, -69.6, -15.2],
      [-93.7, -57.7, -32.5],
      [-102.7, -48.0, -42.8],
      [-45.6, -89.0, -6.5],
      [-68.8, -123.4, -16.8],
      [-82.6, -149.5, -27.1],
      [-91.6, -172.8, -34.5],
      [-28.0, -92.7, -17.5],
      [-25.1, -137.0, -32.1],
      [-23.6, -165.1, -43.1],
      [-24.1, -188.8, -49.5],
      [-8.6, -84.6, -28.8],
      [8.7, -118.3, -40.4],
      [20.9, -141.1, -43.7],
      [29.2, -160.3, -45.5],
    ],
    p: [
      [0.0, 0.0, 0.0],
      [-14.8, 37.9, 4.6],
      [-32.5, 69.0, -1.5],
      [-39.3, 96.7, -11.2],
      [-43.5, 123.5, -19.3],
      [-92.7, 49.9, -1.6],
      [-126.4, 73.5, -19.4],
      [-121.1, 98.5, -28.5],
      [-107.8, 111.3, -32.3],
      [-91.2, 41.0, -12.8],
      [-108.1, 91.6, -27.8],
      [-96.2, 112.6, -29.5],
      [-88.5, 120.1, -28.7],
      [-78.6, 37.7, -25.6],
      [-60.6, 90.2, -37.0],
      [-44.2, 80.2, -32.1],
      [-43.6, 65.5, -27.8],
      [-60.6, 38.8, -38.8],
      [-38.1, 77.0, -45.9],
      [-24.0, 76.3, -43.1],
      [-25.8, 71.3, -40.4],
    ],
  }
  const handShapes = {
    palm: [
      [101, 204],
      [73, 179],
      [48, 145],
      [28, 127],
      [15, 103],
      [56, 103],
      [50, 68],
      [46, 43],
      [43, 22],
      [88, 92],
      [88, 55],
      [88, 28],
      [88, 6],
      [119, 95],
      [124, 60],
      [127, 36],
      [130, 18],
      [145, 110],
      [156, 86],
      [162, 71],
      [167, 57],
    ],
    fist: [
      [101, 204],
      [70, 180],
      [43, 157],
      [71, 144],
      [103, 144],
      [53, 106],
      [66, 117],
      [69, 139],
      [69, 159],
      [86, 101],
      [94, 114],
      [96, 137],
      [96, 158],
      [119, 106],
      [123, 117],
      [122, 141],
      [121, 160],
      [148, 115],
      [149, 125],
      [146, 143],
      [144, 158],
    ],
    change: [
      [101, 204],
      [70, 175],
      [58, 146],
      [86, 138],
      [113, 133],
      [56, 103],
      [50, 68],
      [46, 43],
      [43, 22],
      [88, 92],
      [88, 55],
      [88, 28],
      [88, 6],
      [119, 95],
      [124, 60],
      [127, 36],
      [130, 18],
      [145, 110],
      [147, 125],
      [130, 128],
      [114, 133],
    ],
    level: [
      [101, 204],
      [69, 185],
      [42, 162],
      [23, 136],
      [8, 120],
      [56, 103],
      [51, 67],
      [45, 43],
      [42, 22],
      [86, 101],
      [94, 114],
      [96, 137],
      [96, 158],
      [119, 106],
      [123, 117],
      [122, 141],
      [121, 160],
      [148, 115],
      [149, 125],
      [146, 143],
      [144, 158],
    ],
    pinch: [
      [101, 204],
      [70, 182],
      [43, 159],
      [20, 140],
      [13, 116],
      [56, 103],
      [35, 73],
      [13, 84],
      [13, 111],
      [88, 92],
      [88, 55],
      [88, 28],
      [88, 6],
      [119, 95],
      [124, 60],
      [127, 36],
      [130, 18],
      [145, 110],
      [156, 86],
      [162, 71],
      [167, 57],
    ],
  }
  const defs = {
    v: [8, 12],
    m: [8, 12, 16],
    t: [4, 8],
    d: [8],
    p: [8, 12],
    pinch: [4, 8],
    level: [4, 8],
    change: [4, 20],
    palm: [],
    fist: [],
  }
  // Construye los puntos de una mano de prueba.
  function hand(type, left = false, opts = {}) {
    let pts = (raw[type] || handShapes[type]).map(([x, y, z]) => [left ? -x : x, y])
    if (type === 'level' && opts.gap != null) {
      let g = opts.gap / 100,
        sg = left ? -1 : 1
      pts.splice(
        2,
        7,
        [sg * 42, 157],
        [sg * (21 - 6 * g), 128 + g * 17],
        [sg * (13 - 17 * g), 106 + g * 30],
        [sg * 56, 103],
        [sg * (33 + 28 * g), 66],
        [sg * (13 + 40 * g), 67 - 28 * g],
        [sg * (13 + 40 * g), 94 - 83 * g],
      )
    }
    const X = pts.map((p) => p[0]),
      Y = pts.map((p) => p[1]),
      wid = Math.max(...X) - Math.min(...X),
      ht = Math.max(...Y) - Math.min(...Y)
    const k = Math.min(196 / wid, 184 / ht, 1.18),
      cx = (Math.max(...X) + Math.min(...X)) / 2,
      cy = (Math.max(...Y) + Math.min(...Y)) / 2
    const pp = pts.map(([x, y]) => [+((x - cx) * k + 133).toFixed(2), +((y - cy) * k + 113).toFixed(2)])
    // Une las coordenadas de las articulaciones para trazar un dedo.
    const link = (ids) => ids.map((i) => pp[i].join(',')).join(' '),
      // Dibuja una articulación en las coordenadas de la ilustración.
      dot = (p, r, fill, extra = '') =>
        '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="' + r + '" fill="' + fill + '" ' + extra + '/>'
    const chains = [
      [0, 1, 2, 3, 4],
      [0, 5, 6, 7, 8],
      [9, 10, 11, 12],
      [13, 14, 15, 16],
      [0, 17, 18, 19, 20],
      [5, 9, 13, 17],
    ]
    const flesh = [
      [0, 1, 2, 3, 4],
      [5, 6, 7, 8],
      [9, 10, 11, 12],
      [13, 14, 15, 16],
      [17, 18, 19, 20],
    ]
    const palm = [0, 1, 2, 5, 9, 13, 17, 0]
    // Dibuja el contorno de la mano con el ancho y color solicitados.
    const skin = (color, w) =>
      '<polygon points="' +
      link(palm) +
      '" fill="' +
      color +
      '" stroke="' +
      color +
      '" stroke-width="' +
      (24 + w) +
      '"/>' +
      flesh
        .map(
          (f, i) =>
            '<polyline points="' +
            link(f) +
            '" fill="none" stroke="' +
            color +
            '" stroke-width="' +
            ((i === 4 ? 20 : i === 0 ? 24 : 22) + w) +
            '"/>',
        )
        .join('')
    let s =
      '<svg aria-hidden="true" class="hand" viewBox="0 0 266 226"><ellipse cx="133" cy="113" rx="107" ry="107" fill="#9c8bee09" stroke="#b8a6ed26" stroke-dasharray="2 6"/>' +
      skin('#beafff', 3) +
      skin('#7566bb', 0)
    flesh.forEach(
      (f, i) =>
        (s +=
          '<polyline points="' +
          link(f) +
          '" stroke="' +
          (i ? '#9585df' : '#a292ee') +
          '" stroke-width="' +
          (i === 4 ? 17 : 19) +
          '" fill="none"/>'),
    )
    s += chains
      .map(
        (id) =>
          '<polyline points="' +
          link(id) +
          '" stroke="#e9e3ff" stroke-width="2.4" opacity=".88" fill="none"/>',
      )
      .join('')
    pp.forEach((p, i) => {
      if (!defs[type].includes(i))
        s += dot(p, i === 0 ? 5.8 : 3.7, '#f7f4ff', 'stroke="#554887" stroke-width="1.2"')
    })
    // Resalta la yema relevante para identificar el gesto.
    const glow = (p) =>
      dot(p, 14, '#fddd3730') + dot(p, 7.1, '#fddd37', 'stroke="#403343" stroke-width="1.5"')
    if (type === 'level')
      s +=
        '<polyline points="' +
        link([4, 8]) +
        '" fill="none" stroke="#fddd37" stroke-width="2.5" stroke-dasharray="4 5"/>'
    if (type === 'palm' && opts.center !== false) {
      let p = [(pp[5][0] + pp[17][0] + pp[0][0]) / 3, (pp[9][1] + pp[0][1]) / 2]
      s += dot(p, 20, '#fddd3710', 'stroke="#ffea7e" stroke-width="1.5"') + glow(p)
    }
    defs[type].forEach((i) => (s += glow(pp[i])))
    return s + '</svg>'
  }
  // Las ocho fotografías son fotogramas LSC70ANH. Ver guide/CREDITOS.txt.
  // Busca la imagen que representa la postura y el lado elegidos.
  function picture(type, left) {
    const name = type === 'pinch' ? 't' : type
    return (
      '<span role="img" aria-label="Mano ' +
      (left ? 'izquierda' : 'derecha') +
      '" class="photo ref-' +
      name +
      (left ? '' : ' reflected') +
      '"></span>'
    )
  }
  // Combina imagen, lateralidad y explicación de la postura.
  function pose(type, left, label, caption, letter = '', opts = {}) {
    const draw = hand(type, left, opts)
    const photo = type === 'change' ? '' : picture(type, left)
    return (
      '<div class="pose"><div class="visual">' +
      photo +
      draw +
      '</div>' +
      '<label>' +
      (letter ? '<span class="letter">' + letter + '</span>' : '') +
      label +
      '</label><p>' +
      caption +
      '</p></div>'
    )
  }
  // Sitúa dos señas juntas para explicar un comando bimanual.
  function pair(a, b, plus = false) {
    return (
      '<div class="pair">' + a + '<div class="mid">' + (plus ? '+' : ic('right')) + '</div>' + b + '</div>'
    )
  }

  return { hand, pose, pair, picture }
}
