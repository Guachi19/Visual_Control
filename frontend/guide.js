'use strict'
// Un diálogo con estilos aislados para no interferir con el teclado y los paneles flotantes.
// Abre el tutorial en el modo actual y mantiene sus controles aislados de la interfaz principal.
function openGestureGuide(mode, state, send) {
  if (document.getElementById('gestureGuide')) return
  const dialog = document.createElement('dialog')
  dialog.id = 'gestureGuide'
  dialog.setAttribute('aria-label', 'Guía de gestos')
  const host = document.createElement('div'),
    root = host.attachShadow({ mode: 'open' })
  dialog.append(host)
  root.append(document.getElementById('guideStyles').content.cloneNode(true))
  const surface = document.createElement('div')
  surface.id = 'app'
  root.append(surface)
  document.body.append(dialog)
  // Limita la búsqueda de controles al interior de la guía.
  const el = (id) => root.getElementById(id)
  // Recupera el símbolo que acompaña la explicación.
  const ic = (k) =>
    k === 'clock'
      ? '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
      : k === 'chev'
        ? '<svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg>'
        : icon(k)
  const { hand, picture, pose, pair } = guideIllustrations(ic)
  // Construye un botón con la acción que reconocerá el controlador de clics.
  const btn = (txt, action, cls = '') =>
    '<button type="button" class="' + cls + '" data-guide="' + action + '">' + txt + '</button>'
  const nav = [
    ['Mouse', 'mouse', ['Cómo entrar', 'Clic y arrastre', 'Desplazamiento', 'Tipos de cursor']],
    ['Multimedia', 'volume', ['Cómo entrar', 'Cambiar submodo', 'Niveles', 'Flechas', 'Reproductor']],
    ['Teclado', 'keyboard', ['Cómo entrar', 'Escribir', 'Mostrar y ocultar']],
    ['Atajos', 'hand', ['Mostrar y ocultar', 'Pausar y reanudar', 'Todos los atajos']],
  ]
  const letters = {
    M: [
      'Activa el mouse',
      'El centro de tu palma izquierda mueve el cursor. Cada puño controla un botón.',
      'Orienta el índice, el medio y el anular hacia abajo, uno junto al otro.',
      '1',
    ],
    D: [
      'Entra en Multimedia',
      'Vuelves al último submodo que usaste. Para ir directo a Niveles desde Mouse oculto, recoge el teclado y junta pulgar y meñique derechos en el centro.',
      'Levanta el índice y curva los otros tres dedos hacia el pulgar.',
      '2',
    ],
    T: [
      'Abre el teclado',
      'Puedes escribir en la app o usar el teclado flotante sobre otra ventana.',
      'Junta el índice con el pulgar y deja los otros tres dedos extendidos.',
      '3',
    ],
    V: [
      'Muestra u oculta la app',
      'Con la cámara encendida, repite el gesto para recuperar la ventana.',
      'Extiende el índice y el medio en V. Dobla los demás dedos.',
      'V',
    ],
    P: [
      'Pausa o reanuda los gestos',
      'La cámara sigue encendida. Repite este atajo para recuperar el control.',
      'Inclina la muñeca y orienta el índice y el medio hacia abajo, como en la guía.',
      '0',
    ],
  }
  const target = { M: [0, 0], D: [1, 0], T: [2, 0], V: [3, 0], P: [3, 1] }
  let g = 0,
    i = 0,
    n = 0,
    home = false,
    choice = 0
  const shortcuts = Object.keys(letters)
  // Compone la postura de acceso con V y la letra de destino.
  function enter(letter) {
    let [title, sub, caption, key] = letters[letter]
    const reversed = state.cfg.dominant === 'left'
    const left = pose(
      'v',
      !reversed,
      reversed ? 'Mano derecha' : 'Mano izquierda',
      'Separa el índice y el medio en V. Dobla los demás dedos.',
      'V',
    )
    const right = pose(
      letter.toLowerCase(),
      reversed,
      reversed ? 'Mano izquierda' : 'Mano derecha',
      caption,
      letter,
    )
    const seconds = (state.cfg.hold_ms / 1000).toLocaleString('es-CO', { maximumFractionDigits: 3 })
    if (letter === 'V')
      sub =
        'Pulsa «Modo oculto» o forma dos V. La cámara encendida sigue leyendo gestos. Repite V + V o usa Ctrl + Alt + V para volver.'
    if (letter === 'M' && state.cfg.pointer_mode === 'index')
      sub =
        'Tienes activo Índice y pinzas. En Ajustes puedes elegir Palma izquierda y puños para practicar esta guía.'

    return [
      title,
      sub,
      reversed ? pair(right, left, true) : pair(left, right, true),
      '<b>Mantén las dos señas a la vez durante ' +
        seconds +
        ' s.</b> Suelta la V antes de repetir el atajo.',
      'clock',
      key,
    ]
  }
  const acts = ['Niveles', 'Flechas', 'Reproductor']

  // Genera el selector de apartados del tutorial.
  const tabs = (items) =>
    '<div class="tabs">' +
    items.map((v, j) => btn(v, 'tab:' + j + '', j === n ? 'active' : '')).join('') +
    '</div>'
  // Construye la banda de navegación de la guía.
  const strip = () =>
    '<div class="cycle">' +
    acts
      .map((v, j) =>
        btn(
          ic(['brightness', 'tablet', 'play'][j]) + v,
          'go:1:' + (j + 2) + '',
          choice === j ? 'current' : '',
        ),
      )
      .join(ic('right')) +
    '</div>'
  const cycleTip =
    '<b>Para cambiar de submodo</b>, junta pulgar y meñique de una mano durante 0,14 s y sepáralos.'
  // Decide qué instrucciones y ejemplos corresponden al paso actual.
  function slide() {
    if (i === 0) return enter(['M', 'D', 'T', 'V'][g])
    if (g === 0) {
      if (state.cfg.pointer_mode === 'index' && i <= 2) {
        const side = state.cfg.dominant === 'left' ? 'izquierda' : 'derecha'
        const [primary, secondary] = {
          index_middle: ['índice', 'medio'],
          middle_ring: ['medio', 'anular'],
          ring_middle: ['anular', 'medio'],
        }[state.cfg.clicks]
        return [
          'Índice y pinzas',
          'Mueve el índice de la mano ' + side + ' dentro del marco para apuntar.',
          '<div class="inside"><h3>Clic izquierdo</h3><p>Junta pulgar y ' +
            primary +
            '. Mantén el contacto al mover para arrastrar.</p><br><h3>Clic derecho</h3><p>Junta pulgar y ' +
            secondary +
            '. Separa las yemas para soltar.</p><br><h3>Desplazamiento</h3><p>' +
            (primary === 'índice'
              ? 'El índice está asignado al clic. Elige otra combinación para desplazar.'
              : 'Junta pulgar e índice y mueve la mano verticalmente.') +
            '</p></div>',
          'En <b>Ajustes</b> puedes elegir Palma izquierda y puños o cambiar los dedos de cada clic.',
          'settings',
        ]
      }
      if (i === 1)
        return [
          'Apunta, presiona y suelta',
          'Mueve la palma izquierda dentro del rectángulo de la cámara para apuntar.',
          tabs(['Clic izquierdo', 'Clic derecho', 'Arrastrar']) +
            pair(
              pose(
                'palm',
                n !== 1,
                n === 1 ? 'Abre la derecha' : 'Abre la izquierda',
                n === 1
                  ? 'Mantén la izquierda en el área activa para seguir apuntando.'
                  : 'Coloca el cursor sobre el objeto con el centro de la palma.',
                '',
                { center: n !== 1 },
              ),
              pose(
                'fist',
                n !== 1,
                n === 2 ? 'Mantén el puño cerrado' : 'Cierra el puño',
                n === 2
                  ? 'Mueve la mano con el objeto y ábrela en el destino.'
                  : 'Al cerrar presionas el botón. Abre la misma mano para soltarlo.',
              ),
            ),
          '<b>Para activar un botón o una tecla de Visual Control</b>, suelta sobre el mismo elemento donde empezaste.',
          'mouse',
        ]
      if (i === 2)
        return [
          'Desplázate por una página',
          'Usa el pulgar y el índice de la mano izquierda para mover el contenido.',
          pair(
            pose(
              'palm',
              true,
              'Apunta a la ventana',
              'Deja la palma dentro del área activa y ubica el cursor sobre la página.',
            ),
            pose(
              'pinch',
              true,
              'Junta pulgar e índice',
              'Mantén el contacto y mueve la mano hacia arriba o abajo.',
            ),
          ),
          '<b>Separa las yemas</b> para soltar el desplazamiento y volver a apuntar.',
          'hand',
        ]
      return [
        'Elige el recorrido del cursor',
        'En Mouse, abre Cursor y elige cómo se comporta el puntero al entrar en el marco.',
        tabs(['Lineal', 'Tableta', 'Dibujo']) +
          '<div class="mapDemo"><div><span class="small">Área de cámara</span><div class="mapFrame">' +
          hand(n === 2 ? 'fist' : 'palm', true) +
          '</div></div>' +
          ic('right') +
          '<div><span class="small">Pantalla</span><div class="mapFrame monitor m' +
          n +
          '">' +
          (n === 2
            ? '<svg class="line" viewBox="0 0 190 100"><path d="M18 75Q40 0 72 52T151 30" stroke="#fddd37" stroke-width="4"/></svg>'
            : '') +
          ic('mouse') +
          '</div></div></div><p class="inside">' +
          [
            'Al salir y volver, continúas desde la última posición del cursor.',
            'Al volver, el puntero salta al punto equivalente de la pantalla sin hacer clic.',
            'Cierra el puño izquierdo y muévelo para trazar. Abre la mano para terminar.',
          ][n] +
          '</p>',
        '<b>Prueba el recorrido</b> con «Ver cámara». Los controles siguen activos mientras miras la vista previa.',
        'camera',
      ]
    }
    if (g === 1) {
      if (i === 1)
        return [
          'Cambia de submodo',
          'Puedes hacerlo con cualquiera de las manos, en cualquier tercio de la cámara.',
          strip() +
            pair(
              pose('palm', false, 'Abre una mano', 'Deja el índice, el medio y el anular extendidos.', '', {
                center: false,
              }),
              pose(
                'change',
                false,
                'Junta pulgar y meñique',
                'Mantén las yemas juntas 0,14 s. Sepáralas antes de repetir.',
              ),
            ) +
            '<div class="testbtn">' +
            btn(ic('cycle') + 'Simular pinza', 'cycle', 'border') +
            '</div>',
          '<b>Cada pinza avanza un paso.</b> Después de Reproductor vuelves a Niveles. Si estás ajustando un nivel, confírmalo o cancélalo primero.',
          'cycle',
        ]
      if (i === 2)
        return [
          'Ajusta el brillo y el volumen',
          'La barra izquierda muestra el brillo y la derecha, el volumen. Usa la mano de ese lado en el tercio correspondiente.',
          tabs([ic('brightness') + 'Brillo', ic('volume') + 'Volumen']) + levels(),
          '<b>Para cancelar</b>, retira la mano que regula más de medio segundo antes de confirmar. ' +
            cycleTip,
          'cycle',
        ]
      const player = i === 4
      return [
        player ? 'Controla la reproducción' : 'Navega por tercios',
        'Oculta la app con V + V. Aquí el mouse gestual se pausa. Vuelve a Mouse con V + M.',
        tabs(
          player
            ? ['Cambiar pista', 'Pausa y reproducción', 'Saltar 10 s']
            : ['Flechas', 'Pestañas', 'Programas'],
        ) + zones(player),
        player
          ? '<b>En Multimedia</b>, selecciona tu reproductor o deja Automático. ' + cycleTip
          : cycleTip + ' Con <b>V + D</b> vuelves al último submodo.',
        'cycle',
      ]
    }
    if (g === 2) {
      if (i === 1)
        return [
          'Escribe con el mouse',
          state.cfg.pointer_mode === 'index'
            ? 'Usa la pinza de clic izquierdo y suelta sobre la misma tecla.'
            : 'Apunta a una tecla con la palma izquierda. Cierra el puño y ábrelo sobre la misma tecla.',
          keyboard(),
          '<b>Mayús</b> cambia la siguiente letra. <b>123</b> alterna letras y símbolos. <b>F11</b> funciona en el teclado flotante.',
          'keyboard',
        ]
      return [
        'Usa el teclado sobre Windows',
        'Pulsa «Usar en Windows» y elige un campo de texto. Busca la línea parpadeante.',
        tabs(['Abrir', 'Reubicar', 'Ocultar']) + floatView(),
        '<b>Al hacer clic fuera del teclado o pulsar Ocultar vuelves a Mouse.</b> Puedes activar la reapertura automática al seleccionar otro campo.',
        'keyboard',
      ]
    }
    if (i === 1) return enter('P')
    return [
      'Atajos de dos manos',
      'Forma la V con la mano de control y la letra con la principal. Elige una fila para ver la postura.',
      '<div class="shorts">' +
        shortcuts
          .map((c, j) =>
            btn(
              '<span class="keypair"><b>V</b> + <b>' +
                c +
                '</b></span><strong>' +
                ['Mouse', 'Multimedia', 'Teclado', 'Mostrar u ocultar', 'Pausar o reanudar'][j] +
                '</strong><span class="kbd">Ctrl + Alt + ' +
                letters[c][3] +
                '</span>' +
                ic('right'),
              'go:' + target[c].join(':') + '',
            ),
          )
          .join('') +
        '</div>',
      '<b>¿Ves las manos al revés?</b> Abre «Ver cámara» y revisa «Invertir manos de la cámara». La mano principal de los atajos se cambia en Ajustes.',
      'camera',
    ]
  }
  // Cambia el apartado mostrado y actualiza la guía.
  function go(a, b) {
    g = a
    i = b
    n = 0
    home = false
    choice = 0
    demos.reset()
    paint()
  }
  // Selecciona la pestaña de ejemplos.
  function tab(t) {
    n = t
    demos.reset()
    paint(false)
  }
  // Recupera la vista de selección de la guía.
  function menu() {
    home = true
    paint()
  }
  // Avanza o retrocede en la secuencia de pasos.
  function next(delta) {
    if (home) return
    let j = i + delta,
      k = g
    if (j < 0) {
      if (k === 0) return menu()
      k--
      j = nav[k][2].length - 1
    }
    if (j >= nav[k][2].length) {
      if (k === 3) return dismiss()
      k++
      j = 0
    }
    go(k, j)
  }
  // Dibuja las instrucciones y los controles del paso elegido en el tutorial.
  function paint(top = true) {
    demos.stop()
    const h =
      '<header><div class="brand"><i class="mark"></i>Guía de gestos</div><div class="tools">' +
      (!home ? btn(ic('book') + 'Índice', 'menu') : '') +
      btn(ic('hide') + 'Modo oculto', 'hide', 'gold') +
      btn(ic('close') + 'Cerrar', 'dismiss') +
      '</div></header>'
    if (top) dialog.scrollTop = 0
    if (home) {
      el('app').innerHTML =
        h +
        '<div class="home"><h1>¿Qué quieres aprender?</h1><p>Elige una guía o entra directamente en el gesto que quieras consultar.</p><section>' +
        nav
          .map(
            ([name, icon, steps], j) =>
              '<div><h2>' +
              art(['mouse', 'multimedia', 'keyboard', 'lsc'][j]) +
              name +
              '</h2>' +
              steps.map((s, k) => btn(s + ic('chev'), 'go:' + j + ':' + k + '')).join('') +
              '</div>',
          )
          .join('') +
        '</section><p>Fotos de LSC70ANH · J. A. Muñoz Galindez, L. V. Villota Coral y R. Vargas-Canas · CC BY 4.0 · doi.org/10.17632/9ssyn8tff5.2 · Vista en espejo</p></div>'
      return
    }
    const [name, icon, steps] = nav[g]
    const sidebar =
      '<aside><div class="small">Guías por modo</div>' +
      nav
        .map(
          ([v, s, items], j) =>
            btn(ic(s) + v + ic('chev'), 'go:' + j + ':0', 'mode ' + (g === j ? 'current' : '')) +
            (g === j
              ? '<div class="sub">' +
                items.map((l, k) => btn(l, 'go:' + g + ':' + k + '', i === k ? 'sel' : '')).join('') +
                '</div>'
              : ''),
        )
        .join('') +
      btn(ic('hide') + 'Usar modo oculto', 'go:3:0', 'hiddenHelp') +
      '<div class="sideEnd"><div class="flex">' +
      ic('camera') +
      'Antes de empezar</div>Inicia la cámara y evita cruzar las manos. Los gestos siguen activos mientras lees.</div></aside>'
    const [title, sub, stage, note, nicon, key] = slide()
    const topBar =
      '<div class="top"><div class="path">' +
      name +
      ic('chev') +
      '<span>' +
      steps[i] +
      '</span></div><div class="step">Paso ' +
      (i + 1) +
      ' de ' +
      steps.length +
      '<div>' +
      steps.map((_, j) => '<i class="' + (j <= i ? 'done' : '') + '"></i>').join('') +
      '</div></div></div>'
    const footer =
      '<footer>' +
      btn(ic('back') + 'Anterior', 'next:-1') +
      (key
        ? '<div class="quiet">También con <span class="kbd">Ctrl + Alt + ' + key + '</span></div>'
        : g === 1 && i > 1
          ? btn(ic('cycle') + 'Cómo cambiar', 'go:1:1', 'quiet')
          : '') +
      btn(
        (i === steps.length - 1 ? (g === 3 ? 'Finalizar' : nav[g + 1][0]) : 'Siguiente') + ic('right'),
        'next:1',
        'primary',
      ) +
      '</footer>'
    el('app').innerHTML =
      h +
      '<div class="main">' +
      sidebar +
      '<article>' +
      topBar +
      '<h1>' +
      title +
      '</h1><p>' +
      sub +
      '</p><div class="stage ' +
      (key ? 'letters' : 'detail') +
      '">' +
      stage +
      '</div><div class="note">' +
      ic(nicon) +
      '<div>' +
      note +
      '</div></div>' +
      footer +
      '</article></div>'
    displaySample()
  }

  const demos = guideDemos(root, {
    el,
    ic,
    hand,
    pose,
    pair,
    picture,
    btn,
    strip,
    // Devuelve el índice activo del ejercicio.
    get n() {
      return n
    },
  })
  const { levels, zones, keyboard, floatView, displaySample } = demos
  // Cierra la guía y retira el estado de interacción temporal.
  function dismiss() {
    dialog.close()
  }
  const actions = {
    ...demos.actions,
    go,
    tab,
    menu,
    next,
    dismiss,
    // Gestiona la ocultación desde la ayuda.
    hide() {
      dismiss()
      send('hide')
    },
    // Pasa a la opción siguiente dentro de la guía.
    cycle() {
      choice = (choice + 1) % 3
      root.querySelector('.cycle').outerHTML = strip()
    },
  }
  root.addEventListener('input', (e) => {
    if (e.target.id === 'slider') demos.vary(+e.target.value)
  })
  let origin
  root.addEventListener('pointerdown', (e) => {
    origin = e.target.closest('button')
  })
  root.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-guide]')
    if (!b || (e.detail && b !== origin)) return
    const [cmd, ...values] = b.dataset.guide.split(':')
    if (cmd === 'keyHit') demos.actions.keyHit(b.textContent)
    else if (Object.hasOwn(actions, cmd)) actions[cmd](...values.map(Number))
  })
  dialog.addEventListener('keydown', (e) => {
    if (root.activeElement?.tagName === 'INPUT') return
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault()
      next(e.key === 'ArrowLeft' ? -1 : 1)
    }
  })
  dialog.addEventListener(
    'close',
    () => {
      demos.stop()
      dialog.remove()
    },
    { once: true },
  )
  dialog.showModal()
  if (mode === 'multimedia') go(1, { levels: 2, arrows: 3, player: 4 }[state.s.sub] || 0)
  else if (mode === 'mouse') go(0, 0)
  else if (mode === 'keyboard') go(2, 0)
  else menu()
}
