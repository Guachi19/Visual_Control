// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// Estas simulaciones solo actualizan la guía. No envían teclas ni cambian niveles del equipo.
// guideDemos — Instala ejercicios en la guía para practicar sin enviar acciones al escritorio.
// Parámetros → root → contenedor del tutorial. ui → funciones de la interfaz de demostración.
// Retornos con valor → { levels, zones, keyboard, floatView, displaySample, reset, stop: () => cl…
function guideDemos(root, ui) {
  // Asocia «{ el, ic, hand, pose, pair, picture, btn, strip }» con «ui». Define el campo «el». Define el campo
  // «ic».
  const { el, ic, hand, pose, pair, picture, btn, strip } = ui
  // Asocia «level» con «52».
  let level = 52,
    // Asocia «fixed» con «52».
    fixed = 52,
    // Asocia «sample» con «'Hola'».
    sample = 'Hola',
    // Asocia «shift» con «false».
    shift = false,
    // Asocia «sym» con «false».
    sym = false,
    // Asocia «keyMsg» con «''».
    keyMsg = '',
    // Reserva el nombre «anim».
    anim
  // reset — Devuelve el ejemplo interactivo a su estado de partida.
  // Sin parámetros explícitos.
  // Llamadas posibles → clearTimeout.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function reset() {
    // Cancela la tarea programada. Operaciones clearTimeout(anim).
    clearTimeout(anim)
    // Actualiza «level» a partir de «fixed = ui.n === 1 ? 65 : 52». Actualiza «fixed» a partir de «ui.n === 1
    // ? 65 : 52». Escoge la alternativa según «ui.n === 1».
    level = fixed = ui.n === 1 ? 65 : 52
  // Cierra el bloque o la expresión de reset.
  }
  // levels — Prepara la práctica de brillo y volumen.
  // Sin parámetros explícitos.
  // Llamadas posibles → ic, picture, hand, btn.
  // Retornos con valor → '<div class="levelbox ' + (right ? 'reverse' : '') + '"><div class="rail">…
  function levels() {
    // Asocia «right» con «ui.n === 1».
    let right = ui.n === 1
    // Devuelve «'<div class="levelbox ' + (right ? 'reverse' : '') + '"><div class="rail">' + ic».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="levelbox ' +
      // Escoge la alternativa según «right».
      (right ? 'reverse' : '') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '"><div class="rail">' +
      // Escoge la alternativa según «right». Operaciones ic(right ? 'volume' : 'brightness').
      ic(right ? 'volume' : 'brightness') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<b id="pct">' +
      // Concatena este fragmento con el siguiente al generar la vista de levels.
      level +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '%</b><div><i id="fill" style="height:' +
      // Concatena este fragmento con el siguiente al generar la vista de levels.
      level +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '%"></i></div></div><div class="split"><div class="pose" id="gap">' +
      // Operaciones picture('level', !right).
      picture('level', !right) +
      // Define el campo «gap». Operaciones hand('level', !right, { gap: level }).
      hand('level', !right, { gap: level }) +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div><div class="instructions"><h3>1 · Dobla tres dedos</h3><p>Recoge el medio, el anular y el meñique durante 0,2 s. El nivel inicial se conserva.</p><h3>2 · Regula la distancia</h3><p>Separa índice y pulgar para subir. Acércalos para bajar.</p><h3>3 · Fija el valor</h3><p>Abre la ' +
      // Escoge la alternativa según «right».
      (right ? 'izquierda' : 'derecha') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      ' y cierra el puño de esa mano.</p></div></div></div><div class="democtrl"><label for="slider">Separación</label><input aria-label="Separación de los dedos" type="range" id="slider" value="' +
      // Concatena este fragmento con el siguiente al generar la vista de levels.
      level +
      // Concatena este fragmento con el siguiente al generar la vista de levels.
      '">' +
      // Construye el botón con su acción. Operaciones btn('Simular puño', 'confirmLevel', 'border').
      btn('Simular puño', 'confirmLevel', 'border') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<span id="lvstatus" aria-live="polite">' +
      // Concatena este fragmento con el siguiente al generar la vista de levels.
      ('Fijo en ' + fixed + '%') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</span></div>'
    // Cierra el bloque o la expresión de levels.
    )
  // Cierra el bloque o la expresión de levels.
  }
  // vary — Modifica el valor simulado al separar o acercar las puntas.
  // Parámetros → v → valor asociado al control.
  // Llamadas posibles → el, picture, hand.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function vary(v) {
    // Actualiza «level» a partir de «v».
    level = v
    // Actualiza «el('pct').innerText» a partir de «v + '%'». Operaciones el('pct').
    el('pct').innerText = v + '%'
    // Actualiza «el('fill').style.height» a partir de «v + '%'». Operaciones el('fill').
    el('fill').style.height = v + '%'
    // Actualiza «el('gap').innerHTML» a partir de «picture('level', ui.n === 0) + hand('level', ui.n === 0, {
    // gap: v })». Operaciones el('gap') · picture('level', ui.n === 0) · hand('level', ui.n === 0, { gap: v
    // }).
    el('gap').innerHTML = picture('level', ui.n === 0) + hand('level', ui.n === 0, { gap: v })
    // Actualiza «el('lvstatus').innerText» a partir de «'Vista previa'». Operaciones el('lvstatus').
    el('lvstatus').innerText = 'Vista previa'
  // Cierra el bloque o la expresión de vary.
  }
  // confirmLevel — Confirma el valor mostrado en el ejercicio de niveles.
  // Sin parámetros explícitos.
  // Llamadas posibles → el.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function confirmLevel() {
    // Actualiza «fixed» a partir de «level».
    fixed = level
    // Actualiza «el('lvstatus').innerText» a partir de «'Fijo en ' + fixed + '%'». Operaciones el('lvstatus').
    el('lvstatus').innerText = 'Fijo en ' + fixed + '%'
  // Cierra el bloque o la expresión de confirmLevel.
  }

  // zones — Representa el centro y las salidas laterales para navegación o reproducción.
  // Parámetros → player → activa la variante de reproducción.
  // Llamadas posibles → pair, pose, btn, ic, hand.
  // Retornos con valor → pair( pose('palm', true, 'Abre la izquierda', 'Coloca la palma en el centr… o '<p
  // class="inside">' + caption + '</p><div class="thirds">' + btn(ic('back…
  function zones(player) {
    // Evalúa «player && ui.n === 1» antes de entrar en esta rama.
    if (player && ui.n === 1)
      // Devuelve «pair( pose('palm', true, 'Abre la izquierda', 'Coloca la palma en el centro y es».
      // Operaciones pair(pose('palm', true, 'Abre la izquierda', '…, pose( 'fist', true, 'Cierra para
      // pausar',…).
      return pair(
        // Operaciones pose('palm', true, 'Abre la izquierda', 'Coloca la palma en el centro y espera el…).
        pose('palm', true, 'Abre la izquierda', 'Coloca la palma en el centro y espera el aro verde.'),
        // Operaciones pose('fist', true, 'Cierra para pausar', 'Para reanudar, vuelve a abrir y cerrar l…).
        pose(
          // Aporta al ejemplo de la guía el valor «'fist'».
          'fist',
          // Aporta al ejemplo de la guía el valor «true».
          true,
          // Aporta al ejemplo de la guía el valor «'Cierra para pausar'».
          'Cierra para pausar',
          // Aporta al ejemplo de la guía el valor «'Para reanudar, vuelve a abrir y cerrar la izquierda en el
          // ce…».
          'Para reanudar, vuelve a abrir y cerrar la izquierda en el centro.',
        // Cierra el bloque o la expresión de zones.
        ),
      // Cierra el bloque o la expresión de zones.
      )
    // Asocia «right» con «player ? ui.n === 2 : ui.n === 1». Escoge la alternativa según «player».
    const right = player ? ui.n === 2 : ui.n === 1,
      // Asocia «both» con «!player && ui.n === 2».
      both = !player && ui.n === 2
    // Asocia «[a, b, caption]» con «player ? right ? ['−10 segundos', '+10 segundos', 'Mueve la derecha. El
    // salto de». Escoge la alternativa según «player».
    const [a, b, caption] = player
      // Escoge la alternativa según «right».
      ? right
        // Si se cumple la condición anterior, elige esta variante de la vista.
        ? ['−10 segundos', '+10 segundos', 'Mueve la derecha. El salto depende del reproductor.']
        // Elige esta alternativa cuando la condición anterior es falsa.
        : ['Pista anterior', 'Pista siguiente', 'Mueve la palma izquierda para cambiar de canción.']
      // Elige esta alternativa cuando la condición anterior es falsa.
      : [
          // Agrupa datos de la guía que se mostrarán juntos en la sección zones.
          [
            // Aporta al ejemplo de la guía el valor «'Flecha izquierda'».
            'Flecha izquierda',
            // Aporta al ejemplo de la guía el valor «'Flecha derecha'».
            'Flecha derecha',
            // Aporta al ejemplo de la guía el valor «'Mueve la palma izquierda para enviar ← o → a la ventana
            // acti…».
            'Mueve la palma izquierda para enviar ← o → a la ventana activa.',
          // Cierra el bloque o la expresión de zones.
          ],
          // Agrupa datos de la guía que se mostrarán juntos en la sección zones.
          [
            // Aporta al ejemplo de la guía el valor «'Pestaña anterior'».
            'Pestaña anterior',
            // Aporta al ejemplo de la guía el valor «'Pestaña siguiente'».
            'Pestaña siguiente',
            // Aporta al ejemplo de la guía el valor «'Mueve la derecha para enviar Ctrl + Re Pág o Ctrl + Av
            // Pág.'».
            'Mueve la derecha para enviar Ctrl + Re Pág o Ctrl + Av Pág.',
          // Cierra el bloque o la expresión de zones.
          ],
          // Agrupa datos de la guía que se mostrarán juntos en la sección zones.
          [
            // Aporta al ejemplo de la guía el valor «'Programa anterior'».
            'Programa anterior',
            // Aporta al ejemplo de la guía el valor «'Programa siguiente'».
            'Programa siguiente',
            // Aporta al ejemplo de la guía el valor «'Mantén la V derecha y mueve la palma izquierda. Equivale
            // a M…».
            'Mantén la V derecha y mueve la palma izquierda. Equivale a Mayús + Alt + Tab o Alt + Tab.',
          // Cierra el bloque o la expresión de zones.
          ],
        // Forma parte de la configuración de la vista zones y aporta «][ui.n]».
        ][ui.n]
    // Devuelve «'<p class="inside">' + caption + '</p><div class="thirds">' + btn(ic('back') + '».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<p class="inside">' +
      // Concatena este fragmento con el siguiente al generar la vista de zones.
      caption +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</p><div class="thirds">' +
      // Construye el botón con su acción. Operaciones btn(ic('back') + '<span>' + a + '</span>',
      // 'moveToSide:-1', 'zone') · ic('back').
      btn(ic('back') + '<span>' + a + '</span>', 'moveToSide:-1', 'zone') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="zone ' +
      // Escoge la alternativa según «right».
      (right ? 'r' : '') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '"><span class="marker" id="marker">' +
      // Define el campo «center». Operaciones hand('palm', !right, { center: false }).
      hand('palm', !right, { center: false }) +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<i>' +
      // Escoge la alternativa según «right».
      (right ? 'D' : 'I') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</i></span><span>Centro</span></div>' +
      // Construye el botón con su acción. Operaciones btn(ic('right') + '<span>' + b + '</span>',
      // 'moveToSide:1', 'zone') · ic('right').
      btn(ic('right') + '<span>' + b + '</span>', 'moveToSide:1', 'zone') +
      // Escoge la alternativa según «both». Operaciones hand('v').
      (both ? '<div class="holdV">' + hand('v') + 'V fija</div>' : '') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div><p class="inside tiny" id="sim" aria-live="polite">Prueba un lado en la guía. El aro verde indica que puedes moverte.</p><p class="inside guide">Abre la palma en el centro 0,12 s. Pasa a un lado 0,12 s y vuelve al centro para repetir.</p>'
    // Cierra el bloque o la expresión de zones.
    )
  // Cierra el bloque o la expresión de zones.
  }
  // moveToSide — Ejecuta un desplazamiento de ejemplo y actualiza el indicador correspondiente.
  // Parámetros → d → sentido del movimiento.
  // Llamadas posibles → clearTimeout, el, root.querySelector, m.classList.add, setTimeout.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function moveToSide(d) {
    // Cancela la tarea programada. Operaciones clearTimeout(anim).
    clearTimeout(anim)
    // Asocia «m» con «el('marker')». Operaciones el('marker').
    const m = el('marker')
    // Asocia «z» con «root.querySelector('.thirds')». Busca el primer elemento que coincide con el selector.
    // Operaciones root.querySelector('.thirds').
    const z = root.querySelector('.thirds')
    // Actualiza «m.style.transform» a partir de «'translateX(' + (d * z.clientWidth) / 3 + 'px)'».
    m.style.transform = 'translateX(' + (d * z.clientWidth) / 3 + 'px)'
    // Operaciones m.classList.add('away').
    m.classList.add('away')
    // Actualiza «el('sim').textContent» a partir de «'Simulación · ' + z.children[d === 1 ? 2 : 0].innerText +
    // ' · vuelve al centro'». Escoge la alternativa según «d === 1». Operaciones el('sim').
    el('sim').textContent = 'Simulación · ' + z.children[d === 1 ? 2 : 0].innerText + ' · vuelve al centro'
    // Actualiza «anim» a partir de «setTimeout(() => { m.style.transform = '' m.classList.remove('away')
    // el('sim').t». Difiere la acción sin bloquear la vista. Operaciones setTimeout(función de respuesta,
    // 1450).
    anim = setTimeout(() => {
      // Actualiza «m.style.transform» a partir de «''».
      m.style.transform = ''
      // Quita el elemento del documento. Operaciones m.classList.remove('away').
      m.classList.remove('away')
      // Actualiza «el('sim').textContent» a partir de «'Centro confirmado · prueba otro lado'». Operaciones
      // el('sim').
      el('sim').textContent = 'Centro confirmado · prueba otro lado'
    // Forma parte de la configuración de la vista moveToSide y aporta «}, 1450)».
    }, 1450)
  // Cierra el bloque o la expresión de moveToSide.
  }
  // keyboard — Compone la superficie de teclas de esta vista.
  // Sin parámetros explícitos.
  // Llamadas posibles → a.map, btn, row.
  // Devuelve el marcado que se inserta en la vista.
  function keyboard() {
    // row — Agrupa las teclas de una misma fila.
    // Parámetros → a → teclas de la fila.
    // Llamadas posibles → a .map((k) => btn( k, 'keyHit', (k.length > 1 ? 'spe…, a .map.
    // Devuelve el marcado que se inserta en la vista.
    const row = (a) =>
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="row">' +
      // Transforma cada elemento para construir una lista nueva. Operaciones a .map(función de respuesta).
      a
        // Ejecuta «.map» dentro de row.
        .map((k) =>
          // Construye el botón con su acción. Operaciones btn(k, 'keyHit', (k.length > 1 ? 'special ' : '') +
          // (shift…).
          btn(
            // Forma parte de la configuración de la vista row y aporta «k,».
            k,
            // Aporta al ejemplo de la guía el valor «'keyHit'».
            'keyHit',
            // Escoge la alternativa según «k.length > 1».
            (k.length > 1 ? 'special ' : '') +
              // Escoge la alternativa según «shift && k === 'Mayús'».
              (shift && k === 'Mayús' ? 'active' : '') +
              // Escoge la alternativa según «k === 'Espacio'».
              (k === 'Espacio' ? 'space' : ''),
          // Cierra el bloque o la expresión de row.
          ),
        // Cierra el bloque o la expresión de row.
        )
        // Ejecuta «.join» dentro de row.
        .join('') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div>'
    // Asocia «a» con «sym ? ['1234567890', '@#$%&*+-/=', '!?¿¡()_'] : ['qwertyuiop', 'asdfghjklñ', 'zx».
    // Escoge la alternativa según «sym».
    let a = sym ? ['1234567890', '@#$%&*+-/=', '!?¿¡()_'] : ['qwertyuiop', 'asdfghjklñ', 'zxcvbnm']
    // Evalúa «shift» antes de entrar en esta rama. Actualiza «a» a partir de «a.map((x) => x.toUpperCase())».
    // Transforma cada elemento para construir una lista nueva. Operaciones a.map(función de respuesta) ·
    // x.toUpperCase().
    if (shift) a = a.map((x) => x.toUpperCase())
    // Devuelve «'<div class="deck"><div class="preview"><div id="sample"></div>' + btn('Borrar t».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="deck"><div class="preview"><div id="sample"></div>' +
      // Construye el botón con su acción. Operaciones btn('Borrar todo', 'clearSample').
      btn('Borrar todo', 'clearSample') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div>' +
      // Operaciones row([...a[0]]).
      row([...a[0]]) +
      // Operaciones row([...a[1]]).
      row([...a[1]]) +
      // Operaciones row(['Mayús', ...a[2], '⌫']).
      row(['Mayús', ...a[2], '⌫']) +
      // Escoge la alternativa según «sym». Operaciones row([sym ? 'ABC' : '123', 'F11', ',', 'Espaci…).
      row([sym ? 'ABC' : '123', 'F11', ',', 'Espacio', '.', 'Enter']) +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<p id="keyMsg" class="inside tiny" aria-live="polite">' +
      // Concatena este fragmento con el siguiente al generar la vista de keyboard.
      (keyMsg || 'Prueba las teclas aquí. El texto se queda en la guía.') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</p></div>'
    // Cierra el bloque o la expresión de keyboard.
    )
  // Cierra el bloque o la expresión de keyboard.
  }
  // clearSample — Borra el contenido de la práctica de escritura.
  // Sin parámetros explícitos.
  // Llamadas posibles → updateDeck.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function clearSample() {
    // Actualiza «sample» a partir de «''».
    sample = ''
    // Actualiza «keyMsg» a partir de «''».
    keyMsg = ''
    // Actualiza «shift» a partir de «sym = false». Actualiza «sym» a partir de «false».
    shift = sym = false
    // Operaciones updateDeck().
    updateDeck()
  // Cierra el bloque o la expresión de clearSample.
  }
  // keyHit — Aplica la tecla elegida al ejemplo del tutorial.
  // Parámetros → k → clave del control o de la opción.
  // Llamadas posibles → ['123', 'ABC'].includes, sample.slice, updateDeck.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function keyHit(k) {
    // Actualiza «keyMsg» a partir de «''».
    keyMsg = ''
    // Evalúa «k === 'F11'» antes de entrar en esta rama. Actualiza «keyMsg» a partir de «'F11 se enviaría a la
    // ventana activa desde el teclado flotante.'».
    if (k === 'F11') keyMsg = 'F11 se enviaría a la ventana activa desde el teclado flotante.'
    // Evalúa «k === 'Mayús'» antes de entrar en esta rama. Actualiza «shift» a partir de «!shift».
    else if (k === 'Mayús') shift = !shift
    // Evalúa «['123', 'ABC'].includes(k)» antes de entrar en esta rama. Actualiza «sym» a partir de «!sym».
    // Operaciones ['123', 'ABC'].includes(k).
    else if (['123', 'ABC'].includes(k)) sym = !sym
    // Evalúa «k === '⌫'» antes de entrar en esta rama. Actualiza «sample» a partir de «sample.slice(0, -1)».
    // Operaciones sample.slice(0, -1).
    else if (k === '⌫') sample = sample.slice(0, -1)
    // Sigue esta alternativa si no se tomó la rama anterior.
    else {
      // Actualiza «sample» a partir de «k === 'Espacio' ? ' ' : k === 'Enter' ? '\n' : k». Escoge la
      // alternativa según «k === 'Espacio'». Escoge la alternativa según «k === 'Enter'». Combina el valor
      // anterior de «sample» con «k === 'Espacio' ? ' ' : k === 'Enter' ? '\n' : k» mediante +=.
      sample += k === 'Espacio' ? ' ' : k === 'Enter' ? '\n' : k
      // Actualiza «shift» a partir de «false».
      shift = false
    // Cierra el bloque o la expresión de keyHit.
    }
    // Operaciones updateDeck().
    updateDeck()
  // Cierra el bloque o la expresión de keyHit.
  }
  // updateDeck — Sincroniza las teclas visibles con el estado del ejercicio.
  // Sin parámetros explícitos.
  // Llamadas posibles → root.querySelector, keyboard, displaySample.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function updateDeck() {
    // Actualiza «root.querySelector('.deck').outerHTML» a partir de «keyboard()». Busca el primer elemento que
    // coincide con el selector. Operaciones root.querySelector('.deck') · keyboard().
    root.querySelector('.deck').outerHTML = keyboard()
    // Operaciones displaySample().
    displaySample()
  // Cierra el bloque o la expresión de updateDeck.
  }
  // displaySample — Refleja el texto de prueba en su campo de ejemplo.
  // Sin parámetros explícitos.
  // Llamadas posibles → el.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  function displaySample() {
    // Evalúa «el('sample')» antes de entrar en esta rama. Operaciones el('sample').
    if (el('sample')) {
      // Actualiza «el('sample').textContent» a partir de «sample». Operaciones el('sample').
      el('sample').textContent = sample
      // Actualiza «el('sample').scrollTop» a partir de «el('sample').scrollHeight». Operaciones el('sample').
      el('sample').scrollTop = el('sample').scrollHeight
    // Cierra el bloque o la expresión de displaySample.
    }
  // Cierra el bloque o la expresión de displaySample.
  }
  // floatView — Muestra cómo queda el control cuando se oculta el panel principal.
  // Sin parámetros explícitos.
  // Llamadas posibles → ic, Array.from({ length: 29 }, () => '<i></i>').join, Array.from.
  // Retornos con valor → '<div class="desktop f' + ui.n + '"><span class="editline">Escribe aquí</s…
  function floatView() {
    // Devuelve «'<div class="desktop f' + ui.n + '"><span class="editline">Escribe aquí</span>' ».
    return (
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '<div class="desktop f' +
      // Concatena este fragmento con el siguiente al generar la vista de floatView.
      ui.n +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '"><span class="editline">Escribe aquí</span>' +
      // Escoge la alternativa según «ui.n === 2».
      (ui.n === 2
        // Operaciones ic('keyboard').
        ? '<span class="handle">' + ic('keyboard') + '</span>'
        // Une las partes de texto. Define el campo «length». Operaciones Array.from({ length: 29 }, () =>
        // '<i></i>').join('') · Array.from({ length: 29 }, función de respuesta).
        : '<div class="floatkeys">' + Array.from({ length: 29 }, () => '<i></i>').join('') + '</div>') +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</div><p class="inside guide">' +
      // Agrupa datos de la guía que se mostrarán juntos en la sección floatView.
      [
        // Aporta al ejemplo de la guía el valor «'Pulsa la pestaña inferior, arrástrala hacia arriba o haz V
        // +…».
        'Pulsa la pestaña inferior, arrástrala hacia arriba o haz V + T para abrir el teclado.',
        // Aporta al ejemplo de la guía el valor «'El teclado se aparta del texto. Si cubre la línea, usa
        // «Move…».
        'El teclado se aparta del texto. Si cubre la línea, usa «Mover arriba» o «Mover abajo».',
        // Aporta al ejemplo de la guía el valor «'La pestaña sigue visible abajo para que puedas volver a
        // abri…».
        'La pestaña sigue visible abajo para que puedas volver a abrir el teclado.',
      // Concatena este fragmento con el siguiente al generar la vista de floatView.
      ][ui.n] +
      // Añade al HTML del componente los elementos que se ven en esta plantilla.
      '</p>'
    // Cierra el bloque o la expresión de floatView.
    )
  // Cierra el bloque o la expresión de floatView.
  }

  // Devuelve «{ levels, zones, keyboard, floatView, displaySample, reset, stop: () => clearTim».
  return {
    // Define el campo «levels».
    levels,
    // Define el campo «zones».
    zones,
    // Define el campo «keyboard».
    keyboard,
    // Define el campo «floatView».
    floatView,
    // Define el campo «displaySample».
    displaySample,
    // Define el campo «reset».
    reset,
    // stop — Cancela la actividad del ejemplo al cambiar de pantalla. Operaciones clearTimeout(anim).
    // Sin parámetros explícitos.
    // Llamadas posibles → clearTimeout.
    // Retornos con valor → clearTimeout(anim).
    stop: () => clearTimeout(anim),
    // Define el campo «actions». Define el campo «moveToSide». Define el campo «confirmLevel».
    actions: { moveToSide, confirmLevel, clearSample, keyHit },
    // Define el campo «vary».
    vary,
  // Cierra el bloque o la expresión de guideDemos.
  }
// Cierra el bloque o la expresión de guideDemos.
}
