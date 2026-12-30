// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// Un diálogo con estilos aislados para no interferir con el teclado y los paneles flotantes.
// openGestureGuide — Abre el tutorial en el modo actual y mantiene sus controles aislados de la interfaz
// principal.
// Parámetros → mode → modo de entrada al tutorial. state → estado actual de la aplicación. send → función que
// comunica una orden al motor.
// Llamadas posibles → document.getElementById, document.createElement, dialog.setAttribute, host.attachShadow,
// dialog.append, root.append, document.getElementById('guideStyles').content.clone…, document.body.append,
// guideIllustrations, Object.keys, guideDemos, root.addEventListener, dialog.addEventListener,
// dialog.showModal, go, menu.
// No retorna un valor explícito. Al terminar devuelve undefined.
function openGestureGuide(mode, state, send) {
  // Evalúa «document.getElementById('gestureGuide')» antes de entrar en esta rama. Localiza el control por su
  // identificador. Termina la función en este punto. Operaciones document.getElementById('gestureGuide').
  if (document.getElementById('gestureGuide')) return
  // Asocia «dialog» con «document.createElement('dialog')». Operaciones document.createElement('dialog').
  const dialog = document.createElement('dialog')
  // Actualiza «dialog.id» a partir de «'gestureGuide'».
  dialog.id = 'gestureGuide'
  // Actualiza un atributo del elemento. Operaciones dialog.setAttribute('aria-label', 'Guía de gestos').
  dialog.setAttribute('aria-label', 'Guía de gestos')
  // Asocia «host» con «document.createElement('div')». Operaciones document.createElement('div').
  const host = document.createElement('div'),
    // Asocia «root» con «host.attachShadow({ mode: 'open' })». Define el campo «mode». Operaciones
    // host.attachShadow({ mode: 'open' }).
    root = host.attachShadow({ mode: 'open' })
  // Operaciones dialog.append(host).
  dialog.append(host)
  // Localiza el control por su identificador. Operaciones
  // root.append(document.getElementById('guideStyles').co…) ·
  // document.getElementById('guideStyles').content.cloneNode(true) · document.getElementById('guideStyles').
  root.append(document.getElementById('guideStyles').content.cloneNode(true))
  // Asocia «surface» con «document.createElement('div')». Operaciones document.createElement('div').
  const surface = document.createElement('div')
  // Actualiza «surface.id» a partir de «'app'».
  surface.id = 'app'
  // Operaciones root.append(surface).
  root.append(surface)
  // Operaciones document.body.append(dialog).
  document.body.append(dialog)
  // el — Limita la búsqueda de controles al interior de la guía. Operaciones root.getElementById(id).
  // Parámetros → id → identificador del elemento del documento.
  // Llamadas posibles → root.getElementById.
  // Retornos con valor → root.getElementById(id).
  const el = (id) => root.getElementById(id)
  // ic — Recupera el símbolo que acompaña la explicación.
  // Parámetros → k → clave del control o de la opción.
  // Llamadas posibles → icon.
  // Retornos con valor → k === 'clock' ? '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><…
  const ic = (k) =>
    // Escoge la alternativa según «k === 'clock'».
    k === 'clock'
      // Si se cumple la condición anterior, elige esta variante de la vista.
      ? '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
      // Escoge la alternativa según «k === 'chev'».
      : k === 'chev'
        // Si se cumple la condición anterior, elige esta variante de la vista.
        ? '<svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg>'
        // Genera un icono vectorial. Operaciones icon(k).
        : icon(k)
  // Asocia «{ hand, picture, pose, pair }» con «guideIllustrations(ic)». Define el campo «hand». Define el
  // campo «picture». Operaciones guideIllustrations(ic).
  const { hand, picture, pose, pair } = guideIllustrations(ic)
  // btn — Construye un botón con la acción que reconocerá el controlador de clics.
  // Parámetros → txt → texto del botón. action → acción asociada al botón. cls = '' → clase CSS adicional.
  // Devuelve el marcado que se inserta en la vista.
  const btn = (txt, action, cls = '') =>
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<button type="button" class="' + cls + '" data-guide="' + action + '">' + txt + '</button>'
  // Asocia «nav» con «[ ['Mouse', 'mouse', ['Cómo entrar', 'Clic y arrastre', 'Desplazamiento', 'Tipos».
  const nav = [
    // Agrupa datos de la guía que se mostrarán juntos en la sección openGestureGuide.
    ['Mouse', 'mouse', ['Cómo entrar', 'Clic y arrastre', 'Desplazamiento', 'Tipos de cursor']],
    // Agrupa datos de la guía que se mostrarán juntos en la sección openGestureGuide.
    ['Multimedia', 'volume', ['Cómo entrar', 'Cambiar submodo', 'Niveles', 'Flechas', 'Reproductor']],
    // Agrupa datos de la guía que se mostrarán juntos en la sección openGestureGuide.
    ['Teclado', 'keyboard', ['Cómo entrar', 'Escribir', 'Mostrar y ocultar']],
    // Agrupa datos de la guía que se mostrarán juntos en la sección openGestureGuide.
    ['Atajos', 'hand', ['Mostrar y ocultar', 'Pausar y reanudar', 'Todos los atajos']],
  // Cierra el bloque o la expresión de openGestureGuide.
  ]
  // Asocia «letters» con «{ M: [ 'Activa el mouse', 'El centro de tu palma izquierda mueve el cursor. Cada».
  const letters = {
    // Define el campo «M».
    M: [
      // Aporta al ejemplo de la guía el valor «'Activa el mouse'».
      'Activa el mouse',
      // Aporta al ejemplo de la guía el valor «'El centro de tu palma izquierda mueve el cursor. Cada puño
      // c…».
      'El centro de tu palma izquierda mueve el cursor. Cada puño controla un botón.',
      // Aporta al ejemplo de la guía el valor «'Orienta el índice, el medio y el anular hacia abajo, uno
      // jun…».
      'Orienta el índice, el medio y el anular hacia abajo, uno junto al otro.',
      // Aporta al ejemplo de la guía el valor «'1'».
      '1',
    // Cierra el bloque o la expresión de openGestureGuide.
    ],
    // Define el campo «D».
    D: [
      // Aporta al ejemplo de la guía el valor «'Entra en Multimedia'».
      'Entra en Multimedia',
      // Aporta al ejemplo de la guía el valor «'Vuelves al último submodo que usaste. Para ir directo a
      // Nive…».
      'Vuelves al último submodo que usaste. Para ir directo a Niveles desde Mouse oculto, recoge el teclado y junta pulgar y meñique derechos en el centro.',
      // Aporta al ejemplo de la guía el valor «'Levanta el índice y curva los otros tres dedos hacia el
      // pulg…».
      'Levanta el índice y curva los otros tres dedos hacia el pulgar.',
      // Aporta al ejemplo de la guía el valor «'2'».
      '2',
    // Cierra el bloque o la expresión de openGestureGuide.
    ],
    // Define el campo «T».
    T: [
      // Aporta al ejemplo de la guía el valor «'Abre el teclado'».
      'Abre el teclado',
      // Aporta al ejemplo de la guía el valor «'Puedes escribir en la app o usar el teclado flotante sobre
      // o…».
      'Puedes escribir en la app o usar el teclado flotante sobre otra ventana.',
      // Aporta al ejemplo de la guía el valor «'Junta el índice con el pulgar y deja los otros tres dedos
      // ex…».
      'Junta el índice con el pulgar y deja los otros tres dedos extendidos.',
      // Aporta al ejemplo de la guía el valor «'3'».
      '3',
    // Cierra el bloque o la expresión de openGestureGuide.
    ],
    // Define el campo «V».
    V: [
      // Aporta al ejemplo de la guía el valor «'Muestra u oculta la app'».
      'Muestra u oculta la app',
      // Aporta al ejemplo de la guía el valor «'Con la cámara encendida, repite el gesto para recuperar la
      // v…».
      'Con la cámara encendida, repite el gesto para recuperar la ventana.',
      // Aporta al ejemplo de la guía el valor «'Extiende el índice y el medio en V. Dobla los demás dedos.'».
      'Extiende el índice y el medio en V. Dobla los demás dedos.',
      // Aporta al ejemplo de la guía el valor «'V'».
      'V',
    // Cierra el bloque o la expresión de openGestureGuide.
    ],
    // Define el campo «P».
    P: [
      // Aporta al ejemplo de la guía el valor «'Pausa o reanuda los gestos'».
      'Pausa o reanuda los gestos',
      // Aporta al ejemplo de la guía el valor «'La cámara sigue encendida. Repite este atajo para recuperar
      // …».
      'La cámara sigue encendida. Repite este atajo para recuperar el control.',
      // Aporta al ejemplo de la guía el valor «'Inclina la muñeca y orienta el índice y el medio hacia
      // abajo…».
      'Inclina la muñeca y orienta el índice y el medio hacia abajo, como en la guía.',
      // Aporta al ejemplo de la guía el valor «'0'».
      '0',
    // Cierra el bloque o la expresión de openGestureGuide.
    ],
  // Cierra el bloque o la expresión de openGestureGuide.
  }
  // Asocia «target» con «{ M: [0, 0], D: [1, 0], T: [2, 0], V: [3, 0], P: [3, 1] }». Define el campo «M».
  // Define el campo «D».
  const target = { M: [0, 0], D: [1, 0], T: [2, 0], V: [3, 0], P: [3, 1] }
  // Asocia «g» con «0».
  let g = 0,
    // Asocia «i» con «0».
    i = 0,
    // Asocia «n» con «0».
    n = 0,
    // Asocia «home» con «false».
    home = false,
    // Asocia «choice» con «0».
    choice = 0
  // Asocia «shortcuts» con «Object.keys(letters)». Operaciones Object.keys(letters).
  const shortcuts = Object.keys(letters)
  // enter — Compone la postura de acceso con V y la letra de destino.
  // Parámetros → letter → letra de referencia.
  // Llamadas posibles → pose, letter.toLowerCase, (state.cfg.hold_ms / 1000).toLocaleString, pair.
  // Retornos con valor → [ title, sub, reversed ? pair(right, left, true) : pair(left, right, true)…
  function enter(letter) {
    // Asocia «[title, sub, caption, key]» con «letters[letter]».
    let [title, sub, caption, key] = letters[letter]
    // Asocia «reversed» con «state.cfg.dominant === 'left'».
    const reversed = state.cfg.dominant === 'left'
    // Asocia «left» con «pose( 'v', !reversed, reversed ? 'Mano derecha' : 'Mano izquierda', 'Separa el í».
    // Operaciones pose('v', !reversed, reversed ? 'Mano derecha' : 'Mano izquier…, 'Separa el índice y el
    // medio en V.…
    const left = pose(
      // Aporta al ejemplo de la guía el valor «'v'».
      'v',
      // Forma parte de la configuración de la vista enter y aporta «!reversed,».
      !reversed,
      // Escoge la alternativa según «reversed».
      reversed ? 'Mano derecha' : 'Mano izquierda',
      // Aporta al ejemplo de la guía el valor «'Separa el índice y el medio en V. Dobla los demás dedos.'».
      'Separa el índice y el medio en V. Dobla los demás dedos.',
      // Aporta al ejemplo de la guía el valor «'V'».
      'V',
    // Cierra el bloque o la expresión de enter.
    )
    // Asocia «right» con «pose( letter.toLowerCase(), reversed, reversed ? 'Mano izquierda' : 'Mano derech».
    // Operaciones pose(letter.toLowerCase(), reversed, reversed ? 'Mano izquierda' : 'Mano derec…, caption,
    // letter).
    const right = pose(
      // Operaciones letter.toLowerCase().
      letter.toLowerCase(),
      // Forma parte de la configuración de la vista enter y aporta «reversed,».
      reversed,
      // Escoge la alternativa según «reversed».
      reversed ? 'Mano izquierda' : 'Mano derecha',
      // Forma parte de la configuración de la vista enter y aporta «caption,».
      caption,
      // Forma parte de la configuración de la vista enter y aporta «letter,».
      letter,
    // Cierra el bloque o la expresión de enter.
    )
    // Asocia «seconds» con «(state.cfg.hold_ms / 1000).toLocaleString('es-CO', { maximumFractionDigits: 3 })».
    // Define el campo «maximumFractionDigits». Operaciones (state.cfg.hold_ms / 1000).toLocaleString('es-CO',
    // { maximumFractionDigits: 3 }).
    const seconds = (state.cfg.hold_ms / 1000).toLocaleString('es-CO', { maximumFractionDigits: 3 })
    // Evalúa «letter === 'V'» antes de entrar en esta rama.
    if (letter === 'V')
      // Actualiza «sub» a partir de «'Pulsa «Modo oculto» o forma dos V. La cámara encendida sigue leyendo
      // gestos. Re».
      sub =
        // Aporta al ejemplo de la guía el valor «'Pulsa «Modo oculto» o forma dos V. La cámara encendida
        // sigue…».
        'Pulsa «Modo oculto» o forma dos V. La cámara encendida sigue leyendo gestos. Repite V + V o usa Ctrl + Alt + V para volver.'
    // Evalúa «letter === 'M' && state.cfg.pointer_mode === 'index'» antes de entrar en esta rama.
    if (letter === 'M' && state.cfg.pointer_mode === 'index')
      // Actualiza «sub» a partir de «'Tienes activo Índice y pinzas. En Ajustes puedes elegir Palma izquierda
      // y puños».
      sub =
        // Aporta al ejemplo de la guía el valor «'Tienes activo Índice y pinzas. En Ajustes puedes elegir
        // Palm…».
        'Tienes activo Índice y pinzas. En Ajustes puedes elegir Palma izquierda y puños para practicar esta guía.'

    // Devuelve «[ title, sub, reversed ? pair(right, left, true) : pair(left, right, true), '<b>».
    return [
      // Forma parte de la configuración de la vista enter y aporta «title,».
      title,
      // Forma parte de la configuración de la vista enter y aporta «sub,».
      sub,
      // Escoge la alternativa según «reversed». Operaciones pair(right, left, true) · pair(left, right, true).
      reversed ? pair(right, left, true) : pair(left, right, true),
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<b>Mantén las dos señas a la vez durante ' +
        // Concatena este fragmento con el siguiente al generar la vista de enter.
        seconds +
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        ' s.</b> Suelta la V antes de repetir el atajo.',
      // Aporta al ejemplo de la guía el valor «'clock'».
      'clock',
      // Forma parte de la configuración de la vista enter y aporta «key,».
      key,
    // Cierra el bloque o la expresión de enter.
    ]
  // Cierra el bloque o la expresión de enter.
  }
  // Asocia «acts» con «['Niveles', 'Flechas', 'Reproductor']».
  const acts = ['Niveles', 'Flechas', 'Reproductor']

  // tabs — Genera el selector de apartados del tutorial.
  // Parámetros → items → pestañas disponibles.
  // Llamadas posibles → items.map((v, j) => btn(v, 'tab:' + j + '', j === n …, items.map.
  // Devuelve el marcado que se inserta en la vista.
  const tabs = (items) =>
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<div class="tabs">' +
    // Une las partes de texto. Transforma cada elemento para construir una lista nueva. Construye el botón con
    // su acción. Operaciones items.map(función de respuesta) · btn(v, 'tab:' + j + '', j === n ? 'active' :
    // '').
    items.map((v, j) => btn(v, 'tab:' + j + '', j === n ? 'active' : '')).join('') +
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '</div>'
  // strip — Construye la banda de navegación de la guía.
  // Sin parámetros explícitos.
  // Llamadas posibles → acts .map((v, j) => btn( ic(['brightness', 'tablet',…, acts .map, ic.
  // Devuelve el marcado que se inserta en la vista.
  const strip = () =>
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<div class="cycle">' +
    // Transforma cada elemento para construir una lista nueva. Operaciones acts .map(función de respuesta).
    acts
      // Ejecuta «.map» dentro de strip.
      .map((v, j) =>
        // Construye el botón con su acción. Operaciones btn(ic(['brightness', 'tablet', 'play'][j]) +…,
        // 'go:1:' + (j + 2) + '', choice === j ? 'current' : …
        btn(
          // Operaciones ic(['brightness', 'tablet', 'play'][j]).
          ic(['brightness', 'tablet', 'play'][j]) + v,
          // Aporta al ejemplo de la guía el valor «'go:1:' + (j + 2) + ''».
          'go:1:' + (j + 2) + '',
          // Escoge la alternativa según «choice === j».
          choice === j ? 'current' : '',
        // Cierra el bloque o la expresión de strip.
        ),
      // Cierra el bloque o la expresión de strip.
      )
      // Operaciones ic('right').
      .join(ic('right')) +
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '</div>'
  // Asocia «cycleTip» con «'<b>Para cambiar de submodo</b>, junta pulgar y meñique de una mano durante 0,14».
  const cycleTip =
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<b>Para cambiar de submodo</b>, junta pulgar y meñique de una mano durante 0,14 s y sepáralos.'
  // slide — Decide qué instrucciones y ejemplos corresponden al paso actual.
  // Sin parámetros explícitos.
  // Llamadas posibles → enter, tabs, pair, pose, hand, ic, strip, btn, levels, zones, keyboard, floatView,
  // shortcuts .map((c, j) => btn( '<span class="keypair"…, shortcuts .map.
  // Retornos con valor → enter(['M', 'D', 'T', 'V'][g]) o [ 'Índice y pinzas', 'Mueve el índice de la mano ' +
  // side + ' dentro del m… o [ 'Apunta, presiona y suelta', 'Mueve la palma izquierda dentro del rectán… o [
  // 'Desplázate por una página', 'Usa el pulgar y el índice de la mano izqui… o [ 'Elige el recorrido del
  // cursor', 'En Mouse, abre Cursor y elige cómo se … o [ 'Cambia de submodo', 'Puedes hacerlo con cualquiera
  // de las manos, en cua… o [ 'Ajusta el brillo y el volumen', 'La barra izquierda muestra el brillo y… o [
  // player ? 'Controla la reproducción' : 'Navega por tercios', 'Oculta la a… o [ 'Escribe con el mouse',
  // state.cfg.pointer_mode === 'index' ? 'Usa la pin… o [ 'Usa el teclado sobre Windows', 'Pulsa «Usar en
  // Windows» y elige un camp… o enter('P') o [ 'Atajos de dos manos', 'Forma la V con la mano de control y la
  // letra con…
  function slide() {
    // Evalúa «i === 0» antes de entrar en esta rama. Devuelve «enter(['M', 'D', 'T', 'V'][g])». Operaciones
    // enter(['M', 'D', 'T', 'V'][g]).
    if (i === 0) return enter(['M', 'D', 'T', 'V'][g])
    // Evalúa «g === 0» antes de entrar en esta rama.
    if (g === 0) {
      // Evalúa «state.cfg.pointer_mode === 'index' && i <= 2» antes de entrar en esta rama.
      if (state.cfg.pointer_mode === 'index' && i <= 2) {
        // Asocia «side» con «state.cfg.dominant === 'left' ? 'izquierda' : 'derecha'». Escoge la alternativa
        // según «state.cfg.dominant === 'left'».
        const side = state.cfg.dominant === 'left' ? 'izquierda' : 'derecha'
        // Asocia «[primary, secondary]» con «{ index_middle: ['índice', 'medio'], middle_ring: ['medio',
        // 'anular'], ring_midd».
        const [primary, secondary] = {
          // Define el campo «index_middle».
          index_middle: ['índice', 'medio'],
          // Define el campo «middle_ring».
          middle_ring: ['medio', 'anular'],
          // Define el campo «ring_middle».
          ring_middle: ['anular', 'medio'],
        // Forma parte de la configuración de la vista slide y aporta «}[state.cfg.clicks]».
        }[state.cfg.clicks]
        // Devuelve «[ 'Índice y pinzas', 'Mueve el índice de la mano ' + side + ' dentro del marco p».
        return [
          // Aporta al ejemplo de la guía el valor «'Índice y pinzas'».
          'Índice y pinzas',
          // Aporta al ejemplo de la guía el valor «'Mueve el índice de la mano ' + side + ' dentro del marco
          // par…».
          'Mueve el índice de la mano ' + side + ' dentro del marco para apuntar.',
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<div class="inside"><h3>Clic izquierdo</h3><p>Junta pulgar y ' +
            // Concatena este fragmento con el siguiente al generar la vista de slide.
            primary +
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '. Mantén el contacto al mover para arrastrar.</p><br><h3>Clic derecho</h3><p>Junta pulgar y ' +
            // Concatena este fragmento con el siguiente al generar la vista de slide.
            secondary +
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '. Separa las yemas para soltar.</p><br><h3>Desplazamiento</h3><p>' +
            // Escoge la alternativa según «primary === 'índice'».
            (primary === 'índice'
              // Si se cumple la condición anterior, elige esta variante de la vista.
              ? 'El índice está asignado al clic. Elige otra combinación para desplazar.'
              // Concatena este fragmento con el siguiente al generar la vista de slide.
              : 'Junta pulgar e índice y mueve la mano verticalmente.') +
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '</p></div>',
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          'En <b>Ajustes</b> puedes elegir Palma izquierda y puños o cambiar los dedos de cada clic.',
          // Aporta al ejemplo de la guía el valor «'settings'».
          'settings',
        // Cierra el bloque o la expresión de slide.
        ]
      // Cierra el bloque o la expresión de slide.
      }
      // Evalúa «i === 1» antes de entrar en esta rama.
      if (i === 1)
        // Devuelve «[ 'Apunta, presiona y suelta', 'Mueve la palma izquierda dentro del rectángulo d».
        return [
          // Aporta al ejemplo de la guía el valor «'Apunta, presiona y suelta'».
          'Apunta, presiona y suelta',
          // Aporta al ejemplo de la guía el valor «'Mueve la palma izquierda dentro del rectángulo de la
          // cámara …».
          'Mueve la palma izquierda dentro del rectángulo de la cámara para apuntar.',
          // Operaciones tabs(['Clic izquierdo', 'Clic derecho', 'Arras…).
          tabs(['Clic izquierdo', 'Clic derecho', 'Arrastrar']) +
            // Operaciones pair(pose( 'palm', n !== 1, n === 1 ? 'Abre la…, pose( 'fist', n !== 1, n === 2 ?
            // 'Mantén …).
            pair(
              // Operaciones pose('palm', n !== 1, n === 1 ? 'Abre la derecha' : 'Abre la iz…, n === 1 ?
              // 'Mantén la izquierda en…
              pose(
                // Aporta al ejemplo de la guía el valor «'palm'».
                'palm',
                // Forma parte de la configuración de la vista slide y aporta «n !== 1,».
                n !== 1,
                // Escoge la alternativa según «n === 1».
                n === 1 ? 'Abre la derecha' : 'Abre la izquierda',
                // Escoge la alternativa según «n === 1».
                n === 1
                  // Si se cumple la condición anterior, elige esta variante de la vista.
                  ? 'Mantén la izquierda en el área activa para seguir apuntando.'
                  // Elige esta alternativa cuando la condición anterior es falsa.
                  : 'Coloca el cursor sobre el objeto con el centro de la palma.',
                // Aporta al ejemplo de la guía el valor «''».
                '',
                // Define el campo «center».
                { center: n !== 1 },
              // Cierra el bloque o la expresión de slide.
              ),
              // Operaciones pose('fist', n !== 1, n === 2 ? 'Mantén el puño cerrado' : 'Cie…, n === 2 ? 'Mueve
              // la mano con el o…
              pose(
                // Aporta al ejemplo de la guía el valor «'fist'».
                'fist',
                // Forma parte de la configuración de la vista slide y aporta «n !== 1,».
                n !== 1,
                // Escoge la alternativa según «n === 2».
                n === 2 ? 'Mantén el puño cerrado' : 'Cierra el puño',
                // Escoge la alternativa según «n === 2».
                n === 2
                  // Si se cumple la condición anterior, elige esta variante de la vista.
                  ? 'Mueve la mano con el objeto y ábrela en el destino.'
                  // Elige esta alternativa cuando la condición anterior es falsa.
                  : 'Al cerrar presionas el botón. Abre la misma mano para soltarlo.',
              // Cierra el bloque o la expresión de slide.
              ),
            // Cierra el bloque o la expresión de slide.
            ),
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<b>Para activar un botón o una tecla de Visual Control</b>, suelta sobre el mismo elemento donde empezaste.',
          // Aporta al ejemplo de la guía el valor «'mouse'».
          'mouse',
        // Cierra el bloque o la expresión de slide.
        ]
      // Evalúa «i === 2» antes de entrar en esta rama.
      if (i === 2)
        // Devuelve «[ 'Desplázate por una página', 'Usa el pulgar y el índice de la mano izquierda p».
        return [
          // Aporta al ejemplo de la guía el valor «'Desplázate por una página'».
          'Desplázate por una página',
          // Aporta al ejemplo de la guía el valor «'Usa el pulgar y el índice de la mano izquierda para mover
          // el…».
          'Usa el pulgar y el índice de la mano izquierda para mover el contenido.',
          // Operaciones pair(pose( 'palm', true, 'Apunta a la ventana'…, pose( 'pinch', true, 'Junta pulgar e
          // índi…).
          pair(
            // Operaciones pose('palm', true, 'Apunta a la ventana', 'Deja la palma dentro del área activa y
            // u…).
            pose(
              // Aporta al ejemplo de la guía el valor «'palm'».
              'palm',
              // Aporta al ejemplo de la guía el valor «true».
              true,
              // Aporta al ejemplo de la guía el valor «'Apunta a la ventana'».
              'Apunta a la ventana',
              // Aporta al ejemplo de la guía el valor «'Deja la palma dentro del área activa y ubica el cursor
              // sobre…».
              'Deja la palma dentro del área activa y ubica el cursor sobre la página.',
            // Cierra el bloque o la expresión de slide.
            ),
            // Operaciones pose('pinch', true, 'Junta pulgar e índice', 'Mantén el contacto y mueve la mano
            // hacia…).
            pose(
              // Aporta al ejemplo de la guía el valor «'pinch'».
              'pinch',
              // Aporta al ejemplo de la guía el valor «true».
              true,
              // Aporta al ejemplo de la guía el valor «'Junta pulgar e índice'».
              'Junta pulgar e índice',
              // Aporta al ejemplo de la guía el valor «'Mantén el contacto y mueve la mano hacia arriba o
              // abajo.'».
              'Mantén el contacto y mueve la mano hacia arriba o abajo.',
            // Cierra el bloque o la expresión de slide.
            ),
          // Cierra el bloque o la expresión de slide.
          ),
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<b>Separa las yemas</b> para soltar el desplazamiento y volver a apuntar.',
          // Aporta al ejemplo de la guía el valor «'hand'».
          'hand',
        // Cierra el bloque o la expresión de slide.
        ]
      // Devuelve «[ 'Elige el recorrido del cursor', 'En Mouse, abre Cursor y elige cómo se compor».
      return [
        // Aporta al ejemplo de la guía el valor «'Elige el recorrido del cursor'».
        'Elige el recorrido del cursor',
        // Aporta al ejemplo de la guía el valor «'En Mouse, abre Cursor y elige cómo se comporta el puntero
        // al…».
        'En Mouse, abre Cursor y elige cómo se comporta el puntero al entrar en el marco.',
        // Operaciones tabs(['Lineal', 'Tableta', 'Dibujo']).
        tabs(['Lineal', 'Tableta', 'Dibujo']) +
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<div class="mapDemo"><div><span class="small">Área de cámara</span><div class="mapFrame">' +
          // Escoge la alternativa según «n === 2». Operaciones hand(n === 2 ? 'fist' : 'palm', true).
          hand(n === 2 ? 'fist' : 'palm', true) +
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '</div></div>' +
          // Operaciones ic('right').
          ic('right') +
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<div><span class="small">Pantalla</span><div class="mapFrame monitor m' +
          // Concatena este fragmento con el siguiente al generar la vista de slide.
          n +
          // Concatena este fragmento con el siguiente al generar la vista de slide.
          '">' +
          // Escoge la alternativa según «n === 2».
          (n === 2
            // Si se cumple la condición anterior, elige esta variante de la vista.
            ? '<svg class="line" viewBox="0 0 190 100"><path d="M18 75Q40 0 72 52T151 30" stroke="#fddd37" stroke-width="4"/></svg>'
            // Concatena este fragmento con el siguiente al generar la vista de slide.
            : '') +
          // Operaciones ic('mouse').
          ic('mouse') +
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '</div></div></div><p class="inside">' +
          // Agrupa datos de la guía que se mostrarán juntos en la sección slide.
          [
            // Aporta al ejemplo de la guía el valor «'Al salir y volver, continúas desde la última posición
            // del cu…».
            'Al salir y volver, continúas desde la última posición del cursor.',
            // Aporta al ejemplo de la guía el valor «'Al volver, el puntero salta al punto equivalente de la
            // panta…».
            'Al volver, el puntero salta al punto equivalente de la pantalla sin hacer clic.',
            // Aporta al ejemplo de la guía el valor «'Cierra el puño izquierdo y muévelo para trazar. Abre la
            // mano…».
            'Cierra el puño izquierdo y muévelo para trazar. Abre la mano para terminar.',
          // Concatena este fragmento con el siguiente al generar la vista de slide.
          ][n] +
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '</p>',
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '<b>Prueba el recorrido</b> con «Ver cámara». Los controles siguen activos mientras miras la vista previa.',
        // Aporta al ejemplo de la guía el valor «'camera'».
        'camera',
      // Cierra el bloque o la expresión de slide.
      ]
    // Cierra el bloque o la expresión de slide.
    }
    // Evalúa «g === 1» antes de entrar en esta rama.
    if (g === 1) {
      // Evalúa «i === 1» antes de entrar en esta rama.
      if (i === 1)
        // Devuelve «[ 'Cambia de submodo', 'Puedes hacerlo con cualquiera de las manos, en cualquier».
        return [
          // Aporta al ejemplo de la guía el valor «'Cambia de submodo'».
          'Cambia de submodo',
          // Aporta al ejemplo de la guía el valor «'Puedes hacerlo con cualquiera de las manos, en cualquier
          // ter…».
          'Puedes hacerlo con cualquiera de las manos, en cualquier tercio de la cámara.',
          // Operaciones strip().
          strip() +
            // Operaciones pair(pose('palm', false, 'Abre una mano', 'Dej…, pose( 'change', false, 'Junta
            // pulgar y me…).
            pair(
              // Operaciones pose('palm', false, 'Abre una mano', 'Deja el índice, el medio y el anular ext…,
              // '', { center: fals…
              pose('palm', false, 'Abre una mano', 'Deja el índice, el medio y el anular extendidos.', '', {
                // Define el campo «center».
                center: false,
              // Forma parte de la configuración de la vista slide y aporta «}),».
              }),
              // Operaciones pose('change', false, 'Junta pulgar y meñique', 'Mantén las yemas juntas 0,14 s.
              // Sepárala…).
              pose(
                // Aporta al ejemplo de la guía el valor «'change'».
                'change',
                // Forma parte de la configuración de la vista slide y aporta «false,».
                false,
                // Aporta al ejemplo de la guía el valor «'Junta pulgar y meñique'».
                'Junta pulgar y meñique',
                // Aporta al ejemplo de la guía el valor «'Mantén las yemas juntas 0,14 s. Sepáralas antes de
                // repetir.'».
                'Mantén las yemas juntas 0,14 s. Sepáralas antes de repetir.',
              // Cierra el bloque o la expresión de slide.
              ),
            // Concatena este fragmento con el siguiente al generar la vista de slide.
            ) +
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '<div class="testbtn">' +
            // Construye el botón con su acción. Operaciones btn(ic('cycle') + 'Simular pinza', 'cycle',
            // 'border') · ic('cycle').
            btn(ic('cycle') + 'Simular pinza', 'cycle', 'border') +
            // Añade al HTML del componente los elementos que se ven en esta plantilla.
            '</div>',
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<b>Cada pinza avanza un paso.</b> Después de Reproductor vuelves a Niveles. Si estás ajustando un nivel, confírmalo o cancélalo primero.',
          // Aporta al ejemplo de la guía el valor «'cycle'».
          'cycle',
        // Cierra el bloque o la expresión de slide.
        ]
      // Evalúa «i === 2» antes de entrar en esta rama.
      if (i === 2)
        // Devuelve «[ 'Ajusta el brillo y el volumen', 'La barra izquierda muestra el brillo y la de».
        return [
          // Aporta al ejemplo de la guía el valor «'Ajusta el brillo y el volumen'».
          'Ajusta el brillo y el volumen',
          // Aporta al ejemplo de la guía el valor «'La barra izquierda muestra el brillo y la derecha, el
          // volume…».
          'La barra izquierda muestra el brillo y la derecha, el volumen. Usa la mano de ese lado en el tercio correspondiente.',
          // Operaciones tabs([ic('brightness') + 'Brillo', ic('volume'…) · ic('brightness') · ic('volume') ·
          // levels().
          tabs([ic('brightness') + 'Brillo', ic('volume') + 'Volumen']) + levels(),
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<b>Para cancelar</b>, retira la mano que regula más de medio segundo antes de confirmar. ' +
            // Forma parte de la configuración de la vista slide y aporta «cycleTip,».
            cycleTip,
          // Aporta al ejemplo de la guía el valor «'cycle'».
          'cycle',
        // Cierra el bloque o la expresión de slide.
        ]
      // Asocia «player» con «i === 4».
      const player = i === 4
      // Devuelve «[ player ? 'Controla la reproducción' : 'Navega por tercios', 'Oculta la app con».
      return [
        // Escoge la alternativa según «player».
        player ? 'Controla la reproducción' : 'Navega por tercios',
        // Aporta al ejemplo de la guía el valor «'Oculta la app con V + V. Aquí el mouse gestual se pausa.
        // Vue…».
        'Oculta la app con V + V. Aquí el mouse gestual se pausa. Vuelve a Mouse con V + M.',
        // Operaciones tabs(player ? ['Cambiar pista', 'Pausa y repro…).
        tabs(
          // Escoge la alternativa según «player».
          player
            // Si se cumple la condición anterior, elige esta variante de la vista.
            ? ['Cambiar pista', 'Pausa y reproducción', 'Saltar 10 s']
            // Elige esta alternativa cuando la condición anterior es falsa.
            : ['Flechas', 'Pestañas', 'Programas'],
        // Operaciones zones(player).
        ) + zones(player),
        // Escoge la alternativa según «player».
        player
          // Si se cumple la condición anterior, elige esta variante de la vista.
          ? '<b>En Multimedia</b>, selecciona tu reproductor o deja Automático. ' + cycleTip
          // Elige esta alternativa cuando la condición anterior es falsa.
          : cycleTip + ' Con <b>V + D</b> vuelves al último submodo.',
        // Aporta al ejemplo de la guía el valor «'cycle'».
        'cycle',
      // Cierra el bloque o la expresión de slide.
      ]
    // Cierra el bloque o la expresión de slide.
    }
    // Evalúa «g === 2» antes de entrar en esta rama.
    if (g === 2) {
      // Evalúa «i === 1» antes de entrar en esta rama.
      if (i === 1)
        // Devuelve «[ 'Escribe con el mouse', state.cfg.pointer_mode === 'index' ? 'Usa la pinza de ».
        return [
          // Aporta al ejemplo de la guía el valor «'Escribe con el mouse'».
          'Escribe con el mouse',
          // Escoge la alternativa según «state.cfg.pointer_mode === 'index'».
          state.cfg.pointer_mode === 'index'
            // Si se cumple la condición anterior, elige esta variante de la vista.
            ? 'Usa la pinza de clic izquierdo y suelta sobre la misma tecla.'
            // Elige esta alternativa cuando la condición anterior es falsa.
            : 'Apunta a una tecla con la palma izquierda. Cierra el puño y ábrelo sobre la misma tecla.',
          // Operaciones keyboard().
          keyboard(),
          // Añade al HTML del componente los elementos que se ven en esta plantilla.
          '<b>Mayús</b> cambia la siguiente letra. <b>123</b> alterna letras y símbolos. <b>F11</b> funciona en el teclado flotante.',
          // Aporta al ejemplo de la guía el valor «'keyboard'».
          'keyboard',
        // Cierra el bloque o la expresión de slide.
        ]
      // Devuelve «[ 'Usa el teclado sobre Windows', 'Pulsa «Usar en Windows» y elige un campo de t».
      return [
        // Aporta al ejemplo de la guía el valor «'Usa el teclado sobre Windows'».
        'Usa el teclado sobre Windows',
        // Aporta al ejemplo de la guía el valor «'Pulsa «Usar en Windows» y elige un campo de texto. Busca la
        // …».
        'Pulsa «Usar en Windows» y elige un campo de texto. Busca la línea parpadeante.',
        // Operaciones tabs(['Abrir', 'Reubicar', 'Ocultar']) · floatView().
        tabs(['Abrir', 'Reubicar', 'Ocultar']) + floatView(),
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '<b>Al hacer clic fuera del teclado o pulsar Ocultar vuelves a Mouse.</b> Puedes activar la reapertura automática al seleccionar otro campo.',
        // Aporta al ejemplo de la guía el valor «'keyboard'».
        'keyboard',
      // Cierra el bloque o la expresión de slide.
      ]
    // Cierra el bloque o la expresión de slide.
    }
    // Evalúa «i === 1» antes de entrar en esta rama. Devuelve «enter('P')». Operaciones enter('P').
    if (i === 1) return enter('P')
    // Devuelve «[ 'Atajos de dos manos', 'Forma la V con la mano de control y la letra con la pr».
    return [
      // Aporta al ejemplo de la guía el valor «'Atajos de dos manos'».
      'Atajos de dos manos',
      // Aporta al ejemplo de la guía el valor «'Forma la V con la mano de control y la letra con la
      // principa…».
      'Forma la V con la mano de control y la letra con la principal. Elige una fila para ver la postura.',
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="shorts">' +
        // Transforma cada elemento para construir una lista nueva. Operaciones shortcuts .map(función de
        // respuesta).
        shortcuts
          // Ejecuta «.map» dentro de slide.
          .map((c, j) =>
            // Construye el botón con su acción. Operaciones btn('<span class="keypair"><b>V</b> + <b>' + …,
            // 'go:' + target[c].join(':') + '').
            btn(
              // Añade al HTML del componente los elementos que se ven en esta plantilla.
              '<span class="keypair"><b>V</b> + <b>' +
                // Concatena este fragmento con el siguiente al generar la vista de slide.
                c +
                // Añade al HTML del componente los elementos que se ven en esta plantilla.
                '</b></span><strong>' +
                // Concatena este fragmento con el siguiente al generar la vista de slide.
                ['Mouse', 'Multimedia', 'Teclado', 'Mostrar u ocultar', 'Pausar o reanudar'][j] +
                // Añade al HTML del componente los elementos que se ven en esta plantilla.
                '</strong><span class="kbd">Ctrl + Alt + ' +
                // Concatena este fragmento con el siguiente al generar la vista de slide.
                letters[c][3] +
                // Añade al HTML del componente los elementos que se ven en esta plantilla.
                '</span>' +
                // Operaciones ic('right').
                ic('right'),
              // Une las partes de texto. Operaciones target[c].join(':').
              'go:' + target[c].join(':') + '',
            // Cierra el bloque o la expresión de slide.
            ),
          // Cierra el bloque o la expresión de slide.
          )
          // Ejecuta «.join» dentro de slide.
          .join('') +
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '</div>',
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<b>¿Ves las manos al revés?</b> Abre «Ver cámara» y revisa «Invertir manos de la cámara». La mano principal de los atajos se cambia en Ajustes.',
      // Aporta al ejemplo de la guía el valor «'camera'».
      'camera',
    // Cierra el bloque o la expresión de slide.
    ]
  // Cierra el bloque o la expresión de slide.
  }
  // go — Cambia el apartado mostrado y actualiza la guía.
  // Parámetros → a → sección. b → paso.
  // Llamadas posibles → demos.reset, paint.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function go(a, b) {
    // Actualiza «g» a partir de «a».
    g = a
    // Actualiza «i» a partir de «b».
    i = b
    // Actualiza «n» a partir de «0».
    n = 0
    // Actualiza «home» a partir de «false».
    home = false
    // Actualiza «choice» a partir de «0».
    choice = 0
    // Operaciones demos.reset().
    demos.reset()
    // Operaciones paint().
    paint()
  // Cierra el bloque o la expresión de go.
  }
  // tab — Selecciona la pestaña de ejemplos.
  // Parámetros → t → pestaña seleccionada.
  // Llamadas posibles → demos.reset, paint.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function tab(t) {
    // Actualiza «n» a partir de «t».
    n = t
    // Operaciones demos.reset().
    demos.reset()
    // Operaciones paint(false).
    paint(false)
  // Cierra el bloque o la expresión de tab.
  }
  // menu — Recupera la vista de selección de la guía.
  // Sin parámetros explícitos.
  // Llamadas posibles → paint.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function menu() {
    // Actualiza «home» a partir de «true».
    home = true
    // Operaciones paint().
    paint()
  // Cierra el bloque o la expresión de menu.
  }
  // next — Avanza o retrocede en la secuencia de pasos.
  // Parámetros → delta → avance o retroceso en la guía.
  // Llamadas posibles → menu, dismiss, go.
  // Retornos con valor → menu() o dismiss().
  function next(delta) {
    // Evalúa «home» antes de entrar en esta rama. Termina la función en este punto.
    if (home) return
    // Asocia «j» con «i + delta».
    let j = i + delta,
      // Asocia «k» con «g».
      k = g
    // Evalúa «j < 0» antes de entrar en esta rama.
    if (j < 0) {
      // Evalúa «k === 0» antes de entrar en esta rama. Devuelve «menu()». Operaciones menu().
      if (k === 0) return menu()
      // Forma parte de la configuración de la vista next y aporta «k--».
      k--
      // Actualiza «j» a partir de «nav[k][2].length - 1».
      j = nav[k][2].length - 1
    // Cierra el bloque o la expresión de next.
    }
    // Evalúa «j >= nav[k][2].length» antes de entrar en esta rama.
    if (j >= nav[k][2].length) {
      // Evalúa «k === 3» antes de entrar en esta rama. Devuelve «dismiss()». Operaciones dismiss().
      if (k === 3) return dismiss()
      // Concatena este fragmento con el siguiente al generar la vista de next.
      k++
      // Actualiza «j» a partir de «0».
      j = 0
    // Cierra el bloque o la expresión de next.
    }
    // Operaciones go(k, j).
    go(k, j)
  // Cierra el bloque o la expresión de next.
  }
  // paint — Dibuja las instrucciones y los controles del paso elegido en el tutorial.
  // Parámetros → top = true → indica si se vuelve al principio.
  // Llamadas posibles → demos.stop, btn, ic, el, nav .map( ([name, icon, steps], j) => '<div><h2>' + …, nav
  // .map, nav .map( ([v, s, items], j) => btn(ic(s) + v + ic('…, slide, steps.map((_, j) => '<i class="' + (j
  // <= i ? 'done' …, steps.map, displaySample.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function paint(top = true) {
    // Operaciones demos.stop().
    demos.stop()
    // Asocia «h» con «'<header><div class="brand"><i class="mark"></i>Guía de gestos</div><div class="».
    const h =
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<header><div class="brand"><i class="mark"></i>Guía de gestos</div><div class="tools">' +
      // Escoge la alternativa según «!home». Construye el botón con su acción. Operaciones btn(ic('book') +
      // 'Índice', 'menu') · ic('book').
      (!home ? btn(ic('book') + 'Índice', 'menu') : '') +
      // Construye el botón con su acción. Operaciones btn(ic('hide') + 'Modo oculto', 'hide', 'gold') ·
      // ic('hide').
      btn(ic('hide') + 'Modo oculto', 'hide', 'gold') +
      // Construye el botón con su acción. Operaciones btn(ic('close') + 'Cerrar', 'dismiss') · ic('close').
      btn(ic('close') + 'Cerrar', 'dismiss') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div></header>'
    // Evalúa «top» antes de entrar en esta rama. Actualiza «dialog.scrollTop» a partir de «0».
    if (top) dialog.scrollTop = 0
    // Evalúa «home» antes de entrar en esta rama.
    if (home) {
      // Actualiza «el('app').innerHTML» a partir de «h + '<div class="home"><h1>¿Qué quieres
      // aprender?</h1><p>Elige una guía o entra ». Operaciones el('app').
      el('app').innerHTML =
        // Concatena este fragmento con el siguiente al generar la vista de paint.
        h +
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '<div class="home"><h1>¿Qué quieres aprender?</h1><p>Elige una guía o entra directamente en el gesto que quieras consultar.</p><section>' +
        // Transforma cada elemento para construir una lista nueva. Operaciones nav .map(función de respuesta).
        nav
          // Ejecuta «.map» dentro de paint.
          .map(
            // Forma parte de la configuración de la vista paint y aporta «([name, icon, steps], j) =>».
            ([name, icon, steps], j) =>
              // Añade al HTML del componente los elementos que se ven en esta plantilla.
              '<div><h2>' +
              // Operaciones art(['mouse', 'multimedia', 'keyboard', 'lsc'…).
              art(['mouse', 'multimedia', 'keyboard', 'lsc'][j]) +
              // Concatena este fragmento con el siguiente al generar la vista de paint.
              name +
              // Añade al HTML del componente los elementos que se ven en esta plantilla.
              '</h2>' +
              // Une las partes de texto. Transforma cada elemento para construir una lista nueva. Construye el
              // botón con su acción. Operaciones steps.map(función de respuesta) · btn(s + ic('chev'), 'go:' +
              // j + ':' + k + '') · ic('chev').
              steps.map((s, k) => btn(s + ic('chev'), 'go:' + j + ':' + k + '')).join('') +
              // Añade al HTML del componente los elementos que se ven en esta plantilla.
              '</div>',
          // Cierra el bloque o la expresión de paint.
          )
          // Ejecuta «.join» dentro de paint.
          .join('') +
        // Añade al HTML del componente los elementos que se ven en esta plantilla.
        '</section><p>Fotos de LSC70ANH · J. A. Muñoz Galindez, L. V. Villota Coral y R. Vargas-Canas · CC BY 4.0 · doi.org/10.17632/9ssyn8tff5.2 · Vista en espejo</p></div>'
      // Termina la función en este punto.
      return
    // Cierra el bloque o la expresión de paint.
    }
    // Asocia «[name, icon, steps]» con «nav[g]».
    const [name, icon, steps] = nav[g]
    // Asocia «sidebar» con «'<aside><div class="small">Guías por modo</div>' + nav .map( ([v, s, items], j) ».
    const sidebar =
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<aside><div class="small">Guías por modo</div>' +
      // Transforma cada elemento para construir una lista nueva. Operaciones nav .map(función de respuesta).
      nav
        // Ejecuta «.map» dentro de paint.
        .map(
          // Forma parte de la configuración de la vista paint y aporta «([v, s, items], j) =>».
          ([v, s, items], j) =>
            // Construye el botón con su acción. Operaciones btn(ic(s) + v + ic('chev'), 'go:' + j + ':0',
            // 'mode ' + (g === j ? 'current' : '')) · ic(s) · ic('chev').
            btn(ic(s) + v + ic('chev'), 'go:' + j + ':0', 'mode ' + (g === j ? 'current' : '')) +
            // Escoge la alternativa según «g === j».
            (g === j
              // Concatena este fragmento con el siguiente al generar la vista de paint.
              ? '<div class="sub">' +
                // Une las partes de texto. Transforma cada elemento para construir una lista nueva. Construye
                // el botón con su acción. Operaciones items.map(función de respuesta) · btn(l, 'go:' + g + ':'
                // + k + '', i === k ? 'sel' : '').
                items.map((l, k) => btn(l, 'go:' + g + ':' + k + '', i === k ? 'sel' : '')).join('') +
                // Añade al HTML del componente los elementos que se ven en esta plantilla.
                '</div>'
              // Elige esta alternativa cuando la condición anterior es falsa.
              : ''),
        // Cierra el bloque o la expresión de paint.
        )
        // Ejecuta «.join» dentro de paint.
        .join('') +
      // Construye el botón con su acción. Operaciones btn(ic('hide') + 'Usar modo oculto', 'go:3:0',
      // 'hiddenHelp') · ic('hide').
      btn(ic('hide') + 'Usar modo oculto', 'go:3:0', 'hiddenHelp') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="sideEnd"><div class="flex">' +
      // Operaciones ic('camera').
      ic('camera') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      'Antes de empezar</div>Inicia la cámara y evita cruzar las manos. Los gestos siguen activos mientras lees.</div></aside>'
    // Asocia «[title, sub, stage, note, nicon, key]» con «slide()». Operaciones slide().
    const [title, sub, stage, note, nicon, key] = slide()
    // Asocia «topBar» con «'<div class="top"><div class="path">' + name + ic('chev') + '<span>' + steps[i] ».
    const topBar =
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="top"><div class="path">' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      name +
      // Operaciones ic('chev').
      ic('chev') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<span>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      steps[i] +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</span></div><div class="step">Paso ' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      (i + 1) +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      ' de ' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      steps.length +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div>' +
      // Une las partes de texto. Transforma cada elemento para construir una lista nueva. Escoge la
      // alternativa según «j <= i». Operaciones steps.map(función de respuesta).
      steps.map((_, j) => '<i class="' + (j <= i ? 'done' : '') + '"></i>').join('') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div></div></div>'
    // Asocia «footer» con «'<footer>' + btn(ic('back') + 'Anterior', 'next:-1') + (key ? '<div class="quiet».
    const footer =
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<footer>' +
      // Construye el botón con su acción. Operaciones btn(ic('back') + 'Anterior', 'next:-1') · ic('back').
      btn(ic('back') + 'Anterior', 'next:-1') +
      // Escoge la alternativa según «key».
      (key
        // Si se cumple la condición anterior, elige esta variante de la vista.
        ? '<div class="quiet">También con <span class="kbd">Ctrl + Alt + ' + key + '</span></div>'
        // Escoge la alternativa según «g === 1 && i > 1».
        : g === 1 && i > 1
          // Construye el botón con su acción. Operaciones btn(ic('cycle') + 'Cómo cambiar', 'go:1:1', 'quiet')
          // · ic('cycle').
          ? btn(ic('cycle') + 'Cómo cambiar', 'go:1:1', 'quiet')
          // Concatena este fragmento con el siguiente al generar la vista de paint.
          : '') +
      // Construye el botón con su acción. Operaciones btn((i === steps.length - 1 ? (g === 3 ? 'Fin…,
      // 'next:1', 'primary').
      btn(
        // Escoge la alternativa según «i === steps.length - 1». Escoge la alternativa según «g === 3».
        // Operaciones ic('right').
        (i === steps.length - 1 ? (g === 3 ? 'Finalizar' : nav[g + 1][0]) : 'Siguiente') + ic('right'),
        // Aporta al ejemplo de la guía el valor «'next:1'».
        'next:1',
        // Aporta al ejemplo de la guía el valor «'primary'».
        'primary',
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      ) +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</footer>'
    // Actualiza «el('app').innerHTML» a partir de «h + '<div class="main">' + sidebar + '<article>' + topBar +
    // '<h1>' + title + '</». Operaciones el('app').
    el('app').innerHTML =
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      h +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="main">' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      sidebar +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<article>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      topBar +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<h1>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      title +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</h1><p>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      sub +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</p><div class="stage ' +
      // Escoge la alternativa según «key».
      (key ? 'letters' : 'detail') +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      '">' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      stage +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div><div class="note">' +
      // Operaciones ic(nicon).
      ic(nicon) +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      note +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div></div>' +
      // Concatena este fragmento con el siguiente al generar la vista de paint.
      footer +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</article></div>'
    // Operaciones displaySample().
    displaySample()
  // Cierra el bloque o la expresión de paint.
  }

  // Asocia «demos» con «guideDemos(root, { el, ic, hand, pose, pair, picture, btn, strip, get n() { retu».
  // Operaciones guideDemos(root, { el, ic, hand, pose, pair, picture, btn,…).
  const demos = guideDemos(root, {
    // Define el campo «el».
    el,
    // Define el campo «ic».
    ic,
    // Define el campo «hand».
    hand,
    // Define el campo «pose».
    pose,
    // Define el campo «pair».
    pair,
    // Define el campo «picture».
    picture,
    // Define el campo «btn».
    btn,
    // Define el campo «strip».
    strip,
    // n — Devuelve el índice activo del ejercicio.
    // Sin parámetros explícitos.
    // Retornos con valor → n.
    get n() {
      // Devuelve «n».
      return n
    // Cierra el bloque o la expresión de n.
    },
  // Cierra el bloque o la expresión de openGestureGuide.
  })
  // Asocia «{ levels, zones, keyboard, floatView, displaySample }» con «demos». Define el campo «levels».
  // Define el campo «zones».
  const { levels, zones, keyboard, floatView, displaySample } = demos
  // dismiss — Cierra la guía y retira el estado de interacción temporal.
  // Sin parámetros explícitos.
  // Llamadas posibles → dialog.close.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function dismiss() {
    // Cierra la vista o diálogo. Operaciones dialog.close().
    dialog.close()
  // Cierra el bloque o la expresión de dismiss.
  }
  // Asocia «actions» con «{ ...demos.actions, go, tab, menu, next, dismiss, hide() { dismiss() send('hide'».
  const actions = {
    // Forma parte de la configuración de la vista openGestureGuide y aporta «...demos.actions,».
    ...demos.actions,
    // Define el campo «go».
    go,
    // Define el campo «tab».
    tab,
    // Define el campo «menu».
    menu,
    // Define el campo «next».
    next,
    // Define el campo «dismiss».
    dismiss,
    // hide — Gestiona la ocultación desde la ayuda.
    // Sin parámetros explícitos.
    // Llamadas posibles → dismiss, send.
    // No retorna un valor explícito. Al terminar devuelve undefined.
    hide() {
      // Operaciones dismiss().
      dismiss()
      // Encola la intención para el motor nativo. Operaciones send('hide').
      send('hide')
    // Cierra el bloque o la expresión de hide.
    },
    // cycle — Pasa a la opción siguiente dentro de la guía.
    // Sin parámetros explícitos.
    // Llamadas posibles → root.querySelector, strip.
    // No retorna un valor explícito. Al terminar devuelve undefined.
    cycle() {
      // Actualiza «choice» a partir de «(choice + 1) % 3».
      choice = (choice + 1) % 3
      // Actualiza «root.querySelector('.cycle').outerHTML» a partir de «strip()». Busca el primer elemento que
      // coincide con el selector. Operaciones root.querySelector('.cycle') · strip().
      root.querySelector('.cycle').outerHTML = strip()
    // Cierra el bloque o la expresión de cycle.
    },
  // Cierra el bloque o la expresión de openGestureGuide.
  }
  // Prepara el comportamiento que se ejecuta cuando ocurre el evento «input». Registra un controlador para
  // cuando se produzca el evento. Operaciones root.addEventListener('input', función de respuesta).
  root.addEventListener('input', (e) => {
    // Evalúa «e.target.id === 'slider'» antes de entrar en esta rama. Operaciones demos.vary(+e.target.value).
    if (e.target.id === 'slider') demos.vary(+e.target.value)
  // Cierra el bloque o la expresión de openGestureGuide.
  })
  // Reserva el nombre «origin».
  let origin
  // Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointerdown». Registra un controlador
  // para cuando se produzca el evento. Operaciones root.addEventListener('pointerdown', función de respuesta).
  root.addEventListener('pointerdown', (e) => {
    // Actualiza «origin» a partir de «e.target.closest('button')». Operaciones e.target.closest('button').
    origin = e.target.closest('button')
  // Cierra el bloque o la expresión de openGestureGuide.
  })
  // Prepara el comportamiento que se ejecuta cuando ocurre el evento «click». Registra un controlador para
  // cuando se produzca el evento. Operaciones root.addEventListener('click', función de respuesta).
  root.addEventListener('click', (e) => {
    // Asocia «b» con «e.target.closest('button[data-guide]')». Operaciones
    // e.target.closest('button[data-guide]').
    const b = e.target.closest('button[data-guide]')
    // Evalúa «!b || (e.detail && b !== origin)» antes de entrar en esta rama. Termina la función en este
    // punto.
    if (!b || (e.detail && b !== origin)) return
    // Asocia «[cmd, ...values]» con «b.dataset.guide.split(':')». Operaciones b.dataset.guide.split(':').
    const [cmd, ...values] = b.dataset.guide.split(':')
    // Evalúa «cmd === 'keyHit'» antes de entrar en esta rama. Operaciones demos.actions.keyHit(b.textContent).
    if (cmd === 'keyHit') demos.actions.keyHit(b.textContent)
    // Evalúa «Object.hasOwn(actions, cmd)» antes de entrar en esta rama. Operaciones Object.hasOwn(actions,
    // cmd) · actions[cmd](...values.map(Number)) · values.map(Number).
    else if (Object.hasOwn(actions, cmd)) actions[cmd](...values.map(Number))
  // Cierra el bloque o la expresión de openGestureGuide.
  })
  // Prepara el comportamiento que se ejecuta cuando ocurre el evento «keydown». Registra un controlador para
  // cuando se produzca el evento. Operaciones dialog.addEventListener('keydown', función de respuesta).
  dialog.addEventListener('keydown', (e) => {
    // Evalúa «root.activeElement?.tagName === 'INPUT'» antes de entrar en esta rama. Termina la función en
    // este punto.
    if (root.activeElement?.tagName === 'INPUT') return
    // Evalúa «e.key === 'ArrowLeft' || e.key === 'ArrowRight'» antes de entrar en esta rama.
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      // Evita el comportamiento predeterminado del navegador. Operaciones e.preventDefault().
      e.preventDefault()
      // Escoge la alternativa según «e.key === 'ArrowLeft'». Operaciones next(e.key === 'ArrowLeft' ? -1 : 1).
      next(e.key === 'ArrowLeft' ? -1 : 1)
    // Cierra el bloque o la expresión de openGestureGuide.
    }
  // Cierra el bloque o la expresión de openGestureGuide.
  })
  // Registra un controlador para cuando se produzca el evento. Operaciones dialog.addEventListener('close',
  // función de respuesta, { once: true }).
  dialog.addEventListener(
    // Aporta al ejemplo de la guía el valor «'close'».
    'close',
    // Forma parte de la configuración de la vista openGestureGuide y aporta «() => {».
    () => {
      // Operaciones demos.stop().
      demos.stop()
      // Quita el elemento del documento. Operaciones dialog.remove().
      dialog.remove()
    // Cierra el bloque o la expresión de openGestureGuide.
    },
    // Define el campo «once».
    { once: true },
  // Cierra el bloque o la expresión de openGestureGuide.
  )
  // Operaciones dialog.showModal().
  dialog.showModal()
  // Evalúa «mode === 'multimedia'» antes de entrar en esta rama. Define el campo «levels». Operaciones go(1, {
  // levels: 2, arrows: 3, player: 4 }[state…).
  if (mode === 'multimedia') go(1, { levels: 2, arrows: 3, player: 4 }[state.s.sub] || 0)
  // Evalúa «mode === 'mouse'» antes de entrar en esta rama. Operaciones go(0, 0).
  else if (mode === 'mouse') go(0, 0)
  // Evalúa «mode === 'keyboard'» antes de entrar en esta rama. Operaciones go(2, 0).
  else if (mode === 'keyboard') go(2, 0)
  // Operaciones menu().
  else menu()
// Cierra el bloque o la expresión de openGestureGuide.
}
