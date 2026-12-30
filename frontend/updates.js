// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// El catálogo y la descarga pertenecen al motor. La interfaz solo envía la intención.
// updatePanel — Selecciona el texto y los botones según el estado del actualizador.
// Parámetros → settings = false → selecciona la variante de configuración.
// Llamadas posibles → ['available', 'downloading', 'ready', 'failed'].incl…, btn, ['checking', 'downloading',
// 'launching'].includes, ['available', 'downloading', 'ready'].includes.
// Devuelve el marcado que se inserta en la vista.
function updatePanel(settings = false) {
  // Si el motor aún no ha enviado un estado, se dibuja la vista inactiva.
  const u = state.update || { status: 'idle' }
  // Evalúa «!settings && (u.later || !['available', 'downloading', 'ready', 'failed'].includ» antes de entrar
  // en esta rama. Operaciones ['available', 'downloading', 'ready', 'failed'].includes(u.status).
  if (!settings && (u.later || !['available', 'downloading', 'ready', 'failed'].includes(u.status)))
    // Devuelve «''».
    return ''
  // Asocia «text» con «{ idle: 'Busca nuevas versiones sin salir de Visual Control.', checking: 'Buscan».
  const text = {
    // Define el campo «idle».
    idle: 'Busca nuevas versiones sin salir de Visual Control.',
    // Define el campo «checking».
    checking: 'Buscando actualizaciones…',
    // Define el campo «offline».
    offline: 'No se pudo consultar el catálogo. Puedes seguir usando la app.',
    // Define el campo «pending».
    pending: 'El canal de actualizaciones aún no está publicado.',
    // Define el campo «current».
    current: 'Estás al día.',
    // Define el campo «available».
    available: 'Hay una nueva versión disponible.',
    // Define el campo «downloading».
    downloading: 'Descargando el instalador · ' + (u.progress || 0) + ' %',
    // Define el campo «ready».
    ready: 'Instalador verificado. Guarda tu trabajo antes de cerrar Visual Control.',
    // Define el campo «launching».
    launching: 'Abriendo el instalador…',
    // Define el campo «failed».
    failed: 'No se pudo verificar o abrir el instalador. Tu instalación sigue intacta.',
  // Cierra el bloque o la expresión de updatePanel.
  }
  // Asocia «action» con «''».
  let action = ''
  // La vista comunica la intención de descargar. El motor decide qué archivo corresponde a la versión.
  // Operaciones btn('updates:download', 'Actualizar', 'primary').
  if (u.status === 'available') action = btn('updates:download', 'Actualizar', 'primary')
  // Evalúa «u.status === 'ready'» antes de entrar en esta rama. Actualiza «action» a partir de
  // «btn('updates:install', 'Cerrar e instalar', 'primary')». Construye el botón con su acción. Operaciones
  // btn('updates:install', 'Cerrar e instalar', 'primary').
  else if (u.status === 'ready') action = btn('updates:install', 'Cerrar e instalar', 'primary')
  // Evalúa «!['checking', 'downloading', 'launching'].includes(u.status)» antes de entrar en esta rama.
  // Operaciones ['checking', 'downloading', 'launching'].includes(u.status).
  else if (!['checking', 'downloading', 'launching'].includes(u.status))
    // Actualiza «action» a partir de «btn('updates:manual', 'Buscar actualizaciones')». Construye el botón con
    // su acción. Operaciones btn('updates:manual', 'Buscar actualizaciones').
    action = btn('updates:manual', 'Buscar actualizaciones')
  // Asocia «later» con «!settings && u.status !== 'launching' ? btn('updates:later', 'Más tarde', 'plain».
  // Escoge la alternativa según «!settings && u.status !== 'launching'». Construye el botón con su acción.
  // Operaciones btn('updates:later', 'Más tarde', 'plain').
  const later = !settings && u.status !== 'launching' ? btn('updates:later', 'Más tarde', 'plain') : ''
  // Devuelve «'<div class="updateRow"><div><b>Visual Control ' + (u.version && ['available', '».
  return (
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<div class="updateRow"><div><b>Visual Control ' +
    // Escoge la alternativa según «u.version && ['available', 'downloading', 'ready'].includes(u.status)».
    // Operaciones ['available', 'downloading', 'ready'].includes(u.status).
    (u.version && ['available', 'downloading', 'ready'].includes(u.status) ? u.version : state.version) +
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '</b><p>' +
    // Concatena este fragmento con el siguiente al generar la vista de updatePanel.
    text[u.status] +
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '</p></div><div class="row">' +
    // Concatena este fragmento con el siguiente al generar la vista de updatePanel.
    action +
    // Concatena este fragmento con el siguiente al generar la vista de updatePanel.
    later +
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '</div></div>'
  // Cierra el bloque o la expresión de updatePanel.
  )
// Cierra el bloque o la expresión de updatePanel.
}
// refreshUpdates — Refresca el panel al recibir una nueva instantánea de actualización.
// Sin parámetros explícitos.
// Llamadas posibles → $, JSON.stringify, updatePanel.
// No retorna un valor explícito. Al terminar devuelve undefined.
function refreshUpdates() {
  // Recorre los elementos en el orden del bucle. Reserva el nombre «id».
  for (const id of ['updateBanner', 'updatesSettings']) {
    // Asocia «panel» con «$(id)». Operaciones $(id).
    const panel = $(id)
    // Evalúa «!panel» antes de entrar en esta rama.
    if (!panel) continue
    // Asocia «key» con «JSON.stringify(state.update || {})». Convierte los datos a JSON. Operaciones
    // JSON.stringify(state.update || {}).
    const key = JSON.stringify(state.update || {})
    // Evalúa «panel.dataset.update === key» antes de entrar en esta rama.
    if (panel.dataset.update === key) continue
    // Actualiza «panel.dataset.update» a partir de «key».
    panel.dataset.update = key
    // Asocia «html» con «updatePanel(id === 'updatesSettings')». Operaciones updatePanel(id ===
    // 'updatesSettings').
    const html = updatePanel(id === 'updatesSettings')
    // Actualiza «panel.hidden» a partir de «!html».
    panel.hidden = !html
    // Evalúa «html !== panel.innerHTML» antes de entrar en esta rama. Actualiza «panel.innerHTML» a partir de
    // «html».
    if (html !== panel.innerHTML) panel.innerHTML = html
  // Cierra el bloque o la expresión de refreshUpdates.
  }
// Cierra el bloque o la expresión de refreshUpdates.
}
