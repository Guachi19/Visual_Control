'use strict'
// El catálogo y la descarga pertenecen al motor. La interfaz solo envía la intención.
function updatePanel(settings = false) {
  const u = state.update || { status: 'idle' }
  if (!settings && (u.later || !['available', 'downloading', 'ready', 'failed'].includes(u.status)))
    return ''
  const text = {
    idle: 'Busca nuevas versiones sin salir de Visual Control.',
    checking: 'Buscando actualizaciones…',
    offline: 'No se pudo consultar el catálogo. Puedes seguir usando la app.',
    pending: 'El canal de actualizaciones aún no está publicado.',
    current: 'Estás al día.',
    available: 'Hay una nueva versión disponible.',
    downloading: 'Descargando el instalador · ' + (u.progress || 0) + ' %',
    ready: 'Instalador verificado. Guarda tu trabajo antes de cerrar Visual Control.',
    launching: 'Abriendo el instalador…',
    failed: 'No se pudo verificar o abrir el instalador. Tu instalación sigue intacta.',
  }
  let action = ''
  if (u.status === 'available') action = btn('updates:download', 'Actualizar', 'primary')
  else if (u.status === 'ready') action = btn('updates:install', 'Cerrar e instalar', 'primary')
  else if (!['checking', 'downloading', 'launching'].includes(u.status))
    action = btn('updates:manual', 'Buscar actualizaciones')
  const later = !settings && u.status !== 'launching' ? btn('updates:later', 'Más tarde', 'plain') : ''
  return (
    '<div class="updateRow"><div><b>Visual Control ' +
    (u.version && ['available', 'downloading', 'ready'].includes(u.status) ? u.version : state.version) +
    '</b><p>' +
    text[u.status] +
    '</p></div><div class="row">' +
    action +
    later +
    '</div></div>'
  )
}
function refreshUpdates() {
  for (const id of ['updateBanner', 'updatesSettings']) {
    const panel = $(id)
    if (!panel) continue
    const key = JSON.stringify(state.update || {})
    if (panel.dataset.update === key) continue
    panel.dataset.update = key
    const html = updatePanel(id === 'updatesSettings')
    panel.hidden = !html
    if (html !== panel.innerHTML) panel.innerHTML = html
  }
}
