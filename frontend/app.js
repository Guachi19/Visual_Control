// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// $ — Localiza el elemento por su identificador para actualizar solo el control requerido. Operaciones
// document.getElementById(id).
// Parámetros → id → identificador del elemento del documento.
// Llamadas posibles → document.getElementById.
// Retornos con valor → document.getElementById(id).
const $=id=>document.getElementById(id)
// La misma interfaz sirve para el panel principal y para las ventanas auxiliares. El anfitrión indica el papel
// al crearlas.
const role=window.VC_ROLE||document.documentElement.dataset.role
// Actualiza «document.documentElement.dataset.role» a partir de «role».
document.documentElement.dataset.role=role
// Asocia «names» con «{mouse:'Mouse',multimedia:'Multimedia',keyboard:'Teclado',lsc:'LSC'}». Define el campo
// «mouse». Define el campo «multimedia».
const names={mouse:'Mouse',multimedia:'Multimedia',keyboard:'Teclado',lsc:'LSC'}
// Asocia «help» con «{mouse:'Cursor, clics y dibujo',multimedia:'Brillo, volumen y reproducción',keyb». Define
// el campo «mouse». Define el campo «multimedia».
const help={mouse:'Cursor, clics y dibujo',multimedia:'Brillo, volumen y reproducción',keyboard:'Teclado en pantalla',lsc:'Experimental · escritura por señas'}
// brandMark — Devuelve la marca que recibe el logo desde la hoja de estilos.
// Sin parámetros explícitos.
// Devuelve el marcado que se inserta en la vista.
const brandMark=()=>'<i class="brandMark" aria-hidden="true"></i>'
// Asocia «symbols» con «{ book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>', cycle:'<».
const symbols={
// Define el campo «book».
book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
// Define el campo «cycle».
cycle:'<path d="M4 8a9 9 0 0115-2l2 2m0-5v5h-5M20 16a9 9 0 01-15 2l-2-2m0 5v-5h5"/>',
// Define el campo «logo».
logo:'<path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="4"/><path d="M3 7V3h4M17 21h4v-4"/>',
// Define el campo «back». Define el campo «right».
back:'<path d="M20 12H4m7-7-7 7 7 7"/>',right:'<path d="M4 12h16m-7-7 7 7-7 7"/>',
// Define el campo «hide».
hide:'<path d="M3 3l18 18M10 5q7-1 12 7l-3 4M6 6l-4 6q7 11 16 6M10 10a3 3 0 004 4"/>',
// Define el campo «keyboard».
keyboard:'<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M6 9h.3M10 9h.3M14 9h.3M18 9h.3M6 12h.3M10 12h.3M14 12h.3M18 12h.3M8 15h8"/>',
// Define el campo «tablet».
tablet:'<rect x="2" y="4" width="20" height="16" rx="3"/><path d="M9 12h6m-3-3v6"/>',
// Define el campo «pen».
pen:'<path d="M15 5l4 4m-16 12 5-1L21 7a2 2 0 0 0-4-4L4 16l-1 5Z"/>',
// Define el campo «eye».
eye:'<path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3.5"/>',
// Define el campo «hand».
hand:'<path d="M7 12V6a1.5 1.5 0 0 1 3 0v4-6a1.5 1.5 0 0 1 3 0v6-5a1.5 1.5 0 0 1 3 0v6-3a1.5 1.5 0 0 1 3 0v7q0 7-6 7-4 0-6-3l-4-6q-1-3 2-2l2 2Z"/>',
// Define el campo «camera».
camera:'<rect x="2" y="6" width="14" height="12" rx="3"/><path d="M16 10l6-3v10l-6-3"/>',
// Define el campo «settings».
settings:'<path d="M3 6h6m4 0h8M3 12h11m4 0h3M3 18h3m4 0h11"/><circle cx="11" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
// Define el campo «mouse».
mouse:'<path d="M5 3l15 10-7 1 4 6-3 2-4-7-5 5Z"/>',
// Define el campo «volume».
volume:'<path d="M3 9h4l5-4v14l-5-4H3Z M16 8q4 4 0 8M19 5q7 7 0 14"/>',
// Define el campo «brightness».
brightness:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M18 18l1.5 1.5M5 19l1.5-1.5M18 6l1.5-1.5"/>',
// Define el campo «play». Define el campo «pause».
play:'<path d="M7 4l13 8-13 8Z"/>',pause:'<path d="M8 5v14m8-14v14"/>',
// Define el campo «prev». Define el campo «next».
prev:'<path d="M5 5v14M19 5L8 12l11 7Z"/>',next:'<path d="M19 5v14M5 5l11 7-11 7Z"/>',
// Define el campo «close».
close:'<path d="M6 6l12 12M6 18L18 6"/>',
// Define el campo «cube».
cube:'<path d="M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10"/>',
// Define el campo «report».
report:'<path d="M4 4h16v13H9l-5 4zM8 9h8m-8 4h5"/>'
// Cierra la estructura abierta en las líneas anteriores.
}
// icon — Inserta la geometría del icono elegido dentro de un SVG reutilizable.
// Parámetros → k → clave del control o de la opción.
// Devuelve el marcado que se inserta en la vista.
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+symbols[k]+'</svg>'
// art — Genera la ilustración de la tarjeta del modo indicado.
// Parámetros → k → clave del control o de la opción.
// Llamadas posibles → [26,50,74].map((x,i)=>'<path d="M'+x+' 18v64" opacit…, [26,50,74].map,
// [36,49].map(y=>[18,32,46,60,74].map(x=>'<path d="M'+…, [36,49].map, dots.
// Devuelve el marcado que se inserta en la vista.
function art(k){
 // dots — Convierte cada coordenada en un nodo circular del dibujo. Operaciones pts.map(función de respuesta).
 // Parámetros → pts → puntos de la ilustración.
 // Llamadas posibles → pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3…, pts.map.
 // Retornos con valor → pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3.1" fill="#FDDD37" str…
 const dots=pts=>pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3.1" fill="#FDDD37" stroke="none"/>').join('')
 // Asocia «pics» con «{ mouse:'<path d="M17 32V18h14m37 0h14v14M17 68v14h14m37 0h14V68" opacity=".65"/».
 const pics={
 // Define el campo «mouse».
 mouse:'<path d="M17 32V18h14m37 0h14v14M17 68v14h14m37 0h14V68" opacity=".65"/><path d="M33 29l42 26-19 4 11 18-10 5-10-19-13 13Z" fill="#414152" stroke="#414152"/><path d="M18 46h5M29 19l-4-5m22 9 2-7" stroke="#fff5bd" />',
 // Define el campo «multimedia». Transforma cada elemento para construir una lista nueva. Operaciones
 // [26,50,74].map(función de respuesta).
 multimedia:[26,50,74].map((x,i)=>'<path d="M'+x+' 18v64" opacity=".55" stroke-width="5"/><path d="M'+x+' '+[53,32,64][i]+'V82" stroke-width="5"/><circle cx="'+x+'" cy="'+[53,32,64][i]+'" r="8" fill="'+(i===1?'#FDDD37':'#bdafff')+'" stroke="#414152"/>').join(''),
 // Define el campo «keyboard». Transforma cada elemento para construir una lista nueva. Operaciones
 // [36,49].map(función de respuesta) · [18,32,46,60,74].map(función de respuesta).
 keyboard:'<rect x="6" y="23" width="88" height="55" rx="10"/>'+[36,49].map(y=>[18,32,46,60,74].map(x=>'<path d="M'+x+' '+y+'h7" stroke-width="5"/>').join('')).join('')+'<path d="M34 64h32" stroke="#FDDD37" stroke-width="5"/>',
 // Define el campo «lsc». Operaciones dots([[37,56],[49,44],[61,44],[73,50],[55,81],…).
 lsc:'<path d="M42 88L25 68 14 48 23 44 37 56 31 21Q35 12 40 19L49 44 50 10Q56 4 60 12L61 44 69 18Q76 13 78 22L73 50 83 35Q91 31 92 40L84 69 72 88Z" fill="#9c8bee22"/><path opacity=".65" d="M42 88l-5-32 12-12h12l12 6 11 19m-35-25 6 37 6-37m-6 37 18-31M25 68l30 13"/>'+dots([[37,56],[49,44],[61,44],[73,50],[55,81],[25,68],[84,69],[55,11]])
 // Cierra el bloque o la expresión de art.
 }
 // Devuelve «'<svg class="art" viewBox="0 0 100 100" aria-hidden="true">'+pics[k]+'</svg>'».
 return '<svg class="art" viewBox="0 0 100 100" aria-hidden="true">'+pics[k]+'</svg>'
// Cierra el bloque o la expresión de art.
}
// Reserva el nombre «state». Asocia «mode» con «''». Asocia «writing» con «''».
let state,mode='',writing='',drag=null,rotateModel=null
// Asocia «sendQueue» con «Promise.resolve()». Operaciones Promise.resolve().
let sendQueue=Promise.resolve()
// send — Pasa una orden y su valor al puente nativo para que Python decida si procede.
// Parámetros → op → operación destinada al motor. v → valor asociado al control.
// Llamadas posibles → sendQueue.then(()=>{ if(window.__TAURI__)return wind…, sendQueue.then.
// No retorna un valor explícito. Al terminar devuelve undefined.
function send(op,v){
 // Asocia «payload» con «{op,v,role}». Define el campo «op». Define el campo «v».
 const payload={op,v,role}
 // Actualiza «sendQueue» a partir de «sendQueue.then(()=>{ if(window.__TAURI__)return
 // window.__TAURI__.core.invoke('po». Operaciones sendQueue.then(función de respuesta).
 sendQueue=sendQueue.then(()=>{
  // Evalúa «window.__TAURI__» antes de entrar en esta rama. Devuelve
  // «window.__TAURI__.core.invoke('post',{payload})». Operaciones window.__TAURI__.core.invoke('post',
  // {payload}).
  if(window.__TAURI__)return window.__TAURI__.core.invoke('post',{payload})
  // Evalúa «window.pywebview?.api» antes de entrar en esta rama. Devuelve
  // «window.pywebview.api.post(payload)». Operaciones window.pywebview.api.post(payload).
  if(window.pywebview?.api)return window.pywebview.api.post(payload)
 // Entra en la rama si se cumple «$('message')». Evalúa «$('message')» antes de entrar en esta rama.
 // Operaciones console.error(e) · $('message') · msg('No se pudo contactar el motor.').
 }).catch(e=>{console.error(e);if($('message'))msg('No se pudo contactar el motor.')})
// Cierra el bloque o la expresión de send.
}
// clamp — Limita el valor entre un mínimo y un máximo antes de representarlo. Operaciones Math.min(b,
// Math.max(a,v)) · Math.max(a, v).
// Parámetros → v → valor asociado al control. a → límite inferior. b → límite superior.
// Llamadas posibles → Math.min, Math.max.
// Retornos con valor → Math.min(b,Math.max(a,v)).
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
// btn — Construye un botón con la acción que reconocerá el controlador de clics.
// Parámetros → action → acción asociada al botón. text → texto que se presenta. cls='' → clase CSS adicional.
// title='' → descripción emergente.
// Devuelve el marcado que se inserta en la vista.
const btn=(action,text,cls='',title='')=>'<button type="button" data-act="'+action+'" class="'+cls+'" title="'+title+'">'+text+'</button>'
// choices — Convierte los valores de configuración en opciones de un selector. Operaciones
// Object.entries(values).map(función de respuesta) · Object.entries(values).
// Parámetros → k → clave del control o de la opción. values → opciones de la lista.
// Llamadas posibles → Object.entries(values).map(([v,t])=>'<option value="…, Object.entries(values).map,
// Object.entries.
// Devuelve el marcado que se inserta en la vista.
const choices=(k,values)=>'<select data-cfg="'+k+'">'+Object.entries(values).map(([v,t])=>'<option value="'+v+'" '+(state.cfg[k]===v?'selected':'')+'>'+t+'</option>').join('')+'</select>'
// range — Construye un deslizador con etiqueta, límites y paso.
// Parámetros → k → clave del control o de la opción. label → etiqueta visible. a → mínimo. b → máximo. step →
// separación entre valores.
// Devuelve el marcado que se inserta en la vista.
const range=(k,label,a,b,step)=>'<label><span class="between">'+label+'<output id="'+k+'Val">'+state.cfg[k]+'</output></span><input data-cfg="'+k+'" type="range" min="'+a+'" max="'+b+'" step="'+step+'" value="'+state.cfg[k]+'"></label>'
// check — Crea la casilla asociada a una preferencia booleana.
// Parámetros → k → clave del control o de la opción. label → etiqueta visible.
// Devuelve el marcado que se inserta en la vista.
const check=(k,label)=>'<label class="row"><input type="checkbox" data-cfg="'+k+'" '+(state.cfg[k]?'checked':'')+'>'+label+'</label>'
// title — Compone una cabecera con título, descripción y acción opcional.
// Parámetros → h → encabezado del panel. p → subtítulo del panel. action='' → acción asociada al botón.
// Devuelve el marcado que se inserta en la vista.
function title(h,p,action=''){return '<div class="between title"><div><h1>'+h+'</h1><p>'+p+'</p></div>'+action+'</div>'}
// availableModes — Filtra los modos según las funciones habilitadas en esta ejecución. Operaciones
// Object.keys(names).filter(función de respuesta) · Object.keys(names).
// Sin parámetros explícitos.
// Llamadas posibles → Object.keys(names).filter, Object.keys.
// Retornos con valor → Object.keys(names).filter(id=>id!=='lsc'||state.lsc_enabled!==false).
const availableModes=()=>Object.keys(names).filter(id=>id!=='lsc'||state.lsc_enabled!==false)
// shortcuts — Prepara el recordatorio de las letras disponibles para combinar con V. Operaciones t.slice(2).
// Sin parámetros explícitos.
// Llamadas posibles → ['M Mouse','D Multimedia','T Teclado','L LSC','V Mos…
// Retornos con valor → ['M Mouse','D Multimedia','T Teclado','L LSC','V Mostrar / ocultar','P Pau…
const shortcuts=()=>['M Mouse','D Multimedia','T Teclado','L LSC','V Mostrar / ocultar','P Pausa'].filter(t=>t!=='L LSC'||state.lsc_enabled!==false).map(t=>'<span><kbd>'+t[0]+'</kbd> '+t.slice(2)+'</span>').join(' ')
// home — Construye las tarjetas del menú inicial.
// Sin parámetros explícitos.
// Llamadas posibles → title, availableModes().map((k,i)=>btn('mode:'+k,art(k)+'<s…, availableModes().map,
// availableModes.
// Retornos con valor → title('Configura tus controles','El mouse está activo aquí. En oculto usa …
function home(){
 // Devuelve «title('Configura tus controles','El mouse está activo aquí. En oculto usa V + M ». Operaciones
 // title('Configura tus controles', 'El mouse está activo aquí. En oculto usa…).
 return title('Configura tus controles','El mouse está activo aquí. En oculto usa V + M para apuntar, V + T para escribir y V + D para Multimedia.')+
 // Transforma cada elemento para construir una lista nueva. Operaciones availableModes().map(función de
 // respuesta) · availableModes() · btn('mode:'+k, art(k)+'<span><b>'+names[k]+'</b><small>'…, 'tile') ·
 // art(k).
 '<div class="tiles">'+availableModes().map((k,i)=>btn('mode:'+k,art(k)+'<span><b>'+names[k]+'</b><small>'+help[k]+'</small></span><span class="combo">V + '+('MDTL'[i])+'</span>','tile')).join('')+'</div>'
// Cierra el bloque o la expresión de home.
}
// lsc — Compone el panel de reconocimiento y el espacio donde se ve el texto escrito.
// Sin parámetros explícitos.
// Llamadas posibles → title, btn, icon.
// Retornos con valor → title('Escritura LSC','Con la mano de control, cierra el puño para escribi…
function lsc(){
 // Devuelve «title('Escritura LSC','Con la mano de control, cierra el puño para escribir y ab». Construye el
 // botón con su acción. Operaciones title('Escritura LSC', 'Con la mano de control, cierra el puño p…,
 // btn('typing','Activar escritura'… · btn('typing', 'Activar escritura', 'primary').
 return title('Escritura LSC','Con la mano de control, cierra el puño para escribir y abre la palma para separar palabras.',btn('typing','Activar escritura','primary'))+
 // Construye el botón con su acción. Construye el botón con su acción. Construye el botón con su acción.
 // Operaciones btn('erase', 'Borrar') · btn('copy', 'Copiar') · btn('read', icon('volume')+'Leer', 'primary')
 // · icon('volume').
 '<div class="grid"><div class="panel"><textarea id="editor" aria-label="Texto LSC" placeholder="Activa la escritura para comenzar…" readonly></textarea><div class="between wrap"><small id="count"></small><div class="row">'+btn('erase','Borrar')+btn('copy','Copiar')+btn('read',icon('volume')+'Leer','primary')+'</div></div></div><div class="panel readout"><small>Seña estable</small><strong id="sign">—</strong><p id="gate"></p><small id="static"></small></div></div><p class="notice">Para volver al mouse, deja solo la palma de control abierta 2 s o pulsa Esc. Para repetir una letra, retira la mano que deletrea 1 s.</p>'
// Cierra el bloque o la expresión de lsc.
}
// media — Prepara los controles que corresponden al submodo multimedia.
// Sin parámetros explícitos.
// Llamadas posibles → title, btn, meter, icon, check.
// Devuelve el marcado que se inserta en la vista.
function media(){
 // Devuelve «title('Multimedia','Elige el control que usarás al ocultar la app.','<div class=». Construye el
 // botón con su acción. Operaciones title('Multimedia', 'Elige el control que usarás al ocultar l…, '<div
 // class="mediaModes">'+btn('med… · btn('media:levels', 'Niveles') · btn('media:arrows', 'Flechas') ·
 // btn('media:player', 'Reproductor').
 return title('Multimedia','Elige el control que usarás al ocultar la app.','<div class="mediaModes">'+btn('media:levels','Niveles')+btn('media:arrows','Flechas')+btn('media:player','Reproductor')+'</div>')+
 // Construye el botón con su acción. Genera un icono vectorial. Operaciones meter('brightness') ·
 // btn('media:prev', icon('prev'), '', 'Anterior') · icon('prev') · btn('media:play', icon('play'), 'primary',
 // 'Reproducir / pausar') · icon('play') · btn('media:next', icon('next'), '', 'Siguiente') · icon('next') ·
 // meter('volume') · check('lock_media', 'Mantener la cámara para Multimedia con W…) · btn('lock_options',
 // 'Bloqueo e inicio de sesión').
 '<div class="media">'+meter('brightness')+'<div class="center panel"><div id="zones"></div><p id="guide"></p><div class="row transport">'+btn('media:prev',icon('prev'),'','Anterior')+btn('media:play',icon('play'),'primary','Reproducir / pausar')+btn('media:next',icon('next'),'','Siguiente')+'</div></div>'+meter('volume')+'</div><p class="notice" id="hardware"></p><div class="between wrap lockMedia">'+check('lock_media','Mantener la cámara para Multimedia con Win + L')+btn('lock_options','Bloqueo e inicio de sesión')+'</div><p class="notice">Junta pulgar y meñique de una mano. Mantén un instante y separa para repetir. En oculto, Flechas y Reproductor reservan las manos. V + M recupera el mouse y V + T abre el teclado.</p>'
// Cierra el bloque o la expresión de media.
}
// mouseModes — Construye las opciones de movimiento de cursor de la interfaz.
// Sin parámetros explícitos.
// Llamadas posibles → btn, icon.
// Devuelve el marcado que se inserta en la vista.
function mouseModes(){
 // Devuelve «'<div class="mouseModes" role="group" aria-label="Modo de mouse">'+ btn('backend».
 return '<div class="mouseModes" role="group" aria-label="Modo de mouse">'+
  // Construye el botón con su acción. Genera un icono vectorial. Operaciones btn('backend:normal',
  // icon('mouse')+'Lineal', '', 'Mantén para arrastrar y vuelve al último…) · icon('mouse').
  btn('backend:normal',icon('mouse')+'Lineal','','Mantén para arrastrar y vuelve al último punto')+
  // Construye el botón con su acción. Genera un icono vectorial. Operaciones btn('backend:tablet',
  // icon('tablet')+'Tableta', '', 'Ir al punto de la mano sin hacer clic') · icon('tablet').
  btn('backend:tablet',icon('tablet')+'Tableta','','Ir al punto de la mano sin hacer clic')+
  // Construye el botón con su acción. Genera un icono vectorial. Operaciones btn('backend:ink',
  // icon('pen')+'Dibujo', '', 'Posición absoluta y trazo continuo') · icon('pen').
  btn('backend:ink',icon('pen')+'Dibujo','','Posición absoluta y trazo continuo')+'</div>'
// Cierra el bloque o la expresión de mouseModes.
}
// syncMouseModes — Hace coincidir la selección visual del puntero con las preferencias recibidas.
// Sin parámetros explícitos.
// Llamadas posibles → document.querySelectorAll, el.setAttribute, String, document.querySelector, set.
// No retorna un valor explícito. Al terminar devuelve undefined.
function syncMouseModes(){
 // Asocia «backend» con «state.cfg.mouse_backend».
 const backend=state.cfg.mouse_backend
 // Recorre los elementos en el orden del bucle. Reserva el nombre «el». Operaciones
 // document.querySelectorAll('.mouseModes [data-act]').
 for(const el of document.querySelectorAll('.mouseModes [data-act]')){
  // Actualiza un atributo del elemento. Operaciones el.setAttribute('aria-pressed',
  // String(el.dataset.act==='backend:'+backen…) · String(el.dataset.act==='backend:'+backend).
  el.setAttribute('aria-pressed',String(el.dataset.act==='backend:'+backend))
 // Cierra el bloque o la expresión de syncMouseModes.
 }
 // Asocia «sensitivity» con «document.querySelector('[data-cfg=mouse_sensitivity]')». Busca el primer elemento
 // que coincide con el selector. Operaciones document.querySelector('[data-cfg=mouse_sensitivity]').
 const sensitivity=document.querySelector('[data-cfg=mouse_sensitivity]')
 // Evalúa «sensitivity» antes de entrar en esta rama. Actualiza «sensitivity.disabled» a partir de
 // «backend!=='normal'».
 if(sensitivity)sensitivity.disabled=backend!=='normal'
 // Actualiza el texto del indicador. Operaciones set('backendHint', { normal:'Al volver al área, sigues
 // desde…).
 set('backendHint',{
  // Define el campo «normal».
  normal:'Al volver al área, sigues desde el último punto. Sensibilidad 1 equivale a la escala del marco.',
  // Define el campo «tablet».
  tablet:'Al volver, el cursor salta a la posición de tu mano sin hacer clic.',
  // Define el campo «ink». Escoge la alternativa según «state.cfg.pointer_mode==='palm'».
  ink:state.cfg.pointer_mode==='palm'?'Cierra el puño izquierdo para trazar. Ábrelo para soltar.':'Mantén la pinza izquierda para trazar. Suéltala para terminar.'
 // Busca por nombre la opción del motor activo.
 }[backend])
// Cierra el bloque o la expresión de syncMouseModes.
}
// mouse — Crea el área de calibración, las opciones del ratón y los contadores.
// Sin parámetros explícitos.
// Llamadas posibles → ['left','right'].map((k,i)=>'<section class="meterCl…, ['left','right'].map, check,
// range, btn, title, icon, mouseModes.
// Retornos con valor → title('Mouse','El punto amarillo indica dónde apuntas. Arrastra el marco p…
function mouse(){
 // Asocia «meters» con «['left','right'].map((k,i)=>'<section class="meterClick '+k+'"><div class="betwe».
 // Transforma cada elemento para construir una lista nueva. Operaciones ['left','right'].map(función de
 // respuesta).
 const meters=['left','right'].map((k,i)=>'<section class="meterClick '+k+'"><div class="between"><b>'+(i?'Derecha':'Izquierda')+'</b><strong id="count-'+k+'">0</strong></div><span id="shape-'+k+'"></span></section>').join('')
 // Asocia «diagnostics» con «'<div class="clickTest" id="clickTest" hidden><b id="clickState"></b>'+meters+
 // '».
 const diagnostics='<div class="clickTest" id="clickTest" hidden><b id="clickState"></b>'+meters+
  // Operaciones check('swap_hands', 'Invertir manos de la cámara').
  '<div id="eventLog" role="status"></div>'+check('swap_hands','Invertir manos de la cámara')+'</div>'
 // Asocia «controls» con «'<div class="stack" id="mouseSettings">'+ range('mouse_area','Área útil',.35,.9,».
 const controls='<div class="stack" id="mouseSettings">'+
  // Operaciones range('mouse_area', 'Área útil', .35, .9, .01) · range('mouse_sensitivity', 'Sensibilidad',
  // .5, 2.5, .05) · range('mouse_smoothing', 'Suavizado', 0, .95, .05) · range('fps', 'FPS objetivo', 15, 90,
  // 5) · btn('center', 'Centrar área').
  range('mouse_area','Área útil',.35,.9,.01)+range('mouse_sensitivity','Sensibilidad',.5,2.5,.05)+range('mouse_smoothing','Suavizado',0,.95,.05)+range('fps','FPS objetivo',15,90,5)+btn('center','Centrar área')+'</div>'
 // Devuelve «title('Mouse','El punto amarillo indica dónde apuntas. Arrastra el marco para aj». Construye el
 // botón con su acción. Operaciones title('Mouse', 'El punto amarillo indica dónde apuntas. …,
 // btn('test_mouse','Ver clics','primary')) · btn('test_mouse', 'Ver clics', 'primary').
 return title('Mouse','El punto amarillo indica dónde apuntas. Arrastra el marco para ajustar el área.',btn('test_mouse','Ver clics','primary'))+
 // Genera un icono vectorial. Operaciones icon('mouse') · mouseModes().
 '<div class="grid"><div class="stack"><div class="camera" id="cam"><img id="cameraPreview" alt="Vista local de las manos" hidden><div id="rect"><button id="grip" aria-label="Redimensionar"></button></div><i id="finger" hidden></i></div><small id="mouseGuide"></small></div><div class="panel mousePanel"><div class="between"><h2>Cursor</h2><div class="screen">'+icon('mouse')+'</div></div>'+mouseModes()+'<small id="backendHint"></small>'+controls+diagnostics+'</div></div><p class="notice" id="mouseInfo"></p>'
// Cierra el bloque o la expresión de mouse.
}
// updateMouse — Proyecta los datos del motor sobre el área visible y actualiza los indicadores de clic.
// Parámetros → s → estado observado por la interfaz. controlLeft → indica qué lado controla las órdenes.
// poseName → función que traduce la postura para mostrarla.
// Llamadas posibles → $, preview.getAttribute, preview.removeAttribute, document.querySelector, set,
// $('clickTest').querySelector, ['left','top'].every, String, poseName,
// $('count-'+k).closest('section').classList.toggle, $('count-'+k).closest.
// No retorna un valor explícito. Al terminar devuelve undefined.
function updateMouse(s,controlLeft,poseName){
 // Asocia «test» con «!!state.click_panel».
 const test=!!state.click_panel
 // Asocia «preview» con «$('cameraPreview')». Operaciones $('cameraPreview').
 const preview=$('cameraPreview')
 // Asocia «show» con «test&&!!s.preview».
 const show=test&&!!s.preview
 // Actualiza «preview.hidden» a partir de «!show».
 preview.hidden=!show
 // Evalúa «show&&preview.getAttribute('src')!==s.preview» antes de entrar en esta rama. Actualiza
 // «preview.src» a partir de «s.preview». Operaciones preview.getAttribute('src').
 if(show&&preview.getAttribute('src')!==s.preview)preview.src=s.preview
 // Evalúa «!show» antes de entrar en esta rama. Operaciones preview.removeAttribute('src').
 if(!show)preview.removeAttribute('src')
 // Actualiza «$('mouseSettings').hidden» a partir de «test». Operaciones $('mouseSettings').
 $('mouseSettings').hidden=test
 // Actualiza «$('clickTest').hidden» a partir de «!test». Operaciones $('clickTest').
 $('clickTest').hidden=!test
 // Actualiza «document.querySelector('[data-act=test_mouse]').textContent» a partir de «state.testing?'Activar
 // control real':test?'Ocultar clics':'Ver clics'». Busca el primer elemento que coincide con el selector.
 // Escoge la alternativa según «state.testing». Operaciones document.querySelector('[data-act=test_mouse]').
 document.querySelector('[data-act=test_mouse]').textContent=state.testing?'Activar control real':test?'Ocultar clics':'Ver clics'
 // Actualiza el texto del indicador. Escoge la alternativa según «state.testing». Escoge la alternativa según
 // «state.paused». Operaciones set('clickState', state.testing?'Simulación · sin acciones …).
 set('clickState',state.testing?'Simulación · sin acciones en Windows':state.paused?'En pausa':s.camera==='on'?'Clics reales en Windows':'Cámara inactiva')
 // Asocia «counts» con «s.clicks||{left:0,right:0}». Define el campo «left». Define el campo «right».
 const counts=s.clicks||{left:0,right:0}
 // Asocia «last» con «counts.last==='right'?'derecho':'izquierdo'». Escoge la alternativa según
 // «counts.last==='right'».
 const last=counts.last==='right'?'derecho':'izquierdo'
 // Asocia «left» con «controlLeft?s.control:s.main_pose». Escoge la alternativa según «controlLeft». Asocia
 // «right» con «controlLeft?s.main_pose:s.control».
 const left=controlLeft?s.control:s.main_pose, right=controlLeft?s.main_pose:s.control
 // Asocia «p» con «s.point». Asocia «cfg» con «state.cfg».
 const p=s.point, cfg=state.cfg
 // Asocia «checkBox» con «$('clickTest').querySelector('input')». Busca el primer elemento que coincide con el
 // selector. Operaciones $('clickTest').querySelector('input') · $('clickTest').
 const checkBox=$('clickTest').querySelector('input')
 // Actualiza «checkBox.checked» a partir de «!!cfg.swap_hands».
 checkBox.checked=!!cfg.swap_hands
 // Asocia «rect» con «$('rect').style». Operaciones $('rect').
 const rect=$('rect').style
 // Asocia «inside» con «p&&['left','top'].every((key,i)=>{ const start=parseFloat(rect[key]),length=pars».
 // Operaciones ['left','top'].every(función de respuesta).
 const inside=p&&['left','top'].every((key,i)=>{
   // Asocia «start» con «parseFloat(rect[key])». Asocia «length» con «parseFloat(rect[i?'height':'width'])».
   // Operaciones parseFloat(rect[key]) · parseFloat(rect[i?'height':'width']).
   const start=parseFloat(rect[key]),length=parseFloat(rect[i?'height':'width'])
   // Devuelve «p[i]*100>=start&&p[i]*100<=start+length».
   return p[i]*100>=start&&p[i]*100<=start+length
 // Cierra el bloque o la expresión de updateMouse.
 })
 // Asocia «lastLabel» con «s.pressed?'Botón '+(s.pressed==='left'?'izquierdo':'derecho')+' presionado':coun».
 // Escoge la alternativa según «s.pressed». Escoge la alternativa según «s.pressed==='left'».
 const lastLabel=s.pressed?'Botón '+(s.pressed==='left'?'izquierdo':'derecho')+' presionado':counts.last?'Último clic '+last:'Sin clics'
 // Recorre los elementos en el orden del bucle. Reserva el nombre «k».
 for(const k of ['left','right']){
  // Actualiza el texto del indicador. Operaciones set('count-'+k, String(counts[k])) · String(counts[k]).
  set('count-'+k,String(counts[k]))
  // Actualiza el texto del indicador. Escoge la alternativa según «s.pressed===k». Operaciones set('shape-'+k,
  // s.pressed===k?'Presionado':poseName(k==='…) · poseName(k==='left'?left:right).
  set('shape-'+k,s.pressed===k?'Presionado':poseName(k==='left'?left:right))
  // Activa o desactiva la clase de estilo. Operaciones
  // $('count-'+k).closest('section').classList.toggle('pressed', s.pressed===k) ·
  // $('count-'+k).closest('section') · $('count-'+k).
  $('count-'+k).closest('section').classList.toggle('pressed',s.pressed===k)
  // Activa o desactiva la clase de estilo. Operaciones
  // $('count-'+k).closest('section').classList.toggle('last', counts.last===k) ·
  // $('count-'+k).closest('section') · $('count-'+k).
  $('count-'+k).closest('section').classList.toggle('last',counts.last===k)
 // Cierra el bloque o la expresión de updateMouse.
 }
 // Actualiza el texto del indicador. Escoge la alternativa según «state.paused». Escoge la alternativa según
 // «s.camera!=='on'». Operaciones set('eventLog', state.paused?'En pausa':s.camera!=='on'?'…).
 set('eventLog',state.paused?'En pausa':s.camera!=='on'?'Cámara inactiva':!p?'Muestra la mano que apunta':!inside?'Punto amarillo fuera del marco':lastLabel)
 // Evalúa «test» antes de entrar en esta rama. Actualiza el texto del indicador. Escoge la alternativa según
 // «cfg.pointer_mode==='palm'». Operaciones set('mouseGuide', cfg.pointer_mode==='palm'?'Muestra solo l…).
 if(test)set('mouseGuide',cfg.pointer_mode==='palm'?'Muestra solo la izquierda para verificar la etiqueta. Luego abre ambas manos y cierra un puño a la vez.':'Prueba las pinzas seleccionadas en Ajustes.')
 // Actualiza el texto del indicador. Escoge la alternativa según «test». Escoge la alternativa según
 // «state.testing». Operaciones set('mouseInfo', test?(state.testing?'Simulación activada …).
 set('mouseInfo',test?(state.testing?'Simulación activada desde Celular. Pulsa Activar control real para enviar clics a Windows.':'Los contadores registran las acciones enviadas a Windows.'):
  // Define el campo «normal». Define el campo «tablet». Define el campo «ink».
  lastLabel+' · Izquierdos '+counts.left+' · Derechos '+counts.right+'  ·  '+({normal:'Lineal · última posición',tablet:'Tableta · posición absoluta',ink:'Dibujo · trazo continuo'}[cfg.mouse_backend]))
// Cierra el bloque o la expresión de updateMouse.
}
// livePanel — Construye los paneles de cámara y diagnóstico para inspeccionar qué reconoce el motor.
// Sin parámetros explícitos.
// Llamadas posibles → availableModes().map((id,i)=> btn('mode:'+id,icon(['…, availableModes().map,
// availableModes, mouseModes, btn, icon.
// Devuelve el marcado que se inserta en la vista.
function livePanel(){
 // Asocia «items» con «availableModes().map((id,i)=> btn('mode:'+id,icon(['mouse','volume','keyboard','».
 // Transforma cada elemento para construir una lista nueva. Operaciones availableModes().map(función de
 // respuesta) · availableModes().
 const items=availableModes().map((id,i)=>
  // Construye el botón con su acción. Genera un icono vectorial. Operaciones btn('mode:'+id,
  // icon(['mouse','volume','keyboard','hand']…, 'liveChoice') · icon(['mouse','volume','keyboard','hand'][i]).
  btn('mode:'+id,icon(['mouse','volume','keyboard','hand'][i])+'<span>'+names[id]+'</span><kbd>V + '+('MDTL'[i])+'</kbd>','liveChoice')
 // Une los fragmentos de la vista en una sola cadena.
 ).join('')
 // Devuelve «'<section id="livePanel" aria-label="Cámara en vivo" hidden>'+ '<div class="live».
 return '<section id="livePanel" aria-label="Cámara en vivo" hidden>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="liveLeft"><div id="liveFrame"><img id="liveVideo" alt="Cámara con los nodos y el lado de cada mano" hidden>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<span id="liveWaiting"></span><div id="liveArea" hidden></div><i id="livePoint" hidden></i>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div id="liveThirds" hidden><span>←</span><span>Centro</span><span>→</span></div><div id="liveBadge"></div></div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="liveHands"><span id="liveLeft"></span><span id="liveRight"></span></div></div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="liveSide"><div class="between"><h2>Modo activo</h2><span id="liveMode"></span></div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="liveChoices">'+items+'</div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="liveSignal"><div class="between"><strong id="liveGesture"></strong><span id="livePct"></span></div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<progress id="liveProgress" max="100" value="0" aria-label="Confirmación de gesto"></progress>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<small id="liveLast"></small></div>'+
  // Escoge la alternativa según «mode==='mouse'». Operaciones mouseModes().
  (mode==='mouse'?mouseModes():'')+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div id="liveReadout"><b id="liveAction"></b><span id="liveDetail"></span>'+
  // Construye el botón con su acción. Genera un icono vectorial. Construye el botón con su acción. Operaciones
  // btn('media:prev', icon('prev'), '', 'Anterior') · icon('prev') · btn('media:play', icon('play'), '',
  // 'Reproducir o pausar') · icon('play') · btn('media:next', icon('next'), '', 'Siguiente') · icon('next') ·
  // btn('media:toggle', 'Flechas').
  '<div class="row" id="liveTransport" hidden>'+btn('media:prev',icon('prev'),'','Anterior')+btn('media:play',icon('play'),'','Reproducir o pausar')+btn('media:next',icon('next'),'','Siguiente')+btn('media:toggle','Flechas')+'</div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<button type="button" data-act="liveTyping" class="primary" hidden></button></div></div></section>'
// Cierra el bloque o la expresión de livePanel.
}
// shortcutSummary — Resume el último atajo para distinguir el reconocimiento de la ejecución.
// Parámetros → last → último atajo detectado.
// Llamadas posibles → last.key.toUpperCase.
// Retornos con valor → 'Sin atajos confirmados' o 'Último atajo · V + '+last.key.toUpperCase()+' → '+name.
function shortcutSummary(last){
 // Evalúa «!last» antes de entrar en esta rama. Devuelve «'Sin atajos confirmados'».
 if(!last)return 'Sin atajos confirmados'
 // Asocia «name» con «last.key==='v'?(last.hidden?'Ocultar':'Mostrar'):last.key==='p'?(last.paused?'Pa».
 // Escoge la alternativa según «last.key==='v'». Escoge la alternativa según «last.hidden».
 const name=last.key==='v'?(last.hidden?'Ocultar':'Mostrar'):last.key==='p'?(last.paused?'Pausa':'Reanudar'):
  // Escoge la alternativa según «last.key==='l'&&last.typing».
  last.key==='l'&&last.typing?'Escritura LSC':names[last.mode]||'Menú'
 // Devuelve «'Último atajo · V + '+last.key.toUpperCase()+' → '+name». Operaciones last.key.toUpperCase().
 return 'Último atajo · V + '+last.key.toUpperCase()+' → '+name
// Cierra el bloque o la expresión de shortcutSummary.
}
// updateMonitor — Refleja postura, confianza disponible y última acción en el monitor de cámara.
// Parámetros → s → estado observado por la interfaz. left → indica si se representa la mano izquierda.
// poseName → función que traduce la postura para mostrarla.
// Llamadas posibles → document.querySelector, toggle.setAttribute, String, set, $, $('app').classList.toggle,
// img.removeAttribute, img.getAttribute, document.querySelectorAll('.liveChoice').forEach,
// document.querySelectorAll, poseName, $('liveThirds').querySelectorAll('span').forEach,
// $('liveThirds').querySelectorAll, positionArea, Object.assign, (key||'…').toUpperCase, pinchText,
// shortcutSummary, pctText, (s.ctrl?'—':s.letter||'—').toUpperCase, writing.slice,
// (s.static||'—').toUpperCase, sample.slice.
// No retorna un valor explícito. Al terminar devuelve undefined.
function updateMonitor(s,left,poseName){
 // Asocia «show» con «!!state.monitor». Asocia «toggle» con «document.querySelector('[data-act=monitor]')».
 // Busca el primer elemento que coincide con el selector. Operaciones
 // document.querySelector('[data-act=monitor]').
 const show=!!state.monitor, toggle=document.querySelector('[data-act=monitor]')
 // Actualiza «toggle.disabled» a partir de «!!state.click_panel||s.camera==='stopping'».
 toggle.disabled=!!state.click_panel||s.camera==='stopping'
 // Actualiza «toggle.title» a partir de «state.click_panel?'Cierra el panel de clics para ver la cámara':''».
 // Escoge la alternativa según «state.click_panel».
 toggle.title=state.click_panel?'Cierra el panel de clics para ver la cámara':''
 // Actualiza un atributo del elemento. Operaciones toggle.setAttribute('aria-pressed', String(show)) ·
 // String(show).
 toggle.setAttribute('aria-pressed',String(show))
 // Actualiza el texto del indicador. Escoge la alternativa según «show». Operaciones set('monitorText',
 // show?'Cerrar vista':'Ver cámara').
 set('monitorText',show?'Cerrar vista':'Ver cámara')
 // Actualiza «$('livePanel').hidden» a partir de «!show». Operaciones $('livePanel').
 $('livePanel').hidden=!show
 // Actualiza «document.querySelector('main').hidden» a partir de «show&&mode!=='keyboard'». Busca el primer
 // elemento que coincide con el selector. Operaciones document.querySelector('main').
 document.querySelector('main').hidden=show&&mode!=='keyboard'
 // Activa o desactiva la clase de estilo. Operaciones $('app').classList.toggle('monitoring', show) ·
 // $('app').
 $('app').classList.toggle('monitoring',show)
 // Asocia «img» con «$('liveVideo')». Operaciones $('liveVideo').
 const img=$('liveVideo')
 // Asocia «visible» con «show&&s.camera==='on'&&!!s.preview».
 const visible=show&&s.camera==='on'&&!!s.preview
 // Actualiza «img.hidden» a partir de «!visible».
 img.hidden=!visible
 // Evalúa «!visible» antes de entrar en esta rama. Operaciones img.removeAttribute('src').
 if(!visible)img.removeAttribute('src')
 // Evalúa «!show» antes de entrar en esta rama. Termina la función en este punto.
 if(!show)return
 // Evalúa «visible&&img.getAttribute('src')!==s.preview» antes de entrar en esta rama. Actualiza «img.src» a
 // partir de «s.preview». Operaciones img.getAttribute('src').
 if(visible&&img.getAttribute('src')!==s.preview)img.src=s.preview
 // Actualiza el texto del indicador. Escoge la alternativa según «visible». Define el campo «error».
 // Operaciones set('liveWaiting', visible?'':s.detail||({error:'No se pudo …).
 set('liveWaiting',visible?'':s.detail||({error:'No se pudo iniciar la cámara',off:'Cámara apagada',stopping:'Cerrando cámara…'}[s.camera]||'Conectando cámara…'))
 // Asocia «active» con «names[mode]||'Menú'». Asocia «paused» con «state.paused».
 const active=names[mode]||'Menú',paused=state.paused
 // Actualiza el texto del indicador. Operaciones set('liveMode', active).
 set('liveMode',active)
 // Actualiza el texto del indicador. Escoge la alternativa según «paused». Escoge la alternativa según
 // «s.camera==='on'». Operaciones set('liveBadge', paused?'En pausa':s.camera==='on'?'Contro…).
 set('liveBadge',paused?'En pausa':s.camera==='on'?'Control activo · '+s.fps+' FPS':'Sin señal')
 // Aplica la función a cada entrada. Actualiza un atributo del elemento. Operaciones
 // document.querySelectorAll('.liveChoice').forEach(función de respuesta) ·
 // document.querySelectorAll('.liveChoice') · b.setAttribute('aria-pressed',
 // String(b.dataset.act==='mode:'+mode)) · String(b.dataset.act==='mode:'+mode).
 document.querySelectorAll('.liveChoice').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.act==='mode:'+mode)))
 // Actualiza el texto del indicador. Escoge la alternativa según «left». Operaciones set('liveLeft',
 // 'Izquierda · '+poseName(left?s.control:s.…) · poseName(left?s.control:s.main_pose).
 set('liveLeft','Izquierda · '+poseName(left?s.control:s.main_pose))
 // Actualiza el texto del indicador. Escoge la alternativa según «left». Operaciones set('liveRight', 'Derecha
 // · '+poseName(left?s.main_pose:s.…) · poseName(left?s.main_pose:s.control).
 set('liveRight','Derecha · '+poseName(left?s.main_pose:s.control))
 // Asocia «writingNow» con «mode==='lsc'&&state.typing&&!paused».
 const writingNow=mode==='lsc'&&state.typing&&!paused
 // Asocia «thirds» con «mode==='multimedia'».
 const thirds=mode==='multimedia'
 // Actualiza «$('liveThirds').hidden» a partir de «!visible||!thirds». Operaciones $('liveThirds').
 $('liveThirds').hidden=!visible||!thirds
 // Actualiza «$('liveThirds').dataset.nav» a partir de
 // «s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')». Escoge la alternativa
 // según «s.side==='brightness'». Operaciones $('liveThirds').
 $('liveThirds').dataset.nav=s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')
 // Asocia «labels» con «s.sub==='player'&&!s.app_chord?['ANTERIOR','CENTRO','SIGUIENTE']:s.sub==='arrows».
 // Escoge la alternativa según «s.sub==='player'&&!s.app_chord». Escoge la alternativa según
 // «s.sub==='arrows'||s.app_chord».
 const labels=s.sub==='player'&&!s.app_chord?['ANTERIOR','CENTRO','SIGUIENTE']:s.sub==='arrows'||s.app_chord?['← IZQ','CENTRO','DER →']:['BRILLO','CENTRO','VOLUMEN']
 // Aplica la función a cada entrada. Operaciones $('liveThirds').querySelectorAll('span').forEach(función de
 // respuesta) · $('liveThirds').querySelectorAll('span') · $('liveThirds').
 $('liveThirds').querySelectorAll('span').forEach((el,i)=>el.textContent=labels[i])
 // Asocia «point» con «visible&&!paused&&!s.ctrl&&!writingNow&&!thirds».
 const point=visible&&!paused&&!s.ctrl&&!writingNow&&!thirds
 // Actualiza «$('liveArea').hidden» a partir de «!point». Operaciones $('liveArea').
 $('liveArea').hidden=!point
 // Actualiza «$('livePoint').hidden» a partir de «!point||!s.point». Operaciones $('livePoint').
 $('livePoint').hidden=!point||!s.point
 // Asocia «[w,h]» con «s.size||[640,480]».
 const [w,h]=s.size||[640,480]
 // Actualiza «$('liveFrame').style.aspectRatio» a partir de «w+'/'+h». Operaciones $('liveFrame').
 $('liveFrame').style.aspectRatio=w+'/'+h
 // Evalúa «point» antes de entrar en esta rama.
 if(point){
  // Operaciones positionArea($('liveArea')) · $('liveArea').
  positionArea($('liveArea'))
  // Evalúa «s.point» antes de entrar en esta rama. Operaciones Object.assign($('livePoint').style,
  // {left:s.point[0]*100+'%',top:s.point[1]*1…) · $('livePoint').
  if(s.point)Object.assign($('livePoint').style,{left:s.point[0]*100+'%',top:s.point[1]*100+'%'})
 // Cierra el bloque o la expresión de updateMonitor.
 }
 // Asocia «key» con «(s.accepted&&state.last_shortcut?.key)||s.letter||s.candidate».
 const key=(s.accepted&&state.last_shortcut?.key)||s.letter||s.candidate
 // Asocia «available» con «s.camera==='on'».
 const available=s.camera==='on'
 // Asocia «pinch» con «thirds&&available&&!paused&&!s.ctrl?s.pinch:null». Escoge la alternativa según
 // «thirds&&available&&!paused&&!s.ctrl».
 const pinch=thirds&&available&&!paused&&!s.ctrl?s.pinch:null
 // Asocia «pct» con «pinch?pinch.progress:s.ctrl?(s.accepted?100:s.progress||0):s.exit_progress||0». Escoge la
 // alternativa según «pinch». Escoge la alternativa según «s.ctrl».
 const pct=pinch?pinch.progress:s.ctrl?(s.accepted?100:s.progress||0):s.exit_progress||0
 // Actualiza el texto del indicador. Escoge la alternativa según «!available». Escoge la alternativa según
 // «s.ctrl». Operaciones set('liveGesture', !available?'Esperando cámara':s.ctrl?'V +…) ·
 // (key||'…').toUpperCase().
 set('liveGesture',!available?'Esperando cámara':s.ctrl?'V + '+(key||'…').toUpperCase()+(s.accepted?' · Confirmado':''):
  // Escoge la alternativa según «writingNow». Escoge la alternativa según «s.exit_progress!=null». Escoge la
  // alternativa según «pinch». Operaciones pinchText(pinch).
  writingNow?(s.exit_progress!=null?'Volver al mouse':'Escritura LSC'):pinch?pinchText(pinch):thirds?'Pulgar y meñique · cambia de modo':'Haz la V con la '+(left?'izquierda':'derecha'))
 // Actualiza el texto del indicador. Escoge la alternativa según «pinch||s.ctrl||s.exit_progress!=null».
 // Operaciones set('livePct', pinch||s.ctrl||s.exit_progress!=null?pct+…).
 set('livePct',pinch||s.ctrl||s.exit_progress!=null?pct+'%':'')
 // Actualiza «$('liveProgress').value» a partir de «pct». Operaciones $('liveProgress').
 $('liveProgress').value=pct
 // Actualiza el texto del indicador. Operaciones set('liveLast', shortcutSummary(state.last_shortcut)) ·
 // shortcutSummary(state.last_shortcut).
 set('liveLast',shortcutSummary(state.last_shortcut))
 // Asocia «actions» con «{arrow_left:'Flecha ←',arrow_right:'Flecha →',tab_left:'Pestaña anterior',tab_ri».
 // Define el campo «arrow_left». Define el campo «arrow_right».
 const actions={arrow_left:'Flecha ←',arrow_right:'Flecha →',tab_left:'Pestaña anterior',tab_right:'Pestaña siguiente',app_left:'Alt + Mayús + Tab',app_right:'Alt + Tab',left:'Clic izquierdo',right:'Clic derecho',drag:'Arrastre',release:'Soltar',scrollUp:'Desplazar arriba',scrollDown:'Desplazar abajo',next:'Siguiente pista',prev:'Pista anterior',volume:'Volumen',brightness:'Brillo'}
 // Asocia «clicks» con «s.clicks||{left:0,right:0}». Define el campo «left». Define el campo «right».
 const clicks=s.clicks||{left:0,right:0}
 // Asocia «action» con «s.pressed?(s.pressed==='left'?'Izquierdo presionado':'Derecho presionado'):actio».
 // Escoge la alternativa según «s.pressed». Escoge la alternativa según «s.pressed==='left'».
 let action=s.pressed?(s.pressed==='left'?'Izquierdo presionado':'Derecho presionado'):actions[s.action]||'Cursor',detail='Clics · '+clicks.left+' izquierdos · '+clicks.right+' derechos'
 // Asocia «typing» con «document.querySelector('[data-act=liveTyping]')». Busca el primer elemento que
 // coincide con el selector. Operaciones document.querySelector('[data-act=liveTyping]').
 const typing=document.querySelector('[data-act=liveTyping]')
 // Actualiza «typing.hidden» a partir de «mode!=='lsc'||paused».
 typing.hidden=mode!=='lsc'||paused
 // Actualiza «typing.disabled» a partir de «!available».
 typing.disabled=!available
 // Actualiza «typing.textContent» a partir de «writingNow?'Detener escritura':'Activar escritura'». Escoge la
 // alternativa según «writingNow».
 typing.textContent=writingNow?'Detener escritura':'Activar escritura'
 // Actualiza «$('liveTransport').hidden» a partir de «mode!=='multimedia'||paused». Operaciones
 // $('liveTransport').
 $('liveTransport').hidden=mode!=='multimedia'||paused
 // Evalúa «mode==='multimedia'» antes de entrar en esta rama.
 if(mode==='multimedia'){
  // pctText — Distingue un nivel desconocido de un nivel medido en cero.
  // Parámetros → k → clave del control o de la opción.
  // Retornos con valor → state.levels[k]==null?'—':state.levels[k]+'%'.
  const pctText=k=>state.levels[k]==null?'—':state.levels[k]+'%'
  // Actualiza «action» a partir de
  // «transportLabel[s.nav]||actions[s.nav]||actions[s.side]||(s.app_chord?'Cambiar pr». Escoge la alternativa
  // según «s.app_chord». Escoge la alternativa según «s.sub==='arrows'».
  action=transportLabel[s.nav]||actions[s.nav]||actions[s.side]||(s.app_chord?'Cambiar programa':s.sub==='arrows'?'Flechas':s.sub==='player'?'Reproductor':'Niveles')
  // Actualiza «detail» a partir de «s.sub==='player'?'Izquierda · pista / Derecha · 10
  // s':s.sub==='arrows'?'Izquierd». Escoge la alternativa según «s.sub==='player'». Escoge la alternativa
  // según «s.sub==='arrows'». Operaciones pctText('brightness') · pctText('volume').
  detail=s.sub==='player'?'Izquierda · pista / Derecha · 10 s':s.sub==='arrows'?'Izquierda · flecha / Derecha · pestaña':'Brillo '+pctText('brightness')+' · Volumen '+pctText('volume')
  // Actualiza «$('liveTransport').lastElementChild.textContent» a partir de
  // «s.sub==='arrows'?'Reproductor':s.sub==='player'?'Niveles':'Flechas'». Escoge la alternativa según
  // «s.sub==='arrows'». Operaciones $('liveTransport').
  $('liveTransport').lastElementChild.textContent=s.sub==='arrows'?'Reproductor':s.sub==='player'?'Niveles':'Flechas'
 // Evalúa «mode==='lsc'» antes de entrar en esta rama.
 }else if(mode==='lsc'){
  // Actualiza «action» a partir de «'Seña · '+(s.ctrl?'—':s.letter||'—').toUpperCase()+' ·
  // '+(s.frames||0)+'/6'». Escoge la alternativa según «s.ctrl». Operaciones
  // (s.ctrl?'—':s.letter||'—').toUpperCase().
  action='Seña · '+(s.ctrl?'—':s.letter||'—').toUpperCase()+'   ·   '+(s.frames||0)+'/6'
  // Actualiza «detail» a partir de
  // «writingNow?(s.exit_progress!=null?$('gate').textContent:writing.slice(-50)||$('g». Escoge la alternativa
  // según «writingNow». Escoge la alternativa según «s.exit_progress!=null». Operaciones $('gate') ·
  // writing.slice(-50) · (s.static||'—').toUpperCase().
  detail=writingNow?(s.exit_progress!=null?$('gate').textContent:writing.slice(-50)||$('gate').textContent):'Vista previa · '+(s.static||'—').toUpperCase()
 // Evalúa «mode==='keyboard'» antes de entrar en esta rama.
 }else if(mode==='keyboard'){
  // Actualiza «action» a partir de «actions[s.action]||'Teclado activo'».
  action=actions[s.action]||'Teclado activo'
  // Actualiza «detail» a partir de «sample.slice(-45)||'Usa el teclado de abajo'». Operaciones
  // sample.slice(-45).
  detail=sample.slice(-45)||'Usa el teclado de abajo'
 // Evalúa «mode==='home'» antes de entrar en esta rama.
 }else if(mode==='home'){
  // Actualiza «action» a partir de «'Control del menú'».
  action='Control del menú'
  // Actualiza «detail» a partir de «'V + V oculta la app · V + P pausa'».
  detail='V + V oculta la app · V + P pausa'
 // Cierra el bloque o la expresión de updateMonitor.
 }
 // Evalúa «paused» antes de entrar en esta rama. Actualiza «action» a partir de «'Acciones en pausa'».
 // Actualiza «detail» a partir de «'V + P para reanudar'».
 if(paused){action='Acciones en pausa';detail='V + P para reanudar'}
 // Evalúa «s.ctrl» antes de entrar en esta rama. Actualiza «action» a partir de «s.accepted?'Suelta la
 // V':s.letter?'Mantén el gesto':'Muestra una letra con la ot». Escoge la alternativa según «s.accepted».
 if(s.ctrl){action=s.accepted?'Suelta la V':s.letter?'Mantén el gesto':'Muestra una letra con la otra mano';detail='V + V oculta la app · V + P pausa'}
 // Actualiza el texto del indicador. Escoge la alternativa según «available». Operaciones set('liveAction',
 // available?action:'Cámara').
 set('liveAction',available?action:'Cámara')
 // Actualiza el texto del indicador. Escoge la alternativa según «!available». Operaciones set('liveDetail',
 // s.detail||(!available?'Inicia la cámara p…).
 set('liveDetail',s.detail||(!available?'Inicia la cámara para ver las manos':detail))
// Cierra el bloque o la expresión de updateMonitor.
}

// shell — Arma la estructura común de la ventana y los accesos a los paneles.
// Sin parámetros explícitos.
// Llamadas posibles → brandMark, btn, icon, livePanel, {home,mouse,multimedia:media,keyboard,lsc}[mode].
// Devuelve el marcado que se inserta en la vista.
function shell(){
 // Devuelve «'<header><div class="row brand">'+(mode==='home'?brandMark()+'<div>Visual <span>». Escoge la
 // alternativa según «mode==='home'». Operaciones brandMark() · btn('mode:home', icon('back')+'Volver',
 // 'plain') · icon('back') · btn('guide', icon('book')+'<span>Guía</span>', 'helpBtn', 'Cómo se usa') ·
 // icon('book') · btn('monitor', icon('eye')+'<span id="monitorText">Ver c…) · icon('eye') · btn('camera',
 // icon('camera')+'Iniciar cámara', 'primary') · icon('camera') · btn('settings', icon('settings'), 'icon',
 // 'Ajustes') · icon('settings') · btn('hide', icon('hide')+'<span>Modo oculto</span>', 'hideBtn', 'Modo
 // oculto · V + V') · icon('hide') · livePanel() · {home,mouse,multimedia:media,keyboard,lsc}[mode]().
 return '<header><div class="row brand">'+(mode==='home'?brandMark()+'<div>Visual <span>Control</span></div>':btn('mode:home',icon('back')+'Volver','plain'))+'</div><div class="row"><span id="status" class="status topstatus"></span>'+btn('guide',icon('book')+'<span>Guía</span>','helpBtn','Cómo se usa')+btn('monitor',icon('eye')+'<span id="monitorText">Ver cámara</span>')+btn('camera',icon('camera')+'Iniciar cámara','primary')+btn('settings',icon('settings'),'icon','Ajustes')+btn('hide',icon('hide')+'<span>Modo oculto</span>','hideBtn','Modo oculto · V + V')+'</div></header><section aria-live="polite" id="updateBanner" hidden></section>'+livePanel()+'<main>'+({home,mouse,multimedia:media,keyboard,lsc}[mode])()+
 // Construye el botón con su acción. Construye el botón con su acción. Construye el botón con su acción.
 // Operaciones btn('phone', 'Celular') · btn('commands', 'V · Atajos', 'plain') · btn('stl',
 // icon('cube')+'STL', 'plain') · icon('cube') · btn('report', icon('report')+'Comunidad', 'plain') ·
 // icon('report') · btn('pause', 'Pausar').
 '<div class="handstate" id="hands" hidden><span id="controlhand"></span><span id="primaryhand"></span></div><p id="detail" class="notice"></p></main><footer><div class="row">'+btn('phone','Celular')+btn('commands','V · Atajos','plain')+btn('stl',icon('cube')+'STL','plain')+btn('report',icon('report')+'Comunidad','plain')+'</div><div class="row"><small class="sub" id="recovery">Ctrl + Alt + V · Mostrar</small>'+btn('pause','Pausar')+'</div></footer><dialog id="modal"></dialog><div id="message" hidden></div><div id="ctrl" hidden></div>'
// Cierra el bloque o la expresión de shell.
}
// render — Escoge el contenido según el papel de la ventana y el modo seleccionado.
// Sin parámetros explícitos.
// Llamadas posibles → $, pairing.close, shell, $('modal').replaceWith, pairing.showModal, $('sample').focus,
// count, renderKeyboard, renderNavigation, renderShortcuts, meter.
// No retorna un valor explícito. Al terminar devuelve undefined.
function render(){
 // Evalúa «role==='main'» antes de entrar en esta rama.
 if(role==='main'){
  // Asocia «pairing» con «$('pairInfo')&&$('modal').open?$('modal'):null». Escoge la alternativa según
  // «$('pairInfo')&&$('modal').open». Operaciones $('pairInfo') · $('modal').
  const pairing=$('pairInfo')&&$('modal').open?$('modal'):null
  // Evalúa «pairing» antes de entrar en esta rama. Cierra la vista o diálogo. Operaciones pairing.close().
  if(pairing)pairing.close()
  // Actualiza «$('app').innerHTML» a partir de «shell()». Operaciones $('app') · shell().
  $('app').innerHTML=shell()
  // Evalúa «pairing» antes de entrar en esta rama. Operaciones $('modal').replaceWith(pairing) · $('modal') ·
  // pairing.showModal().
  if(pairing){$('modal').replaceWith(pairing);pairing.showModal()}
  // Evalúa «mode==='keyboard'» antes de entrar en esta rama. Actualiza «$('sample').value» a partir de
  // «sample». Operaciones $('sample') · $('sample').focus({preventScroll:true}).
  if(mode==='keyboard'){$('sample').value=sample;$('sample').focus({preventScroll:true})}
  // Evalúa «mode==='lsc'» antes de entrar en esta rama. Actualiza «$('editor').value» a partir de «writing».
  // Operaciones $('editor') · count().
  if(mode==='lsc'){$('editor').value=writing;count()}
 // Sigue esta alternativa si no se tomó la rama anterior.
 }else{
  // Actualiza «$('app').className» a partir de «'floating'». Operaciones $('app').
  $('app').className='floating'
  // Evalúa «role==='keyboard'» antes de entrar en esta rama. Operaciones renderKeyboard().
  if(role==='keyboard')renderKeyboard()
  // Evalúa «role==='navigation'» antes de entrar en esta rama. Operaciones renderNavigation().
  else if(role==='navigation')renderNavigation()
  // Evalúa «role==='shortcuts'» antes de entrar en esta rama. Operaciones renderShortcuts().
  else if(role==='shortcuts')renderShortcuts()
  // Actualiza «$('app').innerHTML» a partir de «meter(role)». Operaciones $('app') · meter(role).
  else $('app').innerHTML=meter(role)
 // Cierra el bloque o la expresión de render.
 }
// Cierra el bloque o la expresión de render.
}
// set — Cambia el texto del control solo cuando su valor difiere para evitar trabajo visual innecesario.
// Operaciones $(id).
// Parámetros → id → identificador del elemento del documento. t → texto de reemplazo.
// Llamadas posibles → $.
// No retorna un valor explícito. Al terminar devuelve undefined.
function set(id,t){if($(id)&&$(id).textContent!==t)$(id).textContent=t}
// count — Actualiza el contador de caracteres de la composición. Operaciones set('count', writing.length+'
// caracteres').
// Sin parámetros explícitos.
// Llamadas posibles → set.
// No retorna un valor explícito. Al terminar devuelve undefined.
function count(){set('count',writing.length+' caracteres')}
// msg — Publica un aviso breve en la zona de mensajes. Operaciones set('message', t) · $('message').
// Parámetros → t → mensaje para el usuario.
// Llamadas posibles → set, $.
// No retorna un valor explícito. Al terminar devuelve undefined.
function msg(t){set('message',t);if($('message'))$('message').hidden=!t}
// Asocia «transportLabel» con «{play:'Reproducir / pausar',next:'Siguiente pista',prev:'Pista
// anterior',rewind:». Define el campo «play». Define el campo «next».
const transportLabel={play:'Reproducir / pausar',next:'Siguiente pista',prev:'Pista anterior',rewind:'−10 s',forward:'+10 s'}
// updateSources — Actualiza la selección de sesiones de reproducción del sistema.
// Sin parámetros explícitos.
// Llamadas posibles → $, Set, [...p.sources,p.source].filter, JSON.stringify, sel.replaceChildren, Option,
// sel.add.
// No retorna un valor explícito. Al terminar devuelve undefined.
function updateSources(){
 // Asocia «sel» con «$('source')». Operaciones $('source').
 const sel=$('source')
 // Evalúa «!sel» antes de entrar en esta rama. Termina la función en este punto.
 if(!sel)return
 // Asocia «p» con «state.player||{sources:[],source:''}». Define el campo «sources». Define el campo «source».
 const p=state.player||{sources:[],source:''}
 // Asocia «ids» con «[...new Set([...p.sources,p.source].filter(Boolean))]». Conserva los elementos que pasan
 // la condición. Operaciones Set([...p.sources,p.source].filter(Boolean)) ·
 // [...p.sources,p.source].filter(Boolean).
 const ids=[...new Set([...p.sources,p.source].filter(Boolean))]
 // Asocia «sig» con «JSON.stringify(ids)». Convierte los datos a JSON. Operaciones JSON.stringify(ids).
 const sig=JSON.stringify(ids)
 // Evalúa «sel.dataset.ids!==sig» antes de entrar en esta rama.
 if(sel.dataset.ids!==sig){
  // Actualiza «sel.dataset.ids» a partir de «sig».
  sel.dataset.ids=sig
  // Operaciones sel.replaceChildren(new Option('Automático · Windows','')) · Option('Automático · Windows',
  // '').
  sel.replaceChildren(new Option('Automático · Windows',''))
  // Recorre los elementos en el orden del bucle. Reserva el nombre «id». Operaciones sel.add(new
  // Option(id,id)) · Option(id, id).
  for(const id of ids)sel.add(new Option(id,id))
 // Cierra el bloque o la expresión de updateSources.
 }
 // Evalúa «sel.value!==p.source» antes de entrar en esta rama. Actualiza «sel.value» a partir de «p.source».
 if(sel.value!==p.source)sel.value=p.source
// Cierra el bloque o la expresión de updateSources.
}
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «change». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('change', función de respuesta).
document.addEventListener('change',e=>{
 // Evalúa «e.target.id==='source'» antes de entrar en esta rama. Encola la intención para el motor nativo.
 // Operaciones send('player_source', e.target.value).
 if(e.target.id==='source')send('player_source',e.target.value)
// Cierra la estructura abierta en las líneas anteriores.
})
// update — Aplica al documento los datos recibidos del motor sin reconstruir toda la vista cada fotograma.
// Sin parámetros explícitos.
// Llamadas posibles → updateNavigation, $, set, state.addresses.join, $('phoneDigits').focus,
// $('modal').close, (s.letter||s.candidate||'…').toUpperCase, ['brightness','volume'].includes, meter,
// refreshUpdates, document.querySelector, icon, cam.classList.toggle, $('status').classList.toggle, poseName,
// t.focus, t.setSelectionRange, (s.ctrl?'—':s.letter||'—').toUpperCase, primaryName.toLowerCase,
// ctrlName.toLowerCase, s.static.toUpperCase, paint, updateMouse, btn, art, document.querySelectorAll,
// b.setAttribute, String, updateSources, pinchText, [...state.errors,player&&state.player?.error].filter…,
// [...state.errors,player&&state.player?.error].filter, syncMouseModes, updateMonitor, msg,
// $(k).querySelector, $(k).classList.toggle, rail.setAttribute.
// No retorna un valor explícito. Al terminar devuelve undefined.
function update(){
 // Asocia «s» con «state.s».
 const s=state.s
 // Evalúa «role==='navigation'» antes de entrar en esta rama. Termina la función en este punto. Operaciones
 // updateNavigation().
 if(role==='navigation'){updateNavigation();return}
 // Evalúa «$('pairInfo')» antes de entrar en esta rama. Operaciones $('pairInfo').
 if($('pairInfo')){
  // Asocia «waiting» con «s.camera==='starting'». Asocia «step» con «s.pair».
  const waiting=s.camera==='starting', step=s.pair
  // Actualiza «$('pairOptions').hidden» a partir de «waiting». Operaciones $('pairOptions').
  $('pairOptions').hidden=waiting
  // Actualiza «$('pairCancel').hidden» a partir de «!waiting». Operaciones $('pairCancel').
  $('pairCancel').hidden=!waiting
  // Actualiza «$('pairAnswer').hidden» a partir de «step!=='phone'». Operaciones $('pairAnswer').
  $('pairAnswer').hidden=step!=='phone'
  // Actualiza el texto del indicador. Une las partes de texto. Operaciones set('ipList',
  // state.addresses.join(' · ')||'Consulta la…) · state.addresses.join(' · ').
  set('ipList',state.addresses.join(' · ')||'Consulta la IPv4 de Wi-Fi en Windows')
  // Actualiza el texto del indicador. Operaciones set('pairCode', s.code||'').
  set('pairCode',s.code||'')
  // Actualiza el texto del indicador. Escoge la alternativa según «step==='pc'». Operaciones set('pairInfo',
  // step==='pc'?'1 de 2 · Escribe este número…).
  set('pairInfo',step==='pc'?'1 de 2 · Escribe este número en el celular':
    // Escoge la alternativa según «step==='phone'».
    step==='phone'?'2 de 2 · Escribe aquí el número del celular':
    // Escoge la alternativa según «step==='ready'». Escoge la alternativa según «waiting».
    step==='ready'?'Abriendo cámara…':waiting?'En el celular, toca el nombre de este PC.':
    // Escoge la alternativa según «s.camera==='on'».
    s.camera==='on'?'Celular conectado':s.detail||'Conecta ambos equipos a la misma red Wi-Fi.')
  // Evalúa «step==='phone'&&$('pairAnswer').dataset.step!=='phone'» antes de entrar en esta rama. Operaciones
  // $('pairAnswer').
  if(step==='phone'&&$('pairAnswer').dataset.step!=='phone'){
    // Actualiza «$('phoneDigits').value» a partir de «''». Operaciones $('phoneDigits').
    $('phoneDigits').value=''
    // Lleva el foco al control. Operaciones $('phoneDigits').focus() · $('phoneDigits').
    $('phoneDigits').focus()
  // Cierra el bloque o la expresión de update.
  }
  // Actualiza «$('pairAnswer').dataset.step» a partir de «step||''». Operaciones $('pairAnswer').
  $('pairAnswer').dataset.step=step||''
  // Evalúa «s.camera==='on'&&$('modal').open» antes de entrar en esta rama. Cierra la vista o diálogo.
  // Operaciones $('modal') · $('modal').close().
  if(s.camera==='on'&&$('modal').open)$('modal').close()
 // Cierra el bloque o la expresión de update.
 }
 // Asocia «left» con «state.cfg.dominant==='right'».
 const left=state.cfg.dominant==='right'
 // Asocia «ctrlName» con «left?'Izquierda':'Derecha'». Escoge la alternativa según «left». Asocia
 // «primaryName» con «left?'Derecha':'Izquierda'».
 const ctrlName=left?'Izquierda':'Derecha', primaryName=left?'Derecha':'Izquierda'
 // Asocia «palm» con «state.cfg.pointer_mode==='palm'».
 const palm=state.cfg.pointer_mode==='palm'
 // Asocia «writing» con «mode==='lsc'&&state.typing&&!state.paused».
 const writing=mode==='lsc'&&state.typing&&!state.paused
 // poseName — Traduce las etiquetas internas de postura al texto que se muestra al usuario.
 // Parámetros → g → gesto recibido.
 // Retornos con valor → {sign:'deletreando',palm:'palma abierta',fist:'puño',v:'V',other:'visible'…
 const poseName=g=>({sign:'deletreando',palm:'palma abierta',fist:'puño',v:'V',other:'visible'}[g]||'sin detectar')
 // Asocia «command» con «(s.letter||s.candidate||'…').toUpperCase()». Operaciones
 // (s.letter||s.candidate||'…').toUpperCase().
 const command=(s.letter||s.candidate||'…').toUpperCase()
 // Asocia «progress» con «s.accepted?'Listo · suelta la V':s.letter?(s.progress||0)+'%':s.candidate?'Sin a».
 // Escoge la alternativa según «s.accepted». Escoge la alternativa según «s.letter».
 const progress=s.accepted?'Listo · suelta la V':s.letter?(s.progress||0)+'%':s.candidate?'Sin atajo':'Muestra la letra'
 // Asocia «feedback» con «'V + '+command+' · '+progress».
 const feedback='V + '+command+' · '+progress
 // Evalúa «['brightness','volume'].includes(role)&&$('app').dataset.sub!==s.sub» antes de entrar en esta rama.
 // Operaciones ['brightness','volume'].includes(role) · $('app').
 if(['brightness','volume'].includes(role)&&$('app').dataset.sub!==s.sub){
  // Actualiza «$('app').dataset.sub» a partir de «s.sub||'levels'». Operaciones $('app').
  $('app').dataset.sub=s.sub||'levels'
  // Actualiza «$('app').innerHTML» a partir de «meter(role)». Operaciones $('app') · meter(role).
  $('app').innerHTML=meter(role)
 // Cierra el bloque o la expresión de update.
 }
 // Evalúa «role==='keyboard'&&state.folded» antes de entrar en esta rama. Termina la función en este punto.
 if(role==='keyboard'&&state.folded)return
 // Evalúa «role==='keyboard'» antes de entrar en esta rama.
 if(role==='keyboard'){
  // Actualiza el texto del indicador. Define el campo «normal». Define el campo «tablet». Operaciones
  // set('cursorMode', ({normal:'Lineal',tablet:'Tableta',ink:'D…).
  set('cursorMode',({normal:'Lineal',tablet:'Tableta',ink:'Dibujo'})[state.cfg.mouse_backend])
  // Actualiza el texto del indicador. Escoge la alternativa según «state.dock==='top'». Operaciones
  // set('dockMove', state.dock==='top'?'Mover abajo':'Mover a…).
  set('dockMove',state.dock==='top'?'Mover abajo':'Mover arriba')
  // Actualiza el texto del indicador. Escoge la alternativa según «state.cfg.keyboard_auto». Operaciones
  // set('keyboardNote', state.message||(state.cfg.keyboard_auto?'…).
  set('keyboardNote',state.message||(state.cfg.keyboard_auto?'Haz clic fuera para volver al mouse. Otro clic en un campo abre el teclado.':'Pulsa la pestaña o usa V + T para volver a abrir el teclado.'))
 // Cierra el bloque o la expresión de update.
 }
 // Evalúa «role==='shortcuts'» antes de entrar en esta rama. Actualiza el texto del indicador. Escoge la
 // alternativa según «s.ctrl». Operaciones set('feedback', s.ctrl?(s.detail||feedback):'Ctrl + Alt +…).
 if(role==='shortcuts')set('feedback',s.ctrl?(s.detail||feedback):'Ctrl + Alt + V no disponible')
 // Evalúa «role==='main'» antes de entrar en esta rama.
 if(role==='main'){
  // Operaciones refreshUpdates().
  refreshUpdates()
  // Asocia «live» con «s.camera==='on'». Asocia «cam» con «document.querySelector('[data-act=camera]')». Busca
  // el primer elemento que coincide con el selector. Operaciones document.querySelector('[data-act=camera]').
  let live=s.camera==='on',cam=document.querySelector('[data-act=camera]')
  // Asocia «label» con «live?'Detener cámara':s.camera==='starting'?'Cancelar':s.camera==='stopping'?'Ce».
  // Escoge la alternativa según «live». Escoge la alternativa según «s.camera==='starting'».
  const label=live?'Detener cámara':s.camera==='starting'?'Cancelar':s.camera==='stopping'?'Cerrando…':'Iniciar cámara'
  // Evalúa «cam.textContent!==label» antes de entrar en esta rama. Actualiza «cam.innerHTML» a partir de
  // «icon('camera')+label». Genera un icono vectorial. Operaciones icon('camera').
  if(cam.textContent!==label)cam.innerHTML=icon('camera')+label
  // Activa o desactiva la clase de estilo. Actualiza «cam.disabled» a partir de «s.camera==='stopping'».
  // Operaciones cam.classList.toggle('primary', !live).
  cam.classList.toggle('primary',!live);cam.disabled=s.camera==='stopping'
  // Actualiza el texto del indicador. Escoge la alternativa según «live». Operaciones set('status',
  // live?s.fps+' FPS · '+s.hands+' manos':'Cá…).
  set('status',live?s.fps+' FPS · '+s.hands+' manos':'Cámara apagada')
  // Activa o desactiva la clase de estilo. Operaciones $('status').classList.toggle('live', live) ·
  // $('status').
  $('status').classList.toggle('live',live)
  // Actualiza «$('hands').hidden» a partir de «!live». Operaciones $('hands').
  $('hands').hidden=!live
  // Asocia «pointing» con «palm&&!writing&&!s.ctrl».
  const pointing=palm&&!writing&&!s.ctrl
  // Actualiza el texto del indicador. Escoge la alternativa según «pointing». Operaciones set('controlhand',
  // pointing?'Izquierda · cursor · '+poseName…) · poseName(left?s.control:s.main_pose).
  set('controlhand',pointing?'Izquierda · cursor · '+poseName(left?s.control:s.main_pose):
    // Escoge la alternativa según «writing&&!s.control». Operaciones poseName(s.control).
    'Control · '+ctrlName+' · '+(writing&&!s.control?'esperando puño o palma':poseName(s.control)))
  // Actualiza el texto del indicador. Escoge la alternativa según «pointing». Operaciones set('primaryhand',
  // pointing?'Derecha · clic derecho · '+pose…) · poseName(left?s.main_pose:s.control).
  set('primaryhand',pointing?'Derecha · clic derecho · '+poseName(left?s.main_pose:s.control):
    // Escoge la alternativa según «writing». Operaciones poseName(s.main_pose).
    (writing?'LSC':'Principal')+' · '+primaryName+' · '+poseName(s.main_pose))
  // Evalúa «mode==='multimedia'&&s.sub==='levels'&&!s.ctrl» antes de entrar en esta rama.
  if(mode==='multimedia'&&s.sub==='levels'&&!s.ctrl){
   // Actualiza el texto del indicador. Escoge la alternativa según «s.side==='volume'». Operaciones
   // set('controlhand', s.side==='volume'?'Izquierda · confirmar'…).
   set('controlhand',s.side==='volume'?'Izquierda · confirmar':'Izquierda · brillo')
   // Actualiza el texto del indicador. Escoge la alternativa según «s.side==='brightness'». Operaciones
   // set('primaryhand', s.side==='brightness'?'Derecha · confirma…).
   set('primaryhand',s.side==='brightness'?'Derecha · confirmar':'Derecha · volumen')
  // Cierra el bloque o la expresión de update.
  }
  // Actualiza el texto del indicador. Escoge la alternativa según «writing». Escoge la alternativa según
  // «state.hotkey». Operaciones set('recovery', writing?'Esc · Volver al mouse':state.hot…).
  set('recovery',writing?'Esc · Volver al mouse':state.hotkey?'Ctrl + Alt + V · Mostrar':'V + V · Mostrar')
  // Actualiza el texto del indicador. Escoge la alternativa según «palm&&state.cfg.mouse_backend==='ink'».
  // Escoge la alternativa según «palm». Operaciones set('mouseGuide',
  // palm&&state.cfg.mouse_backend==='ink'?'Ap…).
  set('mouseGuide',palm&&state.cfg.mouse_backend==='ink'?'Apunta con la palma izquierda. Mantén cerrado el puño izquierdo para dibujar. El derecho hace clic derecho.':palm?'Cierra un puño para presionar. Mueve la izquierda para arrastrar y abre el puño para soltar.':'Apunta con el índice. Usa las pinzas configuradas en Ajustes.')
  // Actualiza el texto del indicador. Escoge la alternativa según «mode==='lsc'&&s.model_source». Operaciones
  // set('detail', s.level_hint||s.detail||(mode==='lsc'&&s.…).
  set('detail',s.level_hint||s.detail||(mode==='lsc'&&s.model_source?'Entrenamiento exportado · '+s.model_source:''))
  // Actualiza «$('ctrl').hidden» a partir de «!s.ctrl||state.monitor». Operaciones $('ctrl').
  $('ctrl').hidden=!s.ctrl||state.monitor
  // Evalúa «s.ctrl» antes de entrar en esta rama. Actualiza el texto del indicador. Escoge la alternativa
  // según «state.lsc_enabled===false». Operaciones set('ctrl', feedback+' · M Mouse D Multimedia T Tecla…).
  if(s.ctrl)set('ctrl',feedback+'   ·   M Mouse   D Multimedia   T Teclado'+(state.lsc_enabled===false?'':'   L LSC')+'   V Ocultar   P Pausa')
  // Actualiza «document.querySelector('[data-act=pause]').textContent» a partir de
  // «state.paused?'Reanudar':'Pausar'». Busca el primer elemento que coincide con el selector. Escoge la
  // alternativa según «state.paused». Operaciones document.querySelector('[data-act=pause]').
  document.querySelector('[data-act=pause]').textContent=state.paused?'Reanudar':'Pausar'
  // Evalúa «mode==='lsc'» antes de entrar en esta rama.
  if(mode==='lsc'){
    // Asocia «t» con «$('editor')». Operaciones $('editor').
    const t=$('editor')
    // Asocia «active» con «state.typing&&!state.paused».
    const active=state.typing&&!state.paused
    // Evalúa «t.readOnly===active» antes de entrar en esta rama. Actualiza «t.readOnly» a partir de «!active».
    // Evalúa «active» antes de entrar en esta rama. Operaciones t.focus() ·
    // t.setSelectionRange(t.value.length, t.value.length).
    if(t.readOnly===active){t.readOnly=!active;if(active){t.focus();t.setSelectionRange(t.value.length,t.value.length)}}
    // Actualiza «document.querySelector('[data-act=typing]').textContent» a partir de «active?'Detener
    // escritura':'Activar escritura'». Busca el primer elemento que coincide con el selector. Escoge la
    // alternativa según «active». Operaciones document.querySelector('[data-act=typing]').
    document.querySelector('[data-act=typing]').textContent=active?'Detener escritura':'Activar escritura'
    // Actualiza el texto del indicador. Escoge la alternativa según «s.ctrl». Operaciones set('sign',
    // (s.ctrl?'—':s.letter||'—').toUpperCase()) · (s.ctrl?'—':s.letter||'—').toUpperCase().
    set('sign',(s.ctrl?'—':s.letter||'—').toUpperCase())
    // Actualiza el texto del indicador. Escoge la alternativa según «!live». Escoge la alternativa según
    // «s.ctrl». Operaciones set('gate', !live?'Inicia la cámara':s.ctrl?'Atajo en…) ·
    // primaryName.toLowerCase() · ctrlName.toLowerCase().
    set('gate',!live?'Inicia la cámara':s.ctrl?'Atajo en curso':s.detail||(!active?'Mouse activo · vista previa':!s.main_pose?'Muestra la mano '+primaryName.toLowerCase():s.control==='fist'?'Puño · escribiendo':s.control==='palm'?'Palma · espacio':'Cierra la mano '+ctrlName.toLowerCase()))
    // Evalúa «active&&s.exit_progress!=null» antes de entrar en esta rama. Actualiza el texto del indicador.
    // Operaciones set('gate', 'Volver al mouse · '+s.exit_progress+'%').
    if(active&&s.exit_progress!=null)set('gate','Volver al mouse · '+s.exit_progress+'%')
    // Asocia «route» con «s.route==='temporal'?'Modelo temporal':s.route==='static'?'Modelo estático':'Vis».
    // Escoge la alternativa según «s.route==='temporal'». Escoge la alternativa según «s.route==='static'».
    const route=s.route==='temporal'?'Modelo temporal':s.route==='static'?'Modelo estático':'Vista previa'
    // Actualiza el texto del indicador. Escoge la alternativa según «s.ctrl||!live||s.detail». Escoge la
    // alternativa según «!s.route&&s.static». Operaciones set('static', s.ctrl||!live||s.detail?'':route+' ·
    // '+(s…) · s.static.toUpperCase().
    set('static',s.ctrl||!live||s.detail?'':route+' · '+(s.frames||0)+'/6 cuadros'+(!s.route&&s.static?' · '+s.static.toUpperCase():''))
  // Cierra el bloque o la expresión de update.
  }
  // Evalúa «mode==='mouse'&&!state.monitor» antes de entrar en esta rama. Operaciones paint() · updateMouse(s,
  // left, poseName).
  if(mode==='mouse'&&!state.monitor){paint();updateMouse(s,left,poseName)}
  // Evalúa «mode==='multimedia'» antes de entrar en esta rama.
  if(mode==='multimedia'){
   // Asocia «sub» con «s.sub||'levels'». Asocia «arrows» con «sub==='arrows'». Asocia «player» con
   // «sub==='player'».
   const sub=s.sub||'levels',arrows=sub==='arrows',player=sub==='player'
   // Asocia «z» con «$('zones')». Operaciones $('zones').
   const z=$('zones')
   // Evalúa «z.dataset.sub!==sub» antes de entrar en esta rama.
   if(z.dataset.sub!==sub){
    // Actualiza «z.dataset.sub» a partir de «sub». Actualiza «z.className» a partir de
    // «arrows?'zones':player?'sourcePanel':''». Escoge la alternativa según «arrows».
    z.dataset.sub=sub;z.className=arrows?'zones':player?'sourcePanel':''
    // Actualiza «z.innerHTML» a partir de «arrows?btn('media:arrow_left',icon('back')+'Izquierda')+'<span
    // class="zoneCenter». Escoge la alternativa según «arrows». Construye el botón con su acción. Operaciones
    // btn('media:arrow_left', icon('back')+'Izquierda') · icon('back') · btn('media:arrow_right',
    // icon('right')+'Derecha') · icon('right').
    z.innerHTML=arrows?btn('media:arrow_left',icon('back')+'Izquierda')+'<span class="zoneCenter">Centro</span>'+btn('media:arrow_right',icon('right')+'Derecha'):player?
      // Construye el botón con su acción. Construye el botón con su acción. Construye el botón con su acción.
      // Operaciones btn('media:list', 'Actualizar') · btn('media:rewind', '−10 s') · btn('media:forward', '+10
      // s') · art('multimedia').
      '<div class="row"><select id="source" aria-label="Reproductor"></select>'+btn('media:list','Actualizar')+'</div><div class="row seek">'+btn('media:rewind','−10 s')+btn('media:forward','+10 s')+'</div>':art('multimedia')
    // Recorre los elementos en el orden del bucle. Reserva el nombre «b». Operaciones
    // document.querySelectorAll('.mediaModes button') · b.setAttribute('aria-pressed',
    // String(b.dataset.act==='media:'+sub)) · String(b.dataset.act==='media:'+sub).
    for(const b of document.querySelectorAll('.mediaModes button'))b.setAttribute('aria-pressed',String(b.dataset.act==='media:'+sub))
   // Cierra el bloque o la expresión de update.
   }
   // Operaciones updateSources().
   updateSources()
   // Actualiza «z.dataset.nav» a partir de «s.nav||''».
   z.dataset.nav=s.nav||''
   // Asocia «move» con «'En oculto, mueve la palma desde el centro. '».
   const move='En oculto, mueve la palma desde el centro. '
   // Asocia «guide» con «player?move+'Izquierda para cambiar pista, derecha para saltar 10 s. Cierra la i».
   // Escoge la alternativa según «player».
   const guide=player?move+'Izquierda para cambiar pista, derecha para saltar 10 s. Cierra la izquierda desde el centro para pausar o seguir.':
    // Escoge la alternativa según «arrows».
    arrows?move+'Izquierda para flechas, derecha para pestañas. Vuelve al centro para repetir.':
    // Escoge la alternativa según «s.side». Escoge la alternativa según «s.side==='brightness'».
    s.side?'Separa para subir o acerca para bajar. Abre y cierra la '+(s.side==='brightness'?'derecha':'izquierda')+' para fijar. Retira la mano que ajusta para cancelar.':
    // Aporta al ejemplo de la guía el valor «'Izquierda para brillo, derecha para volumen. En tu tercio la…».
    'Izquierda para brillo, derecha para volumen. En tu tercio lateral dobla los tres últimos dedos y ajusta con índice y pulgar. Confirma con el puño opuesto.'
   // Actualiza el texto del indicador. Escoge la alternativa según «s.pinch». Operaciones set('guide',
   // s.pinch?pinchText(s.pinch)+' · '+s.pinch.…) · pinchText(s.pinch).
   set('guide',s.pinch?pinchText(s.pinch)+' · '+s.pinch.progress+'%':guide)
   // Actualiza el texto del indicador. Une las partes de texto. Conserva los elementos que pasan la condición.
   // Operaciones set('hardware', [...state.errors,player&&state.player?.er…) ·
   // [...state.errors,player&&state.player?.error].filter(Boolean).join(' · ') ·
   // [...state.errors,player&&state.player?.error].filter(Boolean).
   set('hardware',[...state.errors,player&&state.player?.error].filter(Boolean).join(' · '))
  // Cierra el bloque o la expresión de update.
  }
  // Operaciones syncMouseModes().
  syncMouseModes()
  // Operaciones updateMonitor(s, left, poseName).
  updateMonitor(s,left,poseName)
  // Operaciones msg(state.message).
  msg(state.message)
 // Cierra el bloque o la expresión de update.
 }
 // Recorre los elementos en el orden del bucle. Reserva el nombre «k».
 for(const k of ['volume','brightness']){
  // Evalúa «!$(k)» antes de entrar en esta rama. Operaciones $(k).
  if(!$(k))continue
  // Actualiza «$(k).dataset.nav» a partir de «s.nav||''». Operaciones $(k).
  $(k).dataset.nav=s.nav||''
  // Asocia «val» con «state.levels[k]». Asocia «rail» con «$(k).querySelector('.rail')». Busca el primer
  // elemento que coincide con el selector. Operaciones $(k).querySelector('.rail') · $(k).
  let val=state.levels[k],rail=$(k).querySelector('.rail')
  // Activa o desactiva la clase de estilo. Operaciones $(k).classList.toggle('hot', s.side===k) · $(k).
  $(k).classList.toggle('hot',s.side===k)
  // Evalúa «drag?.level===k» antes de entrar en esta rama.
  if(drag?.level===k)continue
  // Actualiza el texto del indicador. Escoge la alternativa según «val==null». Actualiza
  // «rail.firstElementChild.style.height» a partir de «(val||0)+'%'». Operaciones set(k+'Pct',
  // val==null?'—':val+'%').
  set(k+'Pct',val==null?'—':val+'%');rail.firstElementChild.style.height=(val||0)+'%'
  // Actualiza un atributo del elemento. Operaciones rail.setAttribute('aria-valuenow', val||0).
  rail.setAttribute('aria-valuenow',val||0)
 // Cierra el bloque o la expresión de update.
 }
// Cierra el bloque o la expresión de update.
}
// window.receive — Recibe la respuesta del anfitrión y dirige los datos a la ventana que corresponde.
// Parámetros → d → estado entregado por el motor.
// Llamadas posibles → document.getElementById('gestureGuide')?.close, document.getElementById, set,
// rotateModel, d.files.join, $, t.focus, t.setRangeText, count, writing.slice, syncLockMedia, String,
// ['brightness','volume'].includes, render, update.
// No retorna un valor explícito. Al terminar devuelve undefined.
window.receive=d=>{
 // Evalúa «d.closeGuide» antes de entrar en esta rama. Cierra la vista o diálogo. Localiza el control por su
 // identificador. Operaciones document.getElementById('gestureGuide')?.close() ·
 // document.getElementById('gestureGuide').
 if(d.closeGuide){document.getElementById('gestureGuide')?.close();return}
 // Evalúa «'signinStatus'in d» antes de entrar en esta rama. Actualiza el texto del indicador. Termina la
 // función en este punto. Operaciones set('signinStatus', d.signinStatus).
 if('signinStatus'in d){set('signinStatus',d.signinStatus);return}
 // Evalúa «'rotate'in d» antes de entrar en esta rama. Evalúa «rotateModel» antes de entrar en esta rama.
 // Operaciones rotateModel(...d.rotate).
 if('rotate'in d){if(rotateModel)rotateModel(...d.rotate);return}
 // Evalúa «'files'in d» antes de entrar en esta rama. Actualiza el texto del indicador. Une las partes de
 // texto. Operaciones set('files', d.files.join(' · ')||'Sin adjuntos') · d.files.join(' · ').
 if('files'in d){set('files',d.files.join(' · ')||'Sin adjuntos');return}
 // Evalúa «'insert'in d» antes de entrar en esta rama.
 if('insert'in d){
  // Asocia «t» con «$('editor')». Operaciones $('editor').
  const t=$('editor')
  // Evalúa «t&&state.typing&&!state.paused&&!$('modal').open» antes de entrar en esta rama. Operaciones
  // $('modal').
  if(t&&state.typing&&!state.paused&&!$('modal').open){
   // Evalúa «document.activeElement!==t» antes de entrar en esta rama. Lleva el foco al control. Define el
   // campo «preventScroll». Operaciones t.focus({preventScroll:true}).
   if(document.activeElement!==t)t.focus({preventScroll:true})
   // Entra en la rama si se cumple «state.monitor». Actualiza «writing» a partir de «t.value». Operaciones
   // t.setRangeText(d.insert, t.selectionStart, t.selectionEnd, 'end') · count() · set('liveDetail',
   // writing.slice(-50)) · writing.slice(-50).
   t.setRangeText(d.insert,t.selectionStart,t.selectionEnd,'end');writing=t.value;count();if(state.monitor)set('liveDetail',writing.slice(-50));t.scrollTop=t.scrollHeight
  // Cierra el bloque o la expresión de window.receive.
  }
  // Termina la función en este punto.
  return
 // Cierra el bloque o la expresión de window.receive.
 }
 // Evalúa «mode!==d.mode» antes de entrar en esta rama. Cierra la vista o diálogo. Localiza el control por su
 // identificador. Operaciones document.getElementById('gestureGuide')?.close() ·
 // document.getElementById('gestureGuide').
 if(mode!==d.mode)document.getElementById('gestureGuide')?.close()
 // Asocia «sub» con «state?.s.sub».
 const sub=state?.s.sub
 // Actualiza «state» a partir de «d».
 state=d
 // Operaciones syncLockMedia().
 syncLockMedia()
 // Evalúa «(role==='keyboard'&&$('app').dataset.folded!==String(!!d.folded))||mode!==d.mode» antes de entrar
 // en esta rama. Operaciones $('app') · String(!!d.folded) · ['brightness','volume'].includes(role) ·
 // render().
 if((role==='keyboard'&&$('app').dataset.folded!==String(!!d.folded))||mode!==d.mode||!$('app').children.length||(['brightness','volume'].includes(role)&&sub!==d.s.sub)){mode=d.mode;render()}
 // Operaciones update().
 update()
// Cierra el bloque o la expresión de window.receive.
}
// positionArea — Ubica el rectángulo de control encima de la referencia visual.
// Parámetros → rect → rectángulo de control que se debe colocar.
// Llamadas posibles → Math.min, Object.assign.
// No retorna un valor explícito. Al terminar devuelve undefined.
function positionArea(rect){
 // Asocia «cfg» con «drag?.patch?{...state.cfg,...drag.patch}:state.cfg». Escoge la alternativa según
 // «drag?.patch».
 const cfg=drag?.patch?{...state.cfg,...drag.patch}:state.cfg
 // Asocia «[w,h]» con «state.s.size||[640,480]». Asocia «[sw,sh]» con
 // «state.s.screen||[screen.width,screen.height]».
 const [w,h]=state.s.size||[640,480], [sw,sh]=state.s.screen||[screen.width,screen.height]
 // Asocia «ww» con «cfg.mouse_area*Math.min(1,sw*h/(sh*w))». Asocia «hh» con «ww*w*sh/(h*sw)». Operaciones
 // Math.min(1, sw*h/(sh*w)).
 const ww=cfg.mouse_area*Math.min(1,sw*h/(sh*w)),hh=ww*w*sh/(h*sw)
 // Define el campo «width». Define el campo «height». Operaciones Object.assign(rect.style,
 // {width:ww*100+'%',height:hh*100+'%',left:…).
 Object.assign(rect.style,{width:ww*100+'%',height:hh*100+'%',left:(1-ww)*cfg.area_x*100+'%',top:(1-hh)*cfg.area_y*100+'%'})
// Cierra el bloque o la expresión de positionArea.
}
// paint — Actualiza la representación del área de movimiento.
// Sin parámetros explícitos.
// Llamadas posibles → $, positionArea, Object.assign, document.querySelector.
// No retorna un valor explícito. Al terminar devuelve undefined.
function paint(){
 // Asocia «cam» con «$('cam')». Operaciones $('cam').
 const cam=$('cam')
 // Evalúa «!cam» antes de entrar en esta rama. Termina la función en este punto.
 if(!cam)return
 // Asocia «[w,h]» con «state.s.size||[640,480]». Asocia «[sw,sh]» con
 // «state.s.screen||[screen.width,screen.height]».
 const [w,h]=state.s.size||[640,480], [sw,sh]=state.s.screen||[screen.width,screen.height]
 // Actualiza «cam.style.aspectRatio» a partir de «w+'/'+h».
 cam.style.aspectRatio=w+'/'+h
 // Operaciones positionArea($('rect')) · $('rect').
 positionArea($('rect'))
 // Asocia «pt» con «state.s.point». Asocia «pos» con «state.s.cursor».
 const pt=state.s.point,pos=state.s.cursor
 // Actualiza «$('finger').hidden» a partir de «!pt». Operaciones $('finger').
 $('finger').hidden=!pt
 // Evalúa «pt» antes de entrar en esta rama. Operaciones Object.assign($('finger').style,
 // {left:pt[0]*100+'%',top:pt[1]*100+'%'}) · $('finger').
 if(pt)Object.assign($('finger').style,{left:pt[0]*100+'%',top:pt[1]*100+'%'})
 // Asocia «box» con «document.querySelector('.screen')». Busca el primer elemento que coincide con el
 // selector. Actualiza «box.style.aspectRatio» a partir de «sw+'/'+sh». Operaciones
 // document.querySelector('.screen').
 const box=document.querySelector('.screen');box.style.aspectRatio=sw+'/'+sh
 // Asocia «ptr» con «box.firstElementChild».
 const ptr=box.firstElementChild
 // Actualiza «ptr.style.visibility» a partir de «pos?'visible':'hidden'». Escoge la alternativa según «pos».
 ptr.style.visibility=pos?'visible':'hidden'
 // Evalúa «pos» antes de entrar en esta rama. Define el campo «left». Operaciones Object.assign(ptr.style,
 // {left:pos[0]*90+'%',top:pos[1]*82+'%'}).
 if(pos)Object.assign(ptr.style,{left:pos[0]*90+'%',top:pos[1]*82+'%'})
// Cierra el bloque o la expresión de paint.
}
// syncLockMedia — Sincroniza las opciones multimedia disponibles en el bloqueo.
// Sin parámetros explícitos.
// Llamadas posibles → document.querySelectorAll('[data-cfg="lock_media"]')…, document.querySelectorAll.
// No retorna un valor explícito. Al terminar devuelve undefined.
function syncLockMedia(){
 // Aplica la función a cada entrada. Actualiza «c.checked» a partir de «!!state.cfg.lock_media». Operaciones
 // document.querySelectorAll('[data-cfg="lock_media"]').forEach(función de respuesta) ·
 // document.querySelectorAll('[data-cfg="lock_media"]').
 document.querySelectorAll('[data-cfg="lock_media"]').forEach(c=>c.checked=!!state.cfg.lock_media)
// Cierra el bloque o la expresión de syncLockMedia.
}
// changeCfg — Reúne las preferencias modificadas y avisa al motor.
// Parámetros → data → cambios de configuración.
// Llamadas posibles → Object.assign, syncLockMedia, send, paint.
// No retorna un valor explícito. Al terminar devuelve undefined.
function changeCfg(data){
 // Se actualiza la copia local para pintar sin esperar al siguiente fotograma del motor. Operaciones
 // Object.assign(state.cfg, data).
 Object.assign(state.cfg,data)
 // Evalúa «"lock_media" in data» antes de entrar en esta rama. Operaciones syncLockMedia().
 if("lock_media" in data)syncLockMedia()
 // Encola la intención para el motor nativo. Operaciones send('settings', data).
 send('settings',data)
 // Evalúa «mode==='mouse'» antes de entrar en esta rama. Operaciones paint().
 if(mode==='mouse')paint()
// Cierra el bloque o la expresión de changeCfg.
}
// levelMove — Convierte la posición vertical sobre una barra en un nivel de control.
// Parámetros → e → evento de la interfaz.
// Llamadas posibles → drag.el.getBoundingClientRect, Math.round, clamp, set, send.
// No retorna un valor explícito. Al terminar devuelve undefined.
function levelMove(e){
 // Asocia «r» con «drag.el.getBoundingClientRect()». Asocia «n» con
 // «Math.round(clamp((r.bottom-e.clientY)/r.height,0,1)*100)». Operaciones drag.el.getBoundingClientRect() ·
 // Math.round(clamp((r.bottom-e.clientY)/r.height,0,1)*…) · clamp((r.bottom-e.clientY)/r.height, 0, 1).
 const r=drag.el.getBoundingClientRect(),n=Math.round(clamp((r.bottom-e.clientY)/r.height,0,1)*100)
 // Actualiza «drag.el.firstElementChild.style.height» a partir de «n+'%'». Actualiza el texto del indicador.
 // Operaciones set(drag.level+'Pct', n+'%').
 drag.el.firstElementChild.style.height=n+'%';set(drag.level+'Pct',n+'%')
 // Evalúa «n!==drag.last» antes de entrar en esta rama. Encola la intención para el motor nativo. Define el
 // campo «key». Operaciones send('multimedia', {key:drag.level,value:n}).
 if(n!==drag.last){send('multimedia',{key:drag.level,value:n});drag.last=n}
// Cierra el bloque o la expresión de levelMove.
}
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointerdown». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('pointerdown', función de respuesta).
document.addEventListener('pointerdown',e=>{
 // Asocia «tab» con «e.target.closest('.pullTab')». Operaciones e.target.closest('.pullTab').
 const tab=e.target.closest('.pullTab')
 // Evalúa «tab» antes de entrar en esta rama.
 if(tab){
  // Conserva los eventos del puntero aunque salga del control. Operaciones tab.setPointerCapture(e.pointerId).
  tab.setPointerCapture(e.pointerId)
  // Actualiza «drag» a partir de «{tab,y:e.screenY}». Define el campo «tab». Define el campo «y».
  drag={tab,y:e.screenY}
  // Termina la función en este punto.
  return
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «e.target.closest('[data-key]')||(role==='keyboard'&&e.target.closest('button'))» antes de entrar en
 // esta rama. Operaciones e.target.closest('[data-key]') · e.target.closest('button') · e.preventDefault().
 if(e.target.closest('[data-key]')||(role==='keyboard'&&e.target.closest('button')))e.preventDefault()
 // Asocia «el» con «e.target.closest('.rail,#rect')». Operaciones e.target.closest('.rail,#rect').
 const el=e.target.closest('.rail,#rect')
 // Evalúa «!el» antes de entrar en esta rama. Termina la función en este punto.
 if(!el)return
 // Evalúa «el.classList.contains('rail')&&(state.s.side||e.button!==0)» antes de entrar en esta rama. Termina
 // la función en este punto. Operaciones el.classList.contains('rail').
 if(el.classList.contains('rail')&&(state.s.side||e.button!==0))return
 // Conserva los eventos del puntero aunque salga del control. Operaciones el.setPointerCapture(e.pointerId).
 el.setPointerCapture(e.pointerId)
 // Evalúa «el.classList.contains('rail')» antes de entrar en esta rama. Operaciones
 // el.classList.contains('rail').
 if(el.classList.contains('rail')){
  // Actualiza «drag» a partir de «{el,level:el.dataset.level}». Define el campo «el». Define el campo «level».
  // Operaciones levelMove(e).
  drag={el,level:el.dataset.level};levelMove(e)
 // Sigue esta alternativa si no se tomó la rama anterior.
 }else{
  // Actualiza «drag» a partir de
  // «{el,x:e.clientX,y:e.clientY,cfg:{...state.cfg},size:e.target.id==='grip',w:el.of». Define el campo «el».
  // Define el campo «x».
  drag={el,x:e.clientX,y:e.clientY,cfg:{...state.cfg},size:e.target.id==='grip',w:el.offsetWidth,h:el.offsetHeight}
 // Cierra la estructura abierta en las líneas anteriores.
 }
// Cierra la estructura abierta en las líneas anteriores.
})
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointermove». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('pointermove', función de respuesta).
document.addEventListener('pointermove',e=>{
 // Evalúa «!drag» antes de entrar en esta rama. Termina la función en este punto.
 if(!drag)return
 // Evalúa «drag.tab» antes de entrar en esta rama.
 if(drag.tab){
  // Evalúa «drag.y-e.screenY>12» antes de entrar en esta rama. Actualiza «drag» a partir de «null». Actualiza
  // «originButton» a partir de «null». Operaciones send('open_keyboard').
  if(drag.y-e.screenY>12){drag=null;originButton=null;send('open_keyboard')}
  // Termina la función en este punto.
  return
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «drag.level» antes de entrar en esta rama. Devuelve «levelMove(e)». Operaciones levelMove(e).
 if(drag.level)return levelMove(e)
 // Asocia «d» con «drag». Asocia «dx» con «e.clientX-d.x». Asocia «dy» con «e.clientY-d.y».
 const d=drag,dx=e.clientX-d.x,dy=e.clientY-d.y
 // Asocia «cam» con «$('cam')». Operaciones $('cam').
 const cam=$('cam')
 // Evalúa «!cam» antes de entrar en esta rama. Termina la función en este punto.
 if(!cam)return
 // Evalúa «d.size» antes de entrar en esta rama.
 if(d.size){
  // Asocia «a» con «clamp(d.cfg.mouse_area*(1+2*dx/d.w),.35,.9)». Operaciones
  // clamp(d.cfg.mouse_area*(1+2*dx/d.w), .35, .9).
  let a=clamp(d.cfg.mouse_area*(1+2*dx/d.w),.35,.9)
  // Actualiza «a» a partir de «Math.round(a*100)/100». Operaciones Math.round(a*100).
  a=Math.round(a*100)/100
  // Actualiza «document.querySelector('[data-cfg=mouse_area]').value» a partir de «a». Busca el primer
  // elemento que coincide con el selector. Operaciones document.querySelector('[data-cfg=mouse_area]').
  document.querySelector('[data-cfg=mouse_area]').value=a
  // Actualiza el texto del indicador. Actualiza «d.patch» a partir de «{mouse_area:a}». Define el campo
  // «mouse_area». Operaciones set('mouse_areaVal', a).
  set('mouse_areaVal',a);d.patch={mouse_area:a}
 // Actualiza «d.patch» a partir de
 // «{area_x:clamp(d.cfg.area_x+dx/(cam.clientWidth-d.w),0,1),area_y:clamp(d.cfg.area». Define el campo
 // «area_x». Operaciones clamp(d.cfg.area_x+dx/(cam.clientWidth-d.w), 0, 1) ·
 // clamp(d.cfg.area_y+dy/(cam.clientHeight-d.h), 0, 1).
 }else d.patch={area_x:clamp(d.cfg.area_x+dx/(cam.clientWidth-d.w),0,1),area_y:clamp(d.cfg.area_y+dy/(cam.clientHeight-d.h),0,1)}
 // Operaciones Object.assign(state.cfg, d.patch) · paint().
 Object.assign(state.cfg,d.patch);paint()
// Cierra la estructura abierta en las líneas anteriores.
})
// Reconfigurar el motor durante un arrastre liberaría el botón antes de tiempo.
// Recorre los elementos en el orden del bucle. Reserva el nombre «type». Registra un controlador para cuando
// se produzca el evento. Operaciones document.addEventListener(type, función de respuesta).
for(const type of ['pointerup','pointercancel','lostpointercapture'])document.addEventListener(type,()=>{
 // Evalúa «drag?.patch&&type==='pointerup'» antes de entrar en esta rama. Operaciones changeCfg(drag.patch).
 if(drag?.patch&&type==='pointerup')changeCfg(drag.patch)
 // Actualiza «drag» a partir de «null».
 drag=null
// Cierra la estructura abierta en las líneas anteriores.
})
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «input». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('input', función de respuesta).
document.addEventListener('input',e=>{
 // Asocia «t» con «e.target».
 const t=e.target
 // Evalúa «t.id==='editor'» antes de entrar en esta rama. Actualiza «writing» a partir de «t.value».
 // Operaciones count().
 if(t.id==='editor'){writing=t.value;count()}
 // Evalúa «t.id==='sample'» antes de entrar en esta rama. Actualiza «sample» a partir de «t.value».
 if(t.id==='sample')sample=t.value
 // Evalúa «t.dataset.cfg&&t.type==='range'» antes de entrar en esta rama.
 if(t.dataset.cfg&&t.type==='range'){
  // Actualiza el texto del indicador. Operaciones set(t.dataset.cfg+'Val', t.value).
  set(t.dataset.cfg+'Val',t.value)
  // Evalúa «t.dataset.cfg==='mouse_area'» antes de entrar en esta rama. Actualiza «state.cfg.mouse_area» a
  // partir de «+t.value». Operaciones paint().
  if(t.dataset.cfg==='mouse_area'){state.cfg.mouse_area=+t.value;paint()}
 // Cierra la estructura abierta en las líneas anteriores.
 }
// Cierra la estructura abierta en las líneas anteriores.
})
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «change». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('change', función de respuesta).
document.addEventListener('change',e=>{
 // Asocia «t» con «e.target». Asocia «k» con «t.dataset.cfg».
 const t=e.target,k=t.dataset.cfg
 // Evalúa «k» antes de entrar en esta rama. Define el campo «k». Operaciones
 // changeCfg({[k]:t.type==='checkbox'?t.checked:t.type…).
 if(k)changeCfg({[k]:t.type==='checkbox'?t.checked:t.type==='range'?+t.value:t.value})
 // Evalúa «k==='pointer_mode'» antes de entrar en esta rama. Actualiza «$('pinchOptions').hidden» a partir de
 // «t.value==='palm'». Operaciones $('pinchOptions').
 if(k==='pointer_mode')$('pinchOptions').hidden=t.value==='palm'
 // Evalúa «t.id==='mesh'&&t.files[0]» antes de entrar en esta rama. Operaciones
 // loadMesh(t.files[0]).catch(función de respuesta) · loadMesh(t.files[0]) · set('meshInfo', 'No se pudo leer
 // el STL.').
 if(t.id==='mesh'&&t.files[0])loadMesh(t.files[0]).catch(()=>set('meshInfo','No se pudo leer el STL.'))
// Cierra la estructura abierta en las líneas anteriores.
})
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «keydown». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('keydown', función de respuesta).
document.addEventListener('keydown',e=>{
 // Evalúa «document.getElementById('gestureGuide')?.open» antes de entrar en esta rama. Localiza el control
 // por su identificador. Termina la función en este punto. Operaciones
 // document.getElementById('gestureGuide').
 if(document.getElementById('gestureGuide')?.open)return
 // Evalúa «e.key==='Enter'&&e.target.id==='phoneDigits'» antes de entrar en esta rama. Evita el comportamiento
 // predeterminado del navegador. Operaciones e.preventDefault() ·
 // document.querySelector('[data-act=confirm_phone]').click() ·
 // document.querySelector('[data-act=confirm_phone]').
 if(e.key==='Enter'&&e.target.id==='phoneDigits'){e.preventDefault();document.querySelector('[data-act=confirm_phone]').click();return}
 // Evalúa «e.key==='Escape'&&role==='main'&&mode==='lsc'&&state.typing&&!$('modal').open» antes de entrar en
 // esta rama. Operaciones $('modal').
 if(e.key==='Escape'&&role==='main'&&mode==='lsc'&&state.typing&&!$('modal').open){
  // Evita el comportamiento predeterminado del navegador. Encola la intención para el motor nativo. Termina la
  // función en este punto. Operaciones e.preventDefault() · send('typing', false).
  e.preventDefault();send('typing',false);return
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Asocia «k» con «e.target.dataset.level».
 const k=e.target.dataset.level
 // Evalúa «k&&['ArrowDown','ArrowUp'].includes(e.key)» antes de entrar en esta rama. Operaciones
 // ['ArrowDown','ArrowUp'].includes(e.key).
 if(k&&['ArrowDown','ArrowUp'].includes(e.key)){
  // Evita el comportamiento predeterminado del navegador. Encola la intención para el motor nativo. Define el
  // campo «key». Operaciones e.preventDefault() · send('multimedia',
  // {key:k,value:(state.levels[k]||0)+(e.key=…).
  e.preventDefault();send('multimedia',{key:k,value:(state.levels[k]||0)+(e.key==='ArrowUp'?5:-5)})
 // Cierra la estructura abierta en las líneas anteriores.
 }
// Cierra la estructura abierta en las líneas anteriores.
})
// modal — Abre un panel temporal con el contenido solicitado.
// Parámetros → name → nombre de la vista. body → contenido de la ventana.
// Llamadas posibles → send, $, btn, icon, m.showModal, syncMouseModes.
// No retorna un valor explícito. Al terminar devuelve undefined.
function modal(name,body){
 // Evalúa «state.typing» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('typing', false).
 if(state.typing)send('typing',false)
 // Asocia «m» con «$('modal')». Operaciones $('modal').
 const m=$('modal')
 // Actualiza «m.innerHTML» a partir de «'<div
 // class="between"><h2>'+name+'</h2>'+btn('dismiss',icon('close'),'icon','Cer». Construye el botón con su
 // acción. Genera un icono vectorial. Operaciones btn('dismiss', icon('close'), 'icon', 'Cerrar') ·
 // icon('close').
 m.innerHTML='<div class="between"><h2>'+name+'</h2>'+btn('dismiss',icon('close'),'icon','Cerrar')+'</div><div class="stack">'+body+'</div>'
 // Operaciones m.showModal().
 m.showModal()
 // Operaciones syncMouseModes().
 syncMouseModes()
// Cierra el bloque o la expresión de modal.
}
// lockOptions — Presenta las opciones de acceso y multimedia que admite Windows.
// Sin parámetros explícitos.
// Llamadas posibles → $, $('modal').close, modal, check, btn.
// No retorna un valor explícito. Al terminar devuelve undefined.
function lockOptions(){
 // Evalúa «$('modal').open» antes de entrar en esta rama. Cierra la vista o diálogo. Operaciones $('modal') ·
 // $('modal').close().
 if($('modal').open)$('modal').close()
 // Operaciones modal('Bloqueo e inicio de sesión', check('lock_media','Multimedia con Win + …).
 modal('Bloqueo e inicio de sesión',
  // Operaciones check('lock_media', 'Multimedia con Win + L').
  check('lock_media','Multimedia con Win + L')+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<small>Con Multimedia y la cámara activos, la cámara seguirá encendida al bloquear. Cualquier persona a la vista podrá controlar la reproducción y los niveles. Requiere que el PC siga despierto.</small>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<div class="lockGuide"><p><b>Izquierda</b> · Abre la palma en el centro y muévela a un lado para cambiar de pista. Abre y cierra el puño para pausar o seguir.</p>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<p><b>Niveles</b> · Izquierda en su tercio para brillo y derecha en el suyo para volumen. Dobla los tres últimos dedos, varía la apertura de índice y pulgar y confirma cerrando la otra mano.</p></div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<b>Desbloquear con Windows</b><small>Visual Control suspende el mouse y el teclado. Windows gestiona tu PIN. También puedes elegir Accesibilidad → Teclado en pantalla al iniciar sesión.</small>'+
  // Construye el botón con su acción. Operaciones btn('signin:hello', 'Configurar Windows Hello facial').
  btn('signin:hello','Configurar Windows Hello facial')+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<small>Requiere cámara infrarroja compatible. Si la cámara está ocupada, desactiva Multimedia con Win + L.</small>'+
  // Construye el botón con su acción. Construye el botón con su acción. Operaciones btn('signin:try_voice',
  // 'Probar Acceso por voz', 'primary') · btn('signin:voice', 'Ajustes de voz').
  '<div class="row wrap">'+btn('signin:try_voice','Probar Acceso por voz','primary')+btn('signin:voice','Ajustes de voz')+'</div>'+
  // Añade al HTML del componente los elementos que se ven en esta plantilla.
  '<small>En Windows 11, configura la voz y activa su inicio antes de iniciar sesión. Di «Mostrar teclado» para ver las etiquetas numéricas.</small><small role="status" id="signinStatus"></small>')
// Cierra el bloque o la expresión de lockOptions.
}
// settings — Reúne los controles de configuración y la consulta de actualizaciones.
// Sin parámetros explícitos.
// Llamadas posibles → modal, updatePanel, check, btn, mouseModes, choices, range.
// No retorna un valor explícito. Al terminar devuelve undefined.
function settings(){
 // Operaciones modal('Ajustes · '+state.version, '<section aria-live="polite" id="updatesS…) ·
 // updatePanel(true) · check('auto_updates', 'Buscar actualizaciones al abrir la app c…) · btn('lock_options',
 // 'Bloqueo e inicio de sesión') · mouseModes() · check('swap_hands', 'Invertir manos de la cámara') ·
 // choices('dominant', {right:'Derecha',left:'Izquierda'}) · choices('pointer_mode', {palm:'Palma izquierda y
 // puños',index:'Ín…) · choices('clicks', {ring_middle:'Anular / medio',middle_ring…) · range('fps', 'FPS
 // objetivo', 15, 90, 5) · range('hold_ms', 'Confirmar atajo (ms)', 150, 1200, 50) · range('overlay_seconds',
 // 'Ocultar barras tras (s)', 1, 10, 1) · range('volume_step', 'Paso de brillo y volumen (%)', 1, 20, 1) ·
 // choices('feedback', {tone:'Tono',voice:'Voz de Windows',silen…).
 modal('Ajustes · '+state.version, '<section aria-live="polite" id="updatesSettings">'+updatePanel(true)+'</section>'+check('auto_updates','Buscar actualizaciones al abrir la app con Internet')+btn('lock_options','Bloqueo e inicio de sesión')+'<b>Modo de mouse</b>'+mouseModes()+check('swap_hands','Invertir manos de la cámara')+'<label>Mano principal para los atajos'+choices('dominant',{right:'Derecha',left:'Izquierda'})+'</label><label>Control del mouse'+choices('pointer_mode',{palm:'Palma izquierda y puños',index:'Índice y pinzas'})+'</label><label id="pinchOptions" '+(state.cfg.pointer_mode==='palm'?'hidden':'')+'>Clic izquierdo / derecho con el pulgar'+choices('clicks',{ring_middle:'Anular / medio',middle_ring:'Medio / anular',index_middle:'Índice / medio'})+'</label>'+range('fps','FPS objetivo',15,90,5)+range('hold_ms','Confirmar atajo (ms)',150,1200,50)+range('overlay_seconds','Ocultar barras tras (s)',1,10,1)+range('volume_step','Paso de brillo y volumen (%)',1,20,1)+'<label>Avisos de cambio de modo'+choices('feedback',{tone:'Tono',voice:'Voz de Windows',silent:'Silencio'})+'</label><small>Los cambios se guardan automáticamente en este equipo. En modo palma, cierra cada puño para hacer el clic de su lado.</small>')
// Cierra el bloque o la expresión de settings.
}
// La captura de puntero puede dirigir el clic al botón inicial aun fuera de él.
// Asocia «originButton» con «null». Asocia «releasedButton» con «null».
let originButton=null,releasedButton=null
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointerdown». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('pointerdown', función de respuesta,
// true).
document.addEventListener('pointerdown',e=>{
 // Evalúa «e.button!==0» antes de entrar en esta rama. Termina la función en este punto.
 if(e.button!==0)return
 // Actualiza «originButton» a partir de «e.target.closest('button')». Operaciones e.target.closest('button').
 originButton=e.target.closest('button')
 // Actualiza «releasedButton» a partir de «null».
 releasedButton=null
// Activa la captura del evento antes de que llegue al elemento de destino.
},true)
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointerup». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('pointerup', función de respuesta,
// true).
document.addEventListener('pointerup',e=>{
 // Evalúa «e.button===0» antes de entrar en esta rama. Actualiza «releasedButton» a partir de
 // «document.elementFromPoint(e.clientX,e.clientY)?.closest('button')». Operaciones
 // document.elementFromPoint(e.clientX,e.clientY)?.closest('button') · document.elementFromPoint(e.clientX,
 // e.clientY).
 if(e.button===0)releasedButton=document.elementFromPoint(e.clientX,e.clientY)?.closest('button')
// Activa la captura del evento antes de que llegue al elemento de destino.
},true)
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pointercancel». Registra un controlador
// para cuando se produzca el evento. Actualiza «originButton» a partir de «releasedButton=null». Actualiza
// «releasedButton» a partir de «null». Operaciones document.addEventListener('pointercancel', función de
// respuesta).
document.addEventListener('pointercancel',()=>{originButton=releasedButton=null})
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «click». Registra un controlador para
// cuando se produzca el evento. Operaciones document.addEventListener('click', función de respuesta).
document.addEventListener('click',e=>{
 // Asocia «b» con «e.target.closest('button')». Operaciones e.target.closest('button').
 const b=e.target.closest('button')
 // Evalúa «!b» antes de entrar en esta rama. Termina la función en este punto.
 if(!b)return
 // Evalúa «e.detail>0&&(b!==originButton||b!==releasedButton)» antes de entrar en esta rama.
 if(e.detail>0&&(b!==originButton||b!==releasedButton)){
  // Evita el comportamiento predeterminado del navegador. Operaciones e.preventDefault().
  e.preventDefault()
  // Termina la función en este punto.
  return
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «b.hasAttribute('data-key')» antes de entrar en esta rama. Devuelve
 // «press(decodeURIComponent(b.dataset.key))». Operaciones b.hasAttribute('data-key') ·
 // press(decodeURIComponent(b.dataset.key)) · decodeURIComponent(b.dataset.key).
 if(b.hasAttribute('data-key'))return press(decodeURIComponent(b.dataset.key))
 // Asocia «[op,v]» con «(b.dataset.act||'').split(':')». Operaciones (b.dataset.act||'').split(':').
 const [op,v]=(b.dataset.act||'').split(':')
 // Evalúa «op==='updates'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send(op, v).
 if(op==='updates')send(op,v)
 // Evalúa «op==='guide'» antes de entrar en esta rama.
 if(op==='guide'){
  // Evalúa «state.typing» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
  // send('typing', false).
  if(state.typing)send('typing',false)
  // Operaciones openGestureGuide(mode, state, send).
  openGestureGuide(mode,state,send)
  // Termina la función en este punto.
  return
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='mode'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('mode', v).
 if(op==='mode')send('mode',v)
 // Evalúa «op==='monitor'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // window.scrollTo(0, 0) · send('monitor', !state.monitor).
 if(op==='monitor'){window.scrollTo(0,0);send('monitor',!state.monitor)}
 // Evalúa «op==='liveTyping'» antes de entrar en esta rama. Encola la intención para el motor nativo.
 // Operaciones send('typing', !state.typing).
 if(op==='liveTyping')send('typing',!state.typing)
 // Evalúa «op==='test_mouse'» antes de entrar en esta rama. Encola la intención para el motor nativo.
 // Operaciones send('test_mouse', !state.click_panel).
 if(op==='test_mouse')send('test_mouse',!state.click_panel)
 // Evalúa «op==='backend'» antes de entrar en esta rama.
 if(op==='backend'){
  // Define el campo «mouse_backend». Operaciones changeCfg({mouse_backend:v}).
  changeCfg({mouse_backend:v})
  // Operaciones syncMouseModes().
  syncMouseModes()
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «['camera','pause','hide','open_keyboard','fold_keyboard','move_keyboard'].includ» antes de entrar
 // en esta rama. Encola la intención para el motor nativo. Operaciones send(op).
 if(['camera','pause','hide','open_keyboard','fold_keyboard','move_keyboard'].includes(op))send(op)
 // Evalúa «op==='media'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('multimedia', v).
 if(op==='media')send('multimedia',v)
 // Evalúa «op==='phone'» antes de entrar en esta rama.
 if(op==='phone'){
  // Evalúa «['on','stopping'].includes(state.s.camera)» antes de entrar en esta rama. Devuelve
  // «modal('Celular','<p>Detén primero la cámara activa.</p>')». Operaciones
  // ['on','stopping'].includes(state.s.camera) · modal('Celular', '<p>Detén primero la cámara activa.</p>').
  if(['on','stopping'].includes(state.s.camera))return modal('Celular','<p>Detén primero la cámara activa.</p>')
  // Operaciones modal('Cámara del celular', '<div class="pairCard"><span role="status…).
  modal('Cámara del celular',
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<div class="pairCard"><span role="status" id="pairInfo"></span><b id="pairCode"></b>'+
    // Construye el botón con su acción. Operaciones btn('confirm_phone', 'Conectar', 'primary').
    '<div id="pairAnswer"><input id="phoneDigits" aria-label="Número del celular" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="0000">'+btn('confirm_phone','Conectar','primary')+'</div></div>'+
    // Construye el botón con su acción. Operaciones btn('wifi', 'Recibir por Wi-Fi', 'primary').
    '<div id="pairOptions"><div class="stack">'+btn('wifi','Recibir por Wi-Fi','primary')+
    // Construye el botón con su acción. Operaciones btn('bt', 'Recibir por Bluetooth').
    '<details><summary>Recibir por Bluetooth</summary><div class="stack"><label>Puerto entrante <input id="port" placeholder="COM5" maxlength="6"></label>'+btn('bt','Recibir por Bluetooth')+'</div></details>'+
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<label class="row"><input type="checkbox" id="safe"> Solo simular gestos, sin controlar Windows</label>'+
    // Construye el botón con su acción. Operaciones mouseModes() · btn('cancel_phone', 'Cancelar conexión').
    mouseModes()+'</div></div><div id="pairCancel">'+btn('cancel_phone','Cancelar conexión')+'</div>'+
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<details><summary>Mi PC no aparece en la lista</summary>En Android, pulsa IP manual y usa la dirección Wi-Fi del PC.<p id="ipList"></p></details>'+
    // Añade al HTML del componente los elementos que se ven en esta plantilla.
    '<small>El celular vinculado verá el título de la ventana activa mientras uses la cámara.</small>')
  // Operaciones update().
  update()
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='cancel_phone'&&state.s.camera==='starting'» antes de entrar en esta rama. Encola la intención
 // para el motor nativo. Operaciones send('camera').
 if(op==='cancel_phone'&&state.s.camera==='starting')send('camera')
 // Evalúa «op==='confirm_phone'» antes de entrar en esta rama.
 if(op==='confirm_phone'){
  // Asocia «code» con «$('phoneDigits').value.trim()». Operaciones $('phoneDigits').value.trim() ·
  // $('phoneDigits').
  const code=$('phoneDigits').value.trim()
  // Evalúa «!/^[0-9]{4}$/.test(code)» antes de entrar en esta rama. Devuelve «set('pairInfo','Escribe las
  // cuatro cifras del celular.')». Operaciones /^[0-9]{4}$/.test(code) · set('pairInfo', 'Escribe las cuatro
  // cifras del celular.').
  if(!/^[0-9]{4}$/.test(code))return set('pairInfo','Escribe las cuatro cifras del celular.')
  // Encola la intención para el motor nativo. Operaciones send('confirm_phone', code).
  send('confirm_phone',code)
  // Actualiza «$('phoneDigits').value» a partir de «''». Operaciones $('phoneDigits').
  $('phoneDigits').value=''
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='wifi'||op==='bt'» antes de entrar en esta rama.
 if(op==='wifi'||op==='bt'){
  // Asocia «src» con «op==='wifi'?'wifi':$('port').value.trim().toUpperCase()». Escoge la alternativa según
  // «op==='wifi'». Operaciones $('port').value.trim().toUpperCase() · $('port').value.trim() · $('port').
  const src=op==='wifi'?'wifi':$('port').value.trim().toUpperCase()
  // Evalúa «src!=='wifi'&&!/^COM[1-9][0-9]{0,2}$/.test(src)» antes de entrar en esta rama. Devuelve
  // «set('pairInfo','Puerto inválido')». Operaciones /^COM[1-9][0-9]{0,2}$/.test(src) · set('pairInfo',
  // 'Puerto inválido').
  if(src!=='wifi'&&!/^COM[1-9][0-9]{0,2}$/.test(src))return set('pairInfo','Puerto inválido')
  // Encola la intención para el motor nativo. Define el campo «source». Define el campo «test». Operaciones
  // send('phone', {source:src,test:$('safe').checked}) · $('safe').
  send('phone',{source:src,test:$('safe').checked})
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='settings'» antes de entrar en esta rama. Operaciones settings().
 if(op==='settings')settings()
 // Evalúa «op==='lock_options'» antes de entrar en esta rama. Operaciones lockOptions().
 if(op==='lock_options')lockOptions()
 // Evalúa «op==='signin'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('signin', v).
 if(op==='signin')send('signin',v)
 // Evalúa «op==='dismiss'» antes de entrar en esta rama. Cierra la vista o diálogo. Operaciones
 // $('modal').close() · $('modal').
 if(op==='dismiss')$('modal').close()
 // Evalúa «op==='center'» antes de entrar en esta rama. Define el campo «area_x». Operaciones
 // changeCfg({area_x:.5,area_y:.5}).
 if(op==='center')changeCfg({area_x:.5,area_y:.5})
 // Evalúa «op==='typing'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('typing', !state.typing).
 if(op==='typing')send('typing',!state.typing)
 // Evalúa «op==='erase'» antes de entrar en esta rama.
 if(op==='erase'){
  // Asocia «t» con «$('editor')». Asocia «a» con «t.selectionStart». Operaciones $('editor').
  const t=$('editor');let a=t.selectionStart,b=t.selectionEnd
  // Evalúa «a===b» antes de entrar en esta rama. Actualiza «a» a partir de «Math.max(0,a-1)». Operaciones
  // Math.max(0, a-1).
  if(a===b)a=Math.max(0,a-1)
  // Actualiza «writing» a partir de «t.value». Operaciones t.setRangeText('', a, b, 'end') · count() ·
  // t.focus().
  t.setRangeText('',a,b,'end');writing=t.value;count();t.focus()
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='copy'» antes de entrar en esta rama.
 if(op==='copy'){
  // Asocia «t» con «$('editor')». Lleva el foco al control. Operaciones $('editor') · t.focus() · t.select().
  const t=$('editor');t.focus();t.select()
  // Evalúa «!document.execCommand('copy')» antes de entrar en esta rama. Operaciones
  // document.execCommand('copy') · alert('Copia la selección con Ctrl + C.').
  if(!document.execCommand('copy'))alert('Copia la selección con Ctrl + C.')
  // Operaciones t.setSelectionRange(t.value.length, t.value.length).
  t.setSelectionRange(t.value.length,t.value.length)
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='read'&&writing» antes de entrar en esta rama.
 if(op==='read'&&writing){
  // Evalúa «!window.speechSynthesis» antes de entrar en esta rama. Devuelve «alert('Esta vista no tiene voz
  // instalada.')». Operaciones alert('Esta vista no tiene voz instalada.').
  if(!window.speechSynthesis)return alert('Esta vista no tiene voz instalada.')
  // Asocia «u» con «new SpeechSynthesisUtterance(writing)». Actualiza «u.lang» a partir de «'es-CO'».
  // Operaciones speechSynthesis.cancel() · SpeechSynthesisUtterance(writing) · speechSynthesis.speak(u).
  speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(writing);u.lang='es-CO';speechSynthesis.speak(u)
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='commands'» antes de entrar en esta rama. Escoge la alternativa según
 // «state.cfg.dominant==='right'». Operaciones modal('Ctrl gestual', '<p>Haz la V con la
 // '+(state.cfg.dominant…) · shortcuts().
 if(op==='commands')modal('Ctrl gestual','<p>Haz la V con la '+(state.cfg.dominant==='right'?'izquierda':'derecha')+'. Separa índice y medio, dobla anular y meñique. Muestra la letra con la otra mano, sin cruzarlas. Suelta la V antes del siguiente comando.</p><div class="row wrap">'+shortcuts()+'</div><p>En oculto, V + M o Ctrl + Alt + 1 recupera el mouse. V + D vuelve a Multimedia. En Multimedia, junta pulgar y meñique de cualquiera de las dos manos para cambiar entre Niveles, Flechas y Reproductor.</p><p>Ctrl + Alt + V muestra la ventana. Ctrl + Alt + 0 pausa las acciones. Ctrl + Alt + V recupera la ventana.</p>')
 // Evalúa «op==='report'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('clear_files') · modal('Comunidad', '<select id="cat">'+['Reseña','Corrección…) · btn('attach',
 // 'Adjuntar') · btn('clear_files', 'Quitar archivos') · btn('draft', 'Guardar local') · btn('github', 'Abrir
 // en GitHub', 'primary').
 if(op==='report'){send('clear_files');modal('Comunidad','<select id="cat">'+['Reseña','Corrección de reconocimiento','Soporte de entrenamiento','Sugerencia','Reporte de bug'].map(c=>'<option>'+c+'</option>').join('')+'</select><input id="subject" type="text" maxlength="120" placeholder="Título"><textarea id="desc" rows="5" maxlength="5000" placeholder="Describe lo que ocurrió"></textarea><div class="row">'+btn('attach','Adjuntar')+btn('clear_files','Quitar archivos')+'</div><small id="files">Sin adjuntos</small><small>Solo el borrador local guarda archivos. GitHub recibe título y texto. No incluyas datos privados.</small><div class="row">'+btn('draft','Guardar local')+btn('github','Abrir en GitHub','primary')+'</div>')
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='attach'||op==='clear_files'» antes de entrar en esta rama. Encola la intención para el motor
 // nativo. Operaciones send(op).
 if(op==='attach'||op==='clear_files')send(op)
 // Evalúa «op==='draft'||op==='github'» antes de entrar en esta rama.
 if(op==='draft'||op==='github'){
  // Evalúa «!$('subject').value.trim()||!$('desc').value.trim()» antes de entrar en esta rama. Operaciones
  // $('subject').value.trim() · $('subject') · $('desc').value.trim() · $('desc') · alert('Completa el título
  // y la descripción.').
  if(!$('subject').value.trim()||!$('desc').value.trim())return alert('Completa el título y la descripción.')
  // Encola la intención para el motor nativo. Define el campo «title». Operaciones send('report',
  // {title:$('subject').value,details:$('desc…) · $('subject') · $('desc') · $('cat') · $('modal').close() ·
  // $('modal').
  send('report',{title:$('subject').value,details:$('desc').value,category:$('cat').value,github:op==='github'});$('modal').close()
 // Cierra la estructura abierta en las líneas anteriores.
 }
 // Evalúa «op==='stl'» antes de entrar en esta rama. Encola la intención para el motor nativo. Operaciones
 // send('cad', true) · modal('Visor STL', '<input id="mesh" type="file" accept=".st…).
 if(op==='stl'){send('cad',true);modal('Visor STL','<input id="mesh" type="file" accept=".stl"><canvas id="model" width="880" height="570"></canvas><p id="meshInfo">Arrastra o junta índice y pulgar para girar. Rueda para acercar.</p>')
  // $('modal').onclose — Al cerrar el visor se anula su función de giro para no seguir procesando movimientos
  // sobre una malla antigua. Operaciones $('modal') · send('cad', false).
  // Sin parámetros explícitos.
  // Llamadas posibles → send, $.
  // No retorna un valor explícito. Al terminar devuelve undefined.
  $('modal').onclose=()=>{rotateModel=null;send('cad',false);$('modal').onclose=null}
 // Cierra la estructura abierta en las líneas anteriores.
 }
// Cierra la estructura abierta en las líneas anteriores.
})
// loadMesh — Lee la geometría STL elegida y prepara una vista escalada.
// Parámetros → file → archivo de malla seleccionado.
// Llamadas posibles → Error, DataView, file.arrayBuffer, d.getUint32, Math.ceil, faces.push, Array.from, new
// TextDecoder().decode, TextDecoder, re.exec, v.push, match.slice(1).map, match.slice, faces.filter,
// faces.flat().every, faces.flat, $, c.getContext, lo.map, faces.forEach, Math.max, hi.map, Number.isFinite,
// set, draw.
// Devuelve una promesa que se resuelve con undefined.
async function loadMesh(file){
 // Evalúa «file.size>52428800» antes de entrar en esta rama. Comunica el error «Error()». Operaciones Error().
 if(file.size>52428800)throw Error()
 // Asocia «d» con «new DataView(await file.arrayBuffer())». Asocia «n» con
 // «d.byteLength>=84?d.getUint32(80,true):0». Espera el resultado de «file.arrayBuffer()». Operaciones
 // DataView(await file.arrayBuffer()) · file.arrayBuffer() · d.getUint32(80, true).
 const d=new DataView(await file.arrayBuffer()),n=d.byteLength>=84?d.getUint32(80,true):0
 // Asocia «faces» con «[]».
 let faces=[]
 // Evalúa «n&&84+n*50===d.byteLength» antes de entrar en esta rama.
 if(n&&84+n*50===d.byteLength){
  // Recorre los elementos en el orden del bucle. Asocia «i» con «0». Actualiza «i» a partir de
  // «Math.ceil(n/2200)». Combina el valor anterior de «i» con «Math.ceil(n/2200)» mediante +=. Operaciones
  // Math.ceil(n/2200) · faces.push(Array.from({length:9},(_,j)=>d.getFloat32…) · Array.from({length:9},
  // función de respuesta) · d.getFloat32(96+i*50+j*4, true).
  for(let i=0;i<n;i+=Math.ceil(n/2200))faces.push(Array.from({length:9},(_,j)=>d.getFloat32(96+i*50+j*4,true)))
 // Sigue esta alternativa si no se tomó la rama anterior.
 }else{
  // Asocia «text» con «new TextDecoder().decode(d)». Asocia «re» con
  // «/vertex\s+([-+.eE\d]+)\s+([-+.eE\d]+)\s+([-+.eE\d]+)/ig». Operaciones new TextDecoder().decode(d) ·
  // TextDecoder().
  const text=new TextDecoder().decode(d),re=/vertex\s+([-+.eE\d]+)\s+([-+.eE\d]+)\s+([-+.eE\d]+)/ig
  // Asocia «v» con «[]». Reserva el nombre «match».
  let v=[],match
  // Entra en la rama si se cumple «v.length===9». Actualiza «match» a partir de «re.exec(text)». Añade un
  // elemento a la lista. Operaciones re.exec(text) · v.push(...match.slice(1).map(Number)) ·
  // match.slice(1).map(Number) · match.slice(1) · faces.push(v).
  while((match=re.exec(text))){v.push(...match.slice(1).map(Number));if(v.length===9){faces.push(v);v=[]}}
  // Actualiza «faces» a partir de «faces.filter((_,i)=>i%Math.ceil(faces.length/2200)===0)». Conserva los
  // elementos que pasan la condición. Operaciones faces.filter(función de respuesta) ·
  // Math.ceil(faces.length/2200).
  faces=faces.filter((_,i)=>i%Math.ceil(faces.length/2200)===0)
 // Cierra el bloque o la expresión de loadMesh.
 }
 // Evalúa «!faces.length||!faces.flat().every(Number.isFinite)» antes de entrar en esta rama. Operaciones
 // faces.flat().every(Number.isFinite) · faces.flat() · Error().
 if(!faces.length||!faces.flat().every(Number.isFinite))throw Error()
 // Asocia «c» con «$('model')». Asocia «ctx» con «c.getContext('2d')». Operaciones $('model') ·
 // c.getContext('2d') · lo.map(función de respuesta).
 const c=$('model'),ctx=c.getContext('2d'),lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x)
 // Aplica la función a cada entrada. Aplica la función a cada entrada. Asocia «k» con «i%3». Operaciones
 // faces.forEach(función de respuesta) · f.forEach(función de respuesta) · Math.min(lo[k], v) ·
 // Math.max(hi[k], v).
 faces.forEach(f=>f.forEach((v,i)=>{let k=i%3;lo[k]=Math.min(lo[k],v);hi[k]=Math.max(hi[k],v)}))
 // Asocia «scale» con «430/Math.max(...hi.map((v,i)=>v-lo[i]))». Transforma cada elemento para construir una
 // lista nueva. Operaciones Math.max(...hi.map((v,i)=>v-lo[i])) · hi.map(función de respuesta).
 let scale=430/Math.max(...hi.map((v,i)=>v-lo[i])),a=.45,b=.37
 // Evalúa «!Number.isFinite(scale)» antes de entrar en esta rama. Comunica el error «Error()». Operaciones
 // Number.isFinite(scale) · Error().
 if(!Number.isFinite(scale))throw Error()
 // draw — Proyecta la malla con los ángulos actuales y pinta sus caras en el lienzo.
 // Sin parámetros explícitos.
 // Llamadas posibles → ctx.clearRect, ctx.beginPath, f.slice(i,i+3).map, f.slice, Math.cos, Math.sin,
 // ctx[i?'lineTo':'moveTo'], ctx.closePath, ctx.stroke.
 // No retorna un valor explícito. Al terminar devuelve undefined.
 function draw(){
  // Actualiza «ctx.strokeStyle» a partir de «'#b4a1ff'». Operaciones ctx.clearRect(0, 0, 880, 570) ·
  // ctx.beginPath().
  ctx.clearRect(0,0,880,570);ctx.beginPath();ctx.strokeStyle='#b4a1ff';ctx.lineWidth=1.4
  // Recorre los elementos en el orden del bucle. Reserva el nombre «f».
  for(const f of faces){
   // Recorre los elementos en el orden del bucle. Asocia «i» con «0». Actualiza «i» a partir de «3». Combina
   // el valor anterior de «i» con «3» mediante +=.
   for(let i=0;i<9;i+=3){
    // Asocia «[x,y,z]» con «f.slice(i,i+3).map((v,j)=>(v-(lo[j]+hi[j])/2)*scale)». Transforma cada elemento
    // para construir una lista nueva. Operaciones f.slice(i,i+3).map(función de respuesta) · f.slice(i, i+3).
    const [x,y,z]=f.slice(i,i+3).map((v,j)=>(v-(lo[j]+hi[j])/2)*scale)
    // Asocia «X» con «x*Math.cos(a)+z*Math.sin(a)». Operaciones Math.cos(a) · Math.sin(a) · Math.cos(b) ·
    // Math.sin(b).
    const X=x*Math.cos(a)+z*Math.sin(a),Y=y*Math.cos(b)-(z*Math.cos(a)-x*Math.sin(a))*Math.sin(b)
    // Escoge la alternativa según «i». Operaciones ctx[i?'lineTo':'moveTo'](440+X, 285-Y).
    ctx[i?'lineTo':'moveTo'](440+X,285-Y)
   // Cierra el bloque o la expresión de draw.
   }
   // Operaciones ctx.closePath().
   ctx.closePath()
  // Cierra el bloque o la expresión de draw.
  }
  // Operaciones ctx.stroke().
  ctx.stroke()
 // Cierra el bloque o la expresión de draw.
 }
 // rotateModel — Acumula los cambios de orientación de la malla y solicita un repintado. Operaciones draw().
 // Parámetros → dx → desplazamiento horizontal. dy → desplazamiento vertical.
 // Llamadas posibles → draw.
 // No retorna un valor explícito. Al terminar devuelve undefined.
 rotateModel=(dx,dy)=>{a+=dx;b+=dy;draw()}
 // c.onpointerdown — Registra la posición inicial para girar la malla con el puntero. Operaciones
 // c.setPointerCapture(e.pointerId).
 // Parámetros → e → evento de la interfaz.
 // Llamadas posibles → c.setPointerCapture.
 // Retornos con valor → c.setPointerCapture(e.pointerId).
 c.onpointerdown=e=>c.setPointerCapture(e.pointerId)
 // c.onpointermove — Convierte el arrastre sobre el lienzo en rotación. Operaciones draw().
 // Parámetros → e → evento de la interfaz.
 // Llamadas posibles → draw.
 // No retorna un valor explícito. Al terminar devuelve undefined.
 c.onpointermove=e=>{if(e.buttons){a+=e.movementX*.012;b+=e.movementY*.012;draw()}}
 // c.onwheel — Modifica la escala de la proyección al girar la rueda. Operaciones e.preventDefault() · draw().
 // Parámetros → e → evento de la interfaz.
 // Llamadas posibles → e.preventDefault, draw.
 // No retorna un valor explícito. Al terminar devuelve undefined.
 c.onwheel=e=>{e.preventDefault();scale*=e.deltaY>0?.9:1.1;draw()}
 // Actualiza el texto del indicador. Repinta la escena. Operaciones set('meshInfo', faces.length+' triángulos
 // visibles · arra…) · draw().
 set('meshInfo',faces.length+' triángulos visibles · arrastra o haz pinza para girar');draw()
// Cierra el bloque o la expresión de loadMesh.
}
// boot — Notifica al puente que esta ventana ya puede recibir datos. Operaciones send('ready').
// Sin parámetros explícitos.
// Llamadas posibles → send.
// No retorna un valor explícito. Al terminar devuelve undefined.
function boot(){send('ready')}
// Evalúa «window.__TAURI__||window.pywebview?.api?.post» antes de entrar en esta rama. Operaciones boot().
if(window.__TAURI__||window.pywebview?.api?.post)boot()
// Prepara el comportamiento que se ejecuta cuando ocurre el evento «pywebviewready». Registra un controlador
// para cuando se produzca el evento. Define el campo «once». Operaciones
// window.addEventListener('pywebviewready', boot, {once:true}).
else window.addEventListener('pywebviewready',boot,{once:true})
