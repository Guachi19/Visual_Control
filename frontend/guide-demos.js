'use strict'
// Estas simulaciones solo actualizan la guía. No envían teclas ni cambian niveles del equipo.
// Instala ejercicios en la guía para practicar sin enviar acciones al escritorio.
function guideDemos(root, ui) {
  const { el, ic, hand, pose, pair, picture, btn, strip } = ui
  let level = 52,
    fixed = 52,
    sample = 'Hola',
    shift = false,
    sym = false,
    keyMsg = '',
    anim
  // Devuelve el ejemplo interactivo a su estado de partida.
  function reset() {
    clearTimeout(anim)
    level = fixed = ui.n === 1 ? 65 : 52
  }
  // Prepara la práctica de brillo y volumen.
  function levels() {
    let right = ui.n === 1
    return (
      '<div class="levelbox ' +
      (right ? 'reverse' : '') +
      '"><div class="rail">' +
      ic(right ? 'volume' : 'brightness') +
      '<b id="pct">' +
      level +
      '%</b><div><i id="fill" style="height:' +
      level +
      '%"></i></div></div><div class="split"><div class="pose" id="gap">' +
      picture('level', !right) +
      hand('level', !right, { gap: level }) +
      '</div><div class="instructions"><h3>1 · Dobla tres dedos</h3><p>Recoge el medio, el anular y el meñique durante 0,2 s. El nivel inicial se conserva.</p><h3>2 · Regula la distancia</h3><p>Separa índice y pulgar para subir. Acércalos para bajar.</p><h3>3 · Fija el valor</h3><p>Abre la ' +
      (right ? 'izquierda' : 'derecha') +
      ' y cierra el puño de esa mano.</p></div></div></div><div class="democtrl"><label for="slider">Separación</label><input aria-label="Separación de los dedos" type="range" id="slider" value="' +
      level +
      '">' +
      btn('Simular puño', 'confirmLevel', 'border') +
      '<span id="lvstatus" aria-live="polite">' +
      ('Fijo en ' + fixed + '%') +
      '</span></div>'
    )
  }
  // Modifica el valor simulado al separar o acercar las puntas.
  function vary(v) {
    level = v
    el('pct').innerText = v + '%'
    el('fill').style.height = v + '%'
    el('gap').innerHTML = picture('level', ui.n === 0) + hand('level', ui.n === 0, { gap: v })
    el('lvstatus').innerText = 'Vista previa'
  }
  // Confirma el valor mostrado en el ejercicio de niveles.
  function confirmLevel() {
    fixed = level
    el('lvstatus').innerText = 'Fijo en ' + fixed + '%'
  }

  // Representa el centro y las salidas laterales para navegación o reproducción.
  function zones(player) {
    if (player && ui.n === 1)
      return pair(
        pose('palm', true, 'Abre la izquierda', 'Coloca la palma en el centro y espera el aro verde.'),
        pose(
          'fist',
          true,
          'Cierra para pausar',
          'Para reanudar, vuelve a abrir y cerrar la izquierda en el centro.',
        ),
      )
    const right = player ? ui.n === 2 : ui.n === 1,
      both = !player && ui.n === 2
    const [a, b, caption] = player
      ? right
        ? ['−10 segundos', '+10 segundos', 'Mueve la derecha. El salto depende del reproductor.']
        : ['Pista anterior', 'Pista siguiente', 'Mueve la palma izquierda para cambiar de canción.']
      : [
          [
            'Flecha izquierda',
            'Flecha derecha',
            'Mueve la palma izquierda para enviar ← o → a la ventana activa.',
          ],
          [
            'Pestaña anterior',
            'Pestaña siguiente',
            'Mueve la derecha para enviar Ctrl + Re Pág o Ctrl + Av Pág.',
          ],
          [
            'Programa anterior',
            'Programa siguiente',
            'Mantén la V derecha y mueve la palma izquierda. Equivale a Mayús + Alt + Tab o Alt + Tab.',
          ],
        ][ui.n]
    return (
      '<p class="inside">' +
      caption +
      '</p><div class="thirds">' +
      btn(ic('back') + '<span>' + a + '</span>', 'moveToSide:-1', 'zone') +
      '<div class="zone ' +
      (right ? 'r' : '') +
      '"><span class="marker" id="marker">' +
      hand('palm', !right, { center: false }) +
      '<i>' +
      (right ? 'D' : 'I') +
      '</i></span><span>Centro</span></div>' +
      btn(ic('right') + '<span>' + b + '</span>', 'moveToSide:1', 'zone') +
      (both ? '<div class="holdV">' + hand('v') + 'V fija</div>' : '') +
      '</div><p class="inside tiny" id="sim" aria-live="polite">Prueba un lado en la guía. El aro verde indica que puedes moverte.</p><p class="inside guide">Abre la palma en el centro 0,12 s. Pasa a un lado 0,12 s y vuelve al centro para repetir.</p>'
    )
  }
  // Ejecuta un desplazamiento de ejemplo y actualiza el indicador correspondiente.
  function moveToSide(d) {
    clearTimeout(anim)
    const m = el('marker')
    const z = root.querySelector('.thirds')
    m.style.transform = 'translateX(' + (d * z.clientWidth) / 3 + 'px)'
    m.classList.add('away')
    el('sim').textContent = 'Simulación · ' + z.children[d === 1 ? 2 : 0].innerText + ' · vuelve al centro'
    anim = setTimeout(() => {
      m.style.transform = ''
      m.classList.remove('away')
      el('sim').textContent = 'Centro confirmado · prueba otro lado'
    }, 1450)
  }
  // Compone la superficie de teclas de esta vista.
  function keyboard() {
    // Agrupa las teclas de una misma fila.
    const row = (a) =>
      '<div class="row">' +
      a
        .map((k) =>
          btn(
            k,
            'keyHit',
            (k.length > 1 ? 'special ' : '') +
              (shift && k === 'Mayús' ? 'active' : '') +
              (k === 'Espacio' ? 'space' : ''),
          ),
        )
        .join('') +
      '</div>'
    let a = sym ? ['1234567890', '@#$%&*+-/=', '!?¿¡()_'] : ['qwertyuiop', 'asdfghjklñ', 'zxcvbnm']
    if (shift) a = a.map((x) => x.toUpperCase())
    return (
      '<div class="deck"><div class="preview"><div id="sample"></div>' +
      btn('Borrar todo', 'clearSample') +
      '</div>' +
      row([...a[0]]) +
      row([...a[1]]) +
      row(['Mayús', ...a[2], '⌫']) +
      row([sym ? 'ABC' : '123', 'F11', ',', 'Espacio', '.', 'Enter']) +
      '<p id="keyMsg" class="inside tiny" aria-live="polite">' +
      (keyMsg || 'Prueba las teclas aquí. El texto se queda en la guía.') +
      '</p></div>'
    )
  }
  // Borra el contenido de la práctica de escritura.
  function clearSample() {
    sample = ''
    keyMsg = ''
    shift = sym = false
    updateDeck()
  }
  // Aplica la tecla elegida al ejemplo del tutorial.
  function keyHit(k) {
    keyMsg = ''
    if (k === 'F11') keyMsg = 'F11 se enviaría a la ventana activa desde el teclado flotante.'
    else if (k === 'Mayús') shift = !shift
    else if (['123', 'ABC'].includes(k)) sym = !sym
    else if (k === '⌫') sample = sample.slice(0, -1)
    else {
      sample += k === 'Espacio' ? ' ' : k === 'Enter' ? '\n' : k
      shift = false
    }
    updateDeck()
  }
  // Sincroniza las teclas visibles con el estado del ejercicio.
  function updateDeck() {
    root.querySelector('.deck').outerHTML = keyboard()
    displaySample()
  }
  // Refleja el texto de prueba en su campo de ejemplo.
  function displaySample() {
    if (el('sample')) {
      el('sample').textContent = sample
      el('sample').scrollTop = el('sample').scrollHeight
    }
  }
  // Muestra cómo queda el control cuando se oculta el panel principal.
  function floatView() {
    return (
      '<div class="desktop f' +
      ui.n +
      '"><span class="editline">Escribe aquí</span>' +
      (ui.n === 2
        ? '<span class="handle">' + ic('keyboard') + '</span>'
        : '<div class="floatkeys">' + Array.from({ length: 29 }, () => '<i></i>').join('') + '</div>') +
      '</div><p class="inside guide">' +
      [
        'Pulsa la pestaña inferior, arrástrala hacia arriba o haz V + T para abrir el teclado.',
        'El teclado se aparta del texto. Si cubre la línea, usa «Mover arriba» o «Mover abajo».',
        'La pestaña sigue visible abajo para que puedas volver a abrir el teclado.',
      ][ui.n] +
      '</p>'
    )
  }

  return {
    levels,
    zones,
    keyboard,
    floatView,
    displaySample,
    reset,
    // Cancela la actividad del ejemplo al cambiar de pantalla.
    stop: () => clearTimeout(anim),
    actions: { moveToSide, confirmLevel, clearSample, keyHit },
    vary,
  }
}
