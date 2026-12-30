'use strict'
// Localiza el elemento por su identificador para actualizar solo el control requerido.
const $=id=>document.getElementById(id)
// La misma interfaz sirve para el panel principal y para las ventanas auxiliares. El anfitrión
// indica el papel al crearlas.
const role=window.VC_ROLE||document.documentElement.dataset.role
document.documentElement.dataset.role=role
const names={mouse:'Mouse',multimedia:'Multimedia',keyboard:'Teclado',lsc:'LSC'}
const help={mouse:'Cursor, clics y dibujo',multimedia:'Brillo, volumen y reproducción',keyboard:'Teclado en pantalla',lsc:'Experimental · escritura por señas'}
// Devuelve la marca que recibe el logo desde la hoja de estilos.
const brandMark=()=>'<i class="brandMark" aria-hidden="true"></i>'
const symbols={
book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
cycle:'<path d="M4 8a9 9 0 0115-2l2 2m0-5v5h-5M20 16a9 9 0 01-15 2l-2-2m0 5v-5h5"/>',
logo:'<path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="4"/><path d="M3 7V3h4M17 21h4v-4"/>',
back:'<path d="M20 12H4m7-7-7 7 7 7"/>',right:'<path d="M4 12h16m-7-7 7 7-7 7"/>',
hide:'<path d="M3 3l18 18M10 5q7-1 12 7l-3 4M6 6l-4 6q7 11 16 6M10 10a3 3 0 004 4"/>',
keyboard:'<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M6 9h.3M10 9h.3M14 9h.3M18 9h.3M6 12h.3M10 12h.3M14 12h.3M18 12h.3M8 15h8"/>',
tablet:'<rect x="2" y="4" width="20" height="16" rx="3"/><path d="M9 12h6m-3-3v6"/>',
pen:'<path d="M15 5l4 4m-16 12 5-1L21 7a2 2 0 0 0-4-4L4 16l-1 5Z"/>',
eye:'<path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3.5"/>',
hand:'<path d="M7 12V6a1.5 1.5 0 0 1 3 0v4-6a1.5 1.5 0 0 1 3 0v6-5a1.5 1.5 0 0 1 3 0v6-3a1.5 1.5 0 0 1 3 0v7q0 7-6 7-4 0-6-3l-4-6q-1-3 2-2l2 2Z"/>',
camera:'<rect x="2" y="6" width="14" height="12" rx="3"/><path d="M16 10l6-3v10l-6-3"/>',
settings:'<path d="M3 6h6m4 0h8M3 12h11m4 0h3M3 18h3m4 0h11"/><circle cx="11" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
mouse:'<path d="M5 3l15 10-7 1 4 6-3 2-4-7-5 5Z"/>',
volume:'<path d="M3 9h4l5-4v14l-5-4H3Z M16 8q4 4 0 8M19 5q7 7 0 14"/>',
brightness:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5M18 18l1.5 1.5M5 19l1.5-1.5M18 6l1.5-1.5"/>',
play:'<path d="M7 4l13 8-13 8Z"/>',pause:'<path d="M8 5v14m8-14v14"/>',
prev:'<path d="M5 5v14M19 5L8 12l11 7Z"/>',next:'<path d="M19 5v14M5 5l11 7-11 7Z"/>',
close:'<path d="M6 6l12 12M6 18L18 6"/>',
cube:'<path d="M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10"/>',
report:'<path d="M4 4h16v13H9l-5 4zM8 9h8m-8 4h5"/>'
}
// Inserta la geometría del icono elegido dentro de un SVG reutilizable.
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+symbols[k]+'</svg>'
// Genera la ilustración de la tarjeta del modo indicado.
function art(k){
 // Convierte cada coordenada en un nodo circular del dibujo.
 const dots=pts=>pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="3.1" fill="#FDDD37" stroke="none"/>').join('')
 const pics={
 mouse:'<path d="M17 32V18h14m37 0h14v14M17 68v14h14m37 0h14V68" opacity=".65"/><path d="M33 29l42 26-19 4 11 18-10 5-10-19-13 13Z" fill="#414152" stroke="#414152"/><path d="M18 46h5M29 19l-4-5m22 9 2-7" stroke="#fff5bd" />',
 multimedia:[26,50,74].map((x,i)=>'<path d="M'+x+' 18v64" opacity=".55" stroke-width="5"/><path d="M'+x+' '+[53,32,64][i]+'V82" stroke-width="5"/><circle cx="'+x+'" cy="'+[53,32,64][i]+'" r="8" fill="'+(i===1?'#FDDD37':'#bdafff')+'" stroke="#414152"/>').join(''),
 keyboard:'<rect x="6" y="23" width="88" height="55" rx="10"/>'+[36,49].map(y=>[18,32,46,60,74].map(x=>'<path d="M'+x+' '+y+'h7" stroke-width="5"/>').join('')).join('')+'<path d="M34 64h32" stroke="#FDDD37" stroke-width="5"/>',
 lsc:'<path d="M42 88L25 68 14 48 23 44 37 56 31 21Q35 12 40 19L49 44 50 10Q56 4 60 12L61 44 69 18Q76 13 78 22L73 50 83 35Q91 31 92 40L84 69 72 88Z" fill="#9c8bee22"/><path opacity=".65" d="M42 88l-5-32 12-12h12l12 6 11 19m-35-25 6 37 6-37m-6 37 18-31M25 68l30 13"/>'+dots([[37,56],[49,44],[61,44],[73,50],[55,81],[25,68],[84,69],[55,11]])
 }
 return '<svg class="art" viewBox="0 0 100 100" aria-hidden="true">'+pics[k]+'</svg>'
}
let state,mode='',writing='',drag=null,rotateModel=null
let sendQueue=Promise.resolve()
// Pasa una orden y su valor al puente nativo para que Python decida si procede.
function send(op,v){
 const payload={op,v,role}
 sendQueue=sendQueue.then(()=>{
  if(window.__TAURI__)return window.__TAURI__.core.invoke('post',{payload})
  if(window.pywebview?.api)return window.pywebview.api.post(payload)
 }).catch(e=>{console.error(e);if($('message'))msg('No se pudo contactar el motor.')})
}
// Limita el valor entre un mínimo y un máximo antes de representarlo.
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
// Construye un botón con la acción que reconocerá el controlador de clics.
const btn=(action,text,cls='',title='')=>'<button type="button" data-act="'+action+'" class="'+cls+'" title="'+title+'">'+text+'</button>'
// Convierte los valores de configuración en opciones de un selector.
const choices=(k,values)=>'<select data-cfg="'+k+'">'+Object.entries(values).map(([v,t])=>'<option value="'+v+'" '+(state.cfg[k]===v?'selected':'')+'>'+t+'</option>').join('')+'</select>'
// Construye un deslizador con etiqueta, límites y paso.
const range=(k,label,a,b,step)=>'<label><span class="between">'+label+'<output id="'+k+'Val">'+state.cfg[k]+'</output></span><input data-cfg="'+k+'" type="range" min="'+a+'" max="'+b+'" step="'+step+'" value="'+state.cfg[k]+'"></label>'
// Crea la casilla asociada a una preferencia booleana.
const check=(k,label)=>'<label class="row"><input type="checkbox" data-cfg="'+k+'" '+(state.cfg[k]?'checked':'')+'>'+label+'</label>'
// Compone una cabecera con título, descripción y acción opcional.
function title(h,p,action=''){return '<div class="between title"><div><h1>'+h+'</h1><p>'+p+'</p></div>'+action+'</div>'}
// Filtra los modos según las funciones habilitadas en esta ejecución.
const availableModes=()=>Object.keys(names).filter(id=>id!=='lsc'||state.lsc_enabled!==false)
// Prepara el recordatorio de las letras disponibles para combinar con V.
const shortcuts=()=>['M Mouse','D Multimedia','T Teclado','L LSC','V Mostrar / ocultar','P Pausa'].filter(t=>t!=='L LSC'||state.lsc_enabled!==false).map(t=>'<span><kbd>'+t[0]+'</kbd> '+t.slice(2)+'</span>').join(' ')
// Construye las tarjetas del menú inicial.
function home(){
 return title('Configura tus controles','El mouse está activo aquí. En oculto usa V + M para apuntar, V + T para escribir y V + D para Multimedia.')+
 '<div class="tiles">'+availableModes().map((k,i)=>btn('mode:'+k,art(k)+'<span><b>'+names[k]+'</b><small>'+help[k]+'</small></span><span class="combo">V + '+('MDTL'[i])+'</span>','tile')).join('')+'</div>'
}
// Compone el panel de reconocimiento y el espacio donde se ve el texto escrito.
function lsc(){
 return title('Escritura LSC','Con la mano de control, cierra el puño para escribir y abre la palma para separar palabras.',btn('typing','Activar escritura','primary'))+
 '<div class="grid"><div class="panel"><textarea id="editor" aria-label="Texto LSC" placeholder="Activa la escritura para comenzar…" readonly></textarea><div class="between wrap"><small id="count"></small><div class="row">'+btn('erase','Borrar')+btn('copy','Copiar')+btn('read',icon('volume')+'Leer','primary')+'</div></div></div><div class="panel readout"><small>Seña estable</small><strong id="sign">—</strong><p id="gate"></p><small id="static"></small></div></div><p class="notice">Para volver al mouse, deja solo la palma de control abierta 2 s o pulsa Esc. Para repetir una letra, retira la mano que deletrea 1 s.</p>'
}
// Prepara los controles que corresponden al submodo multimedia.
function media(){
 return title('Multimedia','Elige el control que usarás al ocultar la app.','<div class="mediaModes">'+btn('media:levels','Niveles')+btn('media:arrows','Flechas')+btn('media:player','Reproductor')+'</div>')+
 '<div class="media">'+meter('brightness')+'<div class="center panel"><div id="zones"></div><p id="guide"></p><div class="row transport">'+btn('media:prev',icon('prev'),'','Anterior')+btn('media:play',icon('play'),'primary','Reproducir / pausar')+btn('media:next',icon('next'),'','Siguiente')+'</div></div>'+meter('volume')+'</div><p class="notice" id="hardware"></p><div class="between wrap lockMedia">'+check('lock_media','Mantener la cámara para Multimedia con Win + L')+btn('lock_options','Bloqueo e inicio de sesión')+'</div><p class="notice">Junta pulgar y meñique de una mano. Mantén un instante y separa para repetir. En oculto, Flechas y Reproductor reservan las manos. V + M recupera el mouse y V + T abre el teclado.</p>'
}
// Construye las opciones de movimiento de cursor de la interfaz.
function mouseModes(){
 return '<div class="mouseModes" role="group" aria-label="Modo de mouse">'+
  btn('backend:normal',icon('mouse')+'Lineal','','Mantén para arrastrar y vuelve al último punto')+
  btn('backend:tablet',icon('tablet')+'Tableta','','Ir al punto de la mano sin hacer clic')+
  btn('backend:ink',icon('pen')+'Dibujo','','Posición absoluta y trazo continuo')+'</div>'
}
// Hace coincidir la selección visual del puntero con las preferencias recibidas.
function syncMouseModes(){
 const backend=state.cfg.mouse_backend
 for(const el of document.querySelectorAll('.mouseModes [data-act]')){
  el.setAttribute('aria-pressed',String(el.dataset.act==='backend:'+backend))
 }
 const sensitivity=document.querySelector('[data-cfg=mouse_sensitivity]')
 if(sensitivity)sensitivity.disabled=backend!=='normal'
 set('backendHint',{
  normal:'Al volver al área, sigues desde el último punto. Sensibilidad 1 equivale a la escala del marco.',
  tablet:'Al volver, el cursor salta a la posición de tu mano sin hacer clic.',
  ink:state.cfg.pointer_mode==='palm'?'Cierra el puño izquierdo para trazar. Ábrelo para soltar.':'Mantén la pinza izquierda para trazar. Suéltala para terminar.'
 }[backend])
}
// Crea el área de calibración, las opciones del ratón y los contadores.
function mouse(){
 const meters=['left','right'].map((k,i)=>'<section class="meterClick '+k+'"><div class="between"><b>'+(i?'Derecha':'Izquierda')+'</b><strong id="count-'+k+'">0</strong></div><span id="shape-'+k+'"></span></section>').join('')
 const diagnostics='<div class="clickTest" id="clickTest" hidden><b id="clickState"></b>'+meters+
  '<div id="eventLog" role="status"></div>'+check('swap_hands','Invertir manos de la cámara')+'</div>'
 const controls='<div class="stack" id="mouseSettings">'+
  range('mouse_area','Área útil',.35,.9,.01)+range('mouse_sensitivity','Sensibilidad',.5,2.5,.05)+range('mouse_smoothing','Suavizado',0,.95,.05)+range('fps','FPS objetivo',15,90,5)+btn('center','Centrar área')+'</div>'
 return title('Mouse','El punto amarillo indica dónde apuntas. Arrastra el marco para ajustar el área.',btn('test_mouse','Ver clics','primary'))+
 '<div class="grid"><div class="stack"><div class="camera" id="cam"><img id="cameraPreview" alt="Vista local de las manos" hidden><div id="rect"><button id="grip" aria-label="Redimensionar"></button></div><i id="finger" hidden></i></div><small id="mouseGuide"></small></div><div class="panel mousePanel"><div class="between"><h2>Cursor</h2><div class="screen">'+icon('mouse')+'</div></div>'+mouseModes()+'<small id="backendHint"></small>'+controls+diagnostics+'</div></div><p class="notice" id="mouseInfo"></p>'
}
// Proyecta los datos del motor sobre el área visible y actualiza los indicadores de clic.
function updateMouse(s,controlLeft,poseName){
 const test=!!state.click_panel
 const preview=$('cameraPreview')
 const show=test&&!!s.preview
 preview.hidden=!show
 if(show&&preview.getAttribute('src')!==s.preview)preview.src=s.preview
 if(!show)preview.removeAttribute('src')
 $('mouseSettings').hidden=test
 $('clickTest').hidden=!test
 document.querySelector('[data-act=test_mouse]').textContent=state.testing?'Activar control real':test?'Ocultar clics':'Ver clics'
 set('clickState',state.testing?'Simulación · sin acciones en Windows':state.paused?'En pausa':s.camera==='on'?'Clics reales en Windows':'Cámara inactiva')
 const counts=s.clicks||{left:0,right:0}
 const last=counts.last==='right'?'derecho':'izquierdo'
 const left=controlLeft?s.control:s.main_pose, right=controlLeft?s.main_pose:s.control
 const p=s.point, cfg=state.cfg
 const checkBox=$('clickTest').querySelector('input')
 checkBox.checked=!!cfg.swap_hands
 const rect=$('rect').style
 const inside=p&&['left','top'].every((key,i)=>{
   const start=parseFloat(rect[key]),length=parseFloat(rect[i?'height':'width'])
   return p[i]*100>=start&&p[i]*100<=start+length
 })
 const lastLabel=s.pressed?'Botón '+(s.pressed==='left'?'izquierdo':'derecho')+' presionado':counts.last?'Último clic '+last:'Sin clics'
 for(const k of ['left','right']){
  set('count-'+k,String(counts[k]))
  set('shape-'+k,s.pressed===k?'Presionado':poseName(k==='left'?left:right))
  $('count-'+k).closest('section').classList.toggle('pressed',s.pressed===k)
  $('count-'+k).closest('section').classList.toggle('last',counts.last===k)
 }
 set('eventLog',state.paused?'En pausa':s.camera!=='on'?'Cámara inactiva':!p?'Muestra la mano que apunta':!inside?'Punto amarillo fuera del marco':lastLabel)
 if(test)set('mouseGuide',cfg.pointer_mode==='palm'?'Muestra solo la izquierda para verificar la etiqueta. Luego abre ambas manos y cierra un puño a la vez.':'Prueba las pinzas seleccionadas en Ajustes.')
 set('mouseInfo',test?(state.testing?'Simulación activada desde Celular. Pulsa Activar control real para enviar clics a Windows.':'Los contadores registran las acciones enviadas a Windows.'):
  lastLabel+' · Izquierdos '+counts.left+' · Derechos '+counts.right+'  ·  '+({normal:'Lineal · última posición',tablet:'Tableta · posición absoluta',ink:'Dibujo · trazo continuo'}[cfg.mouse_backend]))
}
// Construye los paneles de cámara y diagnóstico para inspeccionar qué reconoce el motor.
function livePanel(){
 const items=availableModes().map((id,i)=>
  btn('mode:'+id,icon(['mouse','volume','keyboard','hand'][i])+'<span>'+names[id]+'</span><kbd>V + '+('MDTL'[i])+'</kbd>','liveChoice')
 ).join('')
 return '<section id="livePanel" aria-label="Cámara en vivo" hidden>'+
  '<div class="liveLeft"><div id="liveFrame"><img id="liveVideo" alt="Cámara con los nodos y el lado de cada mano" hidden>'+
  '<span id="liveWaiting"></span><div id="liveArea" hidden></div><i id="livePoint" hidden></i>'+
  '<div id="liveThirds" hidden><span>←</span><span>Centro</span><span>→</span></div><div id="liveBadge"></div></div>'+
  '<div class="liveHands"><span id="liveLeft"></span><span id="liveRight"></span></div></div>'+
  '<div class="liveSide"><div class="between"><h2>Modo activo</h2><span id="liveMode"></span></div>'+
  '<div class="liveChoices">'+items+'</div>'+
  '<div class="liveSignal"><div class="between"><strong id="liveGesture"></strong><span id="livePct"></span></div>'+
  '<progress id="liveProgress" max="100" value="0" aria-label="Confirmación de gesto"></progress>'+
  '<small id="liveLast"></small></div>'+
  (mode==='mouse'?mouseModes():'')+
  '<div id="liveReadout"><b id="liveAction"></b><span id="liveDetail"></span>'+
  '<div class="row" id="liveTransport" hidden>'+btn('media:prev',icon('prev'),'','Anterior')+btn('media:play',icon('play'),'','Reproducir o pausar')+btn('media:next',icon('next'),'','Siguiente')+btn('media:toggle','Flechas')+'</div>'+
  '<button type="button" data-act="liveTyping" class="primary" hidden></button></div></div></section>'
}
// Resume el último atajo para distinguir el reconocimiento de la ejecución.
function shortcutSummary(last){
 if(!last)return 'Sin atajos confirmados'
 const name=last.key==='v'?(last.hidden?'Ocultar':'Mostrar'):last.key==='p'?(last.paused?'Pausa':'Reanudar'):
  last.key==='l'&&last.typing?'Escritura LSC':names[last.mode]||'Menú'
 return 'Último atajo · V + '+last.key.toUpperCase()+' → '+name
}
// Refleja postura, confianza disponible y última acción en el monitor de cámara.
function updateMonitor(s,left,poseName){
 const show=!!state.monitor, toggle=document.querySelector('[data-act=monitor]')
 toggle.disabled=!!state.click_panel||s.camera==='stopping'
 toggle.title=state.click_panel?'Cierra el panel de clics para ver la cámara':''
 toggle.setAttribute('aria-pressed',String(show))
 set('monitorText',show?'Cerrar vista':'Ver cámara')
 $('livePanel').hidden=!show
 document.querySelector('main').hidden=show&&mode!=='keyboard'
 $('app').classList.toggle('monitoring',show)
 const img=$('liveVideo')
 const visible=show&&s.camera==='on'&&!!s.preview
 img.hidden=!visible
 if(!visible)img.removeAttribute('src')
 if(!show)return
 if(visible&&img.getAttribute('src')!==s.preview)img.src=s.preview
 set('liveWaiting',visible?'':s.detail||({error:'No se pudo iniciar la cámara',off:'Cámara apagada',stopping:'Cerrando cámara…'}[s.camera]||'Conectando cámara…'))
 const active=names[mode]||'Menú',paused=state.paused
 set('liveMode',active)
 set('liveBadge',paused?'En pausa':s.camera==='on'?'Control activo · '+s.fps+' FPS':'Sin señal')
 document.querySelectorAll('.liveChoice').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.act==='mode:'+mode)))
 set('liveLeft','Izquierda · '+poseName(left?s.control:s.main_pose))
 set('liveRight','Derecha · '+poseName(left?s.main_pose:s.control))
 const writingNow=mode==='lsc'&&state.typing&&!paused
 const thirds=mode==='multimedia'
 $('liveThirds').hidden=!visible||!thirds
 $('liveThirds').dataset.nav=s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')
 const labels=s.sub==='player'&&!s.app_chord?['ANTERIOR','CENTRO','SIGUIENTE']:s.sub==='arrows'||s.app_chord?['← IZQ','CENTRO','DER →']:['BRILLO','CENTRO','VOLUMEN']
 $('liveThirds').querySelectorAll('span').forEach((el,i)=>el.textContent=labels[i])
 const point=visible&&!paused&&!s.ctrl&&!writingNow&&!thirds
 $('liveArea').hidden=!point
 $('livePoint').hidden=!point||!s.point
 const [w,h]=s.size||[640,480]
 $('liveFrame').style.aspectRatio=w+'/'+h
 if(point){
  positionArea($('liveArea'))
  if(s.point)Object.assign($('livePoint').style,{left:s.point[0]*100+'%',top:s.point[1]*100+'%'})
 }
 const key=(s.accepted&&state.last_shortcut?.key)||s.letter||s.candidate
 const available=s.camera==='on'
 const pinch=thirds&&available&&!paused&&!s.ctrl?s.pinch:null
 const pct=pinch?pinch.progress:s.ctrl?(s.accepted?100:s.progress||0):s.exit_progress||0
 set('liveGesture',!available?'Esperando cámara':s.ctrl?'V + '+(key||'…').toUpperCase()+(s.accepted?' · Confirmado':''):
  writingNow?(s.exit_progress!=null?'Volver al mouse':'Escritura LSC'):pinch?pinchText(pinch):thirds?'Pulgar y meñique · cambia de modo':'Haz la V con la '+(left?'izquierda':'derecha'))
 set('livePct',pinch||s.ctrl||s.exit_progress!=null?pct+'%':'')
 $('liveProgress').value=pct
 set('liveLast',shortcutSummary(state.last_shortcut))
 const actions={arrow_left:'Flecha ←',arrow_right:'Flecha →',tab_left:'Pestaña anterior',tab_right:'Pestaña siguiente',app_left:'Alt + Mayús + Tab',app_right:'Alt + Tab',left:'Clic izquierdo',right:'Clic derecho',drag:'Arrastre',release:'Soltar',scrollUp:'Desplazar arriba',scrollDown:'Desplazar abajo',next:'Siguiente pista',prev:'Pista anterior',volume:'Volumen',brightness:'Brillo'}
 const clicks=s.clicks||{left:0,right:0}
 let action=s.pressed?(s.pressed==='left'?'Izquierdo presionado':'Derecho presionado'):actions[s.action]||'Cursor',detail='Clics · '+clicks.left+' izquierdos · '+clicks.right+' derechos'
 const typing=document.querySelector('[data-act=liveTyping]')
 typing.hidden=mode!=='lsc'||paused
 typing.disabled=!available
 typing.textContent=writingNow?'Detener escritura':'Activar escritura'
 $('liveTransport').hidden=mode!=='multimedia'||paused
 if(mode==='multimedia'){
  // Distingue un nivel desconocido de un nivel medido en cero.
  const pctText=k=>state.levels[k]==null?'—':state.levels[k]+'%'
  action=transportLabel[s.nav]||actions[s.nav]||actions[s.side]||(s.app_chord?'Cambiar programa':s.sub==='arrows'?'Flechas':s.sub==='player'?'Reproductor':'Niveles')
  detail=s.sub==='player'?'Izquierda · pista / Derecha · 10 s':s.sub==='arrows'?'Izquierda · flecha / Derecha · pestaña':'Brillo '+pctText('brightness')+' · Volumen '+pctText('volume')
  $('liveTransport').lastElementChild.textContent=s.sub==='arrows'?'Reproductor':s.sub==='player'?'Niveles':'Flechas'
 }else if(mode==='lsc'){
  action='Seña · '+(s.ctrl?'—':s.letter||'—').toUpperCase()+'   ·   '+(s.frames||0)+'/6'
  detail=writingNow?(s.exit_progress!=null?$('gate').textContent:writing.slice(-50)||$('gate').textContent):'Vista previa · '+(s.static||'—').toUpperCase()
 }else if(mode==='keyboard'){
  action=actions[s.action]||'Teclado activo'
  detail=sample.slice(-45)||'Usa el teclado de abajo'
 }else if(mode==='home'){
  action='Control del menú'
  detail='V + V oculta la app · V + P pausa'
 }
 if(paused){action='Acciones en pausa';detail='V + P para reanudar'}
 if(s.ctrl){action=s.accepted?'Suelta la V':s.letter?'Mantén el gesto':'Muestra una letra con la otra mano';detail='V + V oculta la app · V + P pausa'}
 set('liveAction',available?action:'Cámara')
 set('liveDetail',s.detail||(!available?'Inicia la cámara para ver las manos':detail))
}

// Arma la estructura común de la ventana y los accesos a los paneles.
function shell(){
 return '<header><div class="row brand">'+(mode==='home'?brandMark()+'<div>Visual <span>Control</span></div>':btn('mode:home',icon('back')+'Volver','plain'))+'</div><div class="row"><span id="status" class="status topstatus"></span>'+btn('guide',icon('book')+'<span>Guía</span>','helpBtn','Cómo se usa')+btn('monitor',icon('eye')+'<span id="monitorText">Ver cámara</span>')+btn('camera',icon('camera')+'Iniciar cámara','primary')+btn('settings',icon('settings'),'icon','Ajustes')+btn('hide',icon('hide')+'<span>Modo oculto</span>','hideBtn','Modo oculto · V + V')+'</div></header><section aria-live="polite" id="updateBanner" hidden></section>'+livePanel()+'<main>'+({home,mouse,multimedia:media,keyboard,lsc}[mode])()+
 '<div class="handstate" id="hands" hidden><span id="controlhand"></span><span id="primaryhand"></span></div><p id="detail" class="notice"></p></main><footer><div class="row">'+btn('phone','Celular')+btn('commands','V · Atajos','plain')+btn('stl',icon('cube')+'STL','plain')+btn('report',icon('report')+'Comunidad','plain')+'</div><div class="row"><small class="sub" id="recovery">Ctrl + Alt + V · Mostrar</small>'+btn('pause','Pausar')+'</div></footer><dialog id="modal"></dialog><div id="message" hidden></div><div id="ctrl" hidden></div>'
}
// Escoge el contenido según el papel de la ventana y el modo seleccionado.
function render(){
 if(role==='main'){
  const pairing=$('pairInfo')&&$('modal').open?$('modal'):null
  if(pairing)pairing.close()
  $('app').innerHTML=shell()
  if(pairing){$('modal').replaceWith(pairing);pairing.showModal()}
  if(mode==='keyboard'){$('sample').value=sample;$('sample').focus({preventScroll:true})}
  if(mode==='lsc'){$('editor').value=writing;count()}
 }else{
  $('app').className='floating'
  if(role==='keyboard')renderKeyboard()
  else if(role==='navigation')renderNavigation()
  else if(role==='shortcuts')renderShortcuts()
  else $('app').innerHTML=meter(role)
 }
}
// Cambia el texto del control solo cuando su valor difiere para evitar trabajo visual
// innecesario.
function set(id,t){if($(id)&&$(id).textContent!==t)$(id).textContent=t}
// Actualiza el contador de caracteres de la composición.
function count(){set('count',writing.length+' caracteres')}
// Publica un aviso breve en la zona de mensajes.
function msg(t){set('message',t);if($('message'))$('message').hidden=!t}
const transportLabel={play:'Reproducir / pausar',next:'Siguiente pista',prev:'Pista anterior',rewind:'−10 s',forward:'+10 s'}
// Actualiza la selección de sesiones de reproducción del sistema.
function updateSources(){
 const sel=$('source')
 if(!sel)return
 const p=state.player||{sources:[],source:''}
 const ids=[...new Set([...p.sources,p.source].filter(Boolean))]
 const sig=JSON.stringify(ids)
 if(sel.dataset.ids!==sig){
  sel.dataset.ids=sig
  sel.replaceChildren(new Option('Automático · Windows',''))
  for(const id of ids)sel.add(new Option(id,id))
 }
 if(sel.value!==p.source)sel.value=p.source
}
document.addEventListener('change',e=>{
 if(e.target.id==='source')send('player_source',e.target.value)
})
// Aplica al documento los datos recibidos del motor sin reconstruir toda la vista cada
// fotograma.
function update(){
 const s=state.s
 if(role==='navigation'){updateNavigation();return}
 if($('pairInfo')){
  const waiting=s.camera==='starting', step=s.pair
  $('pairOptions').hidden=waiting
  $('pairCancel').hidden=!waiting
  $('pairAnswer').hidden=step!=='phone'
  set('ipList',state.addresses.join(' · ')||'Consulta la IPv4 de Wi-Fi en Windows')
  set('pairCode',s.code||'')
  set('pairInfo',step==='pc'?'1 de 2 · Escribe este número en el celular':
    step==='phone'?'2 de 2 · Escribe aquí el número del celular':
    step==='ready'?'Abriendo cámara…':waiting?'En el celular, toca el nombre de este PC.':
    s.camera==='on'?'Celular conectado':s.detail||'Conecta ambos equipos a la misma red Wi-Fi.')
  if(step==='phone'&&$('pairAnswer').dataset.step!=='phone'){
    $('phoneDigits').value=''
    $('phoneDigits').focus()
  }
  $('pairAnswer').dataset.step=step||''
  if(s.camera==='on'&&$('modal').open)$('modal').close()
 }
 const left=state.cfg.dominant==='right'
 const ctrlName=left?'Izquierda':'Derecha', primaryName=left?'Derecha':'Izquierda'
 const palm=state.cfg.pointer_mode==='palm'
 const writing=mode==='lsc'&&state.typing&&!state.paused
 // Traduce las etiquetas internas de postura al texto que se muestra al usuario.
 const poseName=g=>({sign:'deletreando',palm:'palma abierta',fist:'puño',v:'V',other:'visible'}[g]||'sin detectar')
 const command=(s.letter||s.candidate||'…').toUpperCase()
 const progress=s.accepted?'Listo · suelta la V':s.letter?(s.progress||0)+'%':s.candidate?'Sin atajo':'Muestra la letra'
 const feedback='V + '+command+' · '+progress
 if(['brightness','volume'].includes(role)&&$('app').dataset.sub!==s.sub){
  $('app').dataset.sub=s.sub||'levels'
  $('app').innerHTML=meter(role)
 }
 if(role==='keyboard'&&state.folded)return
 if(role==='keyboard'){
  set('cursorMode',({normal:'Lineal',tablet:'Tableta',ink:'Dibujo'})[state.cfg.mouse_backend])
  set('dockMove',state.dock==='top'?'Mover abajo':'Mover arriba')
  set('keyboardNote',state.message||(state.cfg.keyboard_auto?'Haz clic fuera para volver al mouse. Otro clic en un campo abre el teclado.':'Pulsa la pestaña o usa V + T para volver a abrir el teclado.'))
 }
 if(role==='shortcuts')set('feedback',s.ctrl?(s.detail||feedback):'Ctrl + Alt + V no disponible')
 if(role==='main'){
  refreshUpdates()
  let live=s.camera==='on',cam=document.querySelector('[data-act=camera]')
  const label=live?'Detener cámara':s.camera==='starting'?'Cancelar':s.camera==='stopping'?'Cerrando…':'Iniciar cámara'
  if(cam.textContent!==label)cam.innerHTML=icon('camera')+label
  cam.classList.toggle('primary',!live);cam.disabled=s.camera==='stopping'
  set('status',live?s.fps+' FPS · '+s.hands+' manos':'Cámara apagada')
  $('status').classList.toggle('live',live)
  $('hands').hidden=!live
  const pointing=palm&&!writing&&!s.ctrl
  set('controlhand',pointing?'Izquierda · cursor · '+poseName(left?s.control:s.main_pose):
    'Control · '+ctrlName+' · '+(writing&&!s.control?'esperando puño o palma':poseName(s.control)))
  set('primaryhand',pointing?'Derecha · clic derecho · '+poseName(left?s.main_pose:s.control):
    (writing?'LSC':'Principal')+' · '+primaryName+' · '+poseName(s.main_pose))
  if(mode==='multimedia'&&s.sub==='levels'&&!s.ctrl){
   set('controlhand',s.side==='volume'?'Izquierda · confirmar':'Izquierda · brillo')
   set('primaryhand',s.side==='brightness'?'Derecha · confirmar':'Derecha · volumen')
  }
  set('recovery',writing?'Esc · Volver al mouse':state.hotkey?'Ctrl + Alt + V · Mostrar':'V + V · Mostrar')
  set('mouseGuide',palm&&state.cfg.mouse_backend==='ink'?'Apunta con la palma izquierda. Mantén cerrado el puño izquierdo para dibujar. El derecho hace clic derecho.':palm?'Cierra un puño para presionar. Mueve la izquierda para arrastrar y abre el puño para soltar.':'Apunta con el índice. Usa las pinzas configuradas en Ajustes.')
  set('detail',s.level_hint||s.detail||(mode==='lsc'&&s.model_source?'Entrenamiento exportado · '+s.model_source:''))
  $('ctrl').hidden=!s.ctrl||state.monitor
  if(s.ctrl)set('ctrl',feedback+'   ·   M Mouse   D Multimedia   T Teclado'+(state.lsc_enabled===false?'':'   L LSC')+'   V Ocultar   P Pausa')
  document.querySelector('[data-act=pause]').textContent=state.paused?'Reanudar':'Pausar'
  if(mode==='lsc'){
    const t=$('editor')
    const active=state.typing&&!state.paused
    if(t.readOnly===active){t.readOnly=!active;if(active){t.focus();t.setSelectionRange(t.value.length,t.value.length)}}
    document.querySelector('[data-act=typing]').textContent=active?'Detener escritura':'Activar escritura'
    set('sign',(s.ctrl?'—':s.letter||'—').toUpperCase())
    set('gate',!live?'Inicia la cámara':s.ctrl?'Atajo en curso':s.detail||(!active?'Mouse activo · vista previa':!s.main_pose?'Muestra la mano '+primaryName.toLowerCase():s.control==='fist'?'Puño · escribiendo':s.control==='palm'?'Palma · espacio':'Cierra la mano '+ctrlName.toLowerCase()))
    if(active&&s.exit_progress!=null)set('gate','Volver al mouse · '+s.exit_progress+'%')
    const route=s.route==='temporal'?'Modelo temporal':s.route==='static'?'Modelo estático':'Vista previa'
    set('static',s.ctrl||!live||s.detail?'':route+' · '+(s.frames||0)+'/6 cuadros'+(!s.route&&s.static?' · '+s.static.toUpperCase():''))
  }
  if(mode==='mouse'&&!state.monitor){paint();updateMouse(s,left,poseName)}
  if(mode==='multimedia'){
   const sub=s.sub||'levels',arrows=sub==='arrows',player=sub==='player'
   const z=$('zones')
   if(z.dataset.sub!==sub){
    z.dataset.sub=sub;z.className=arrows?'zones':player?'sourcePanel':''
    z.innerHTML=arrows?btn('media:arrow_left',icon('back')+'Izquierda')+'<span class="zoneCenter">Centro</span>'+btn('media:arrow_right',icon('right')+'Derecha'):player?
      '<div class="row"><select id="source" aria-label="Reproductor"></select>'+btn('media:list','Actualizar')+'</div><div class="row seek">'+btn('media:rewind','−10 s')+btn('media:forward','+10 s')+'</div>':art('multimedia')
    for(const b of document.querySelectorAll('.mediaModes button'))b.setAttribute('aria-pressed',String(b.dataset.act==='media:'+sub))
   }
   updateSources()
   z.dataset.nav=s.nav||''
   const move='En oculto, mueve la palma desde el centro. '
   const guide=player?move+'Izquierda para cambiar pista, derecha para saltar 10 s. Cierra la izquierda desde el centro para pausar o seguir.':
    arrows?move+'Izquierda para flechas, derecha para pestañas. Vuelve al centro para repetir.':
    s.side?'Separa para subir o acerca para bajar. Abre y cierra la '+(s.side==='brightness'?'derecha':'izquierda')+' para fijar. Retira la mano que ajusta para cancelar.':
    'Izquierda para brillo, derecha para volumen. En tu tercio lateral dobla los tres últimos dedos y ajusta con índice y pulgar. Confirma con el puño opuesto.'
   set('guide',s.pinch?pinchText(s.pinch)+' · '+s.pinch.progress+'%':guide)
   set('hardware',[...state.errors,player&&state.player?.error].filter(Boolean).join(' · '))
  }
  syncMouseModes()
  updateMonitor(s,left,poseName)
  msg(state.message)
 }
 for(const k of ['volume','brightness']){
  if(!$(k))continue
  $(k).dataset.nav=s.nav||''
  let val=state.levels[k],rail=$(k).querySelector('.rail')
  $(k).classList.toggle('hot',s.side===k)
  if(drag?.level===k)continue
  set(k+'Pct',val==null?'—':val+'%');rail.firstElementChild.style.height=(val||0)+'%'
  rail.setAttribute('aria-valuenow',val||0)
 }
}
// Recibe la respuesta del anfitrión y dirige los datos a la ventana que corresponde.
window.receive=d=>{
 if(d.closeGuide){document.getElementById('gestureGuide')?.close();return}
 if('signinStatus'in d){set('signinStatus',d.signinStatus);return}
 if('rotate'in d){if(rotateModel)rotateModel(...d.rotate);return}
 if('files'in d){set('files',d.files.join(' · ')||'Sin adjuntos');return}
 if('insert'in d){
  const t=$('editor')
  if(t&&state.typing&&!state.paused&&!$('modal').open){
   if(document.activeElement!==t)t.focus({preventScroll:true})
   t.setRangeText(d.insert,t.selectionStart,t.selectionEnd,'end');writing=t.value;count();if(state.monitor)set('liveDetail',writing.slice(-50));t.scrollTop=t.scrollHeight
  }
  return
 }
 if(mode!==d.mode)document.getElementById('gestureGuide')?.close()
 const sub=state?.s.sub
 state=d
 syncLockMedia()
 if((role==='keyboard'&&$('app').dataset.folded!==String(!!d.folded))||mode!==d.mode||!$('app').children.length||(['brightness','volume'].includes(role)&&sub!==d.s.sub)){mode=d.mode;render()}
 update()
}
// Ubica el rectángulo de control encima de la referencia visual.
function positionArea(rect){
 const cfg=drag?.patch?{...state.cfg,...drag.patch}:state.cfg
 const [w,h]=state.s.size||[640,480], [sw,sh]=state.s.screen||[screen.width,screen.height]
 const ww=cfg.mouse_area*Math.min(1,sw*h/(sh*w)),hh=ww*w*sh/(h*sw)
 Object.assign(rect.style,{width:ww*100+'%',height:hh*100+'%',left:(1-ww)*cfg.area_x*100+'%',top:(1-hh)*cfg.area_y*100+'%'})
}
// Actualiza la representación del área de movimiento.
function paint(){
 const cam=$('cam')
 if(!cam)return
 const [w,h]=state.s.size||[640,480], [sw,sh]=state.s.screen||[screen.width,screen.height]
 cam.style.aspectRatio=w+'/'+h
 positionArea($('rect'))
 const pt=state.s.point,pos=state.s.cursor
 $('finger').hidden=!pt
 if(pt)Object.assign($('finger').style,{left:pt[0]*100+'%',top:pt[1]*100+'%'})
 const box=document.querySelector('.screen');box.style.aspectRatio=sw+'/'+sh
 const ptr=box.firstElementChild
 ptr.style.visibility=pos?'visible':'hidden'
 if(pos)Object.assign(ptr.style,{left:pos[0]*90+'%',top:pos[1]*82+'%'})
}
// Sincroniza las opciones multimedia disponibles en el bloqueo.
function syncLockMedia(){
 document.querySelectorAll('[data-cfg="lock_media"]').forEach(c=>c.checked=!!state.cfg.lock_media)
}
// Reúne las preferencias modificadas y avisa al motor.
function changeCfg(data){
 // Se actualiza la copia local para pintar sin esperar al siguiente fotograma del motor.
 Object.assign(state.cfg,data)
 if("lock_media" in data)syncLockMedia()
 send('settings',data)
 if(mode==='mouse')paint()
}
// Convierte la posición vertical sobre una barra en un nivel de control.
function levelMove(e){
 const r=drag.el.getBoundingClientRect(),n=Math.round(clamp((r.bottom-e.clientY)/r.height,0,1)*100)
 drag.el.firstElementChild.style.height=n+'%';set(drag.level+'Pct',n+'%')
 if(n!==drag.last){send('multimedia',{key:drag.level,value:n});drag.last=n}
}
document.addEventListener('pointerdown',e=>{
 const tab=e.target.closest('.pullTab')
 if(tab){
  tab.setPointerCapture(e.pointerId)
  drag={tab,y:e.screenY}
  return
 }
 if(e.target.closest('[data-key]')||(role==='keyboard'&&e.target.closest('button')))e.preventDefault()
 const el=e.target.closest('.rail,#rect')
 if(!el)return
 if(el.classList.contains('rail')&&(state.s.side||e.button!==0))return
 el.setPointerCapture(e.pointerId)
 if(el.classList.contains('rail')){
  drag={el,level:el.dataset.level};levelMove(e)
 }else{
  drag={el,x:e.clientX,y:e.clientY,cfg:{...state.cfg},size:e.target.id==='grip',w:el.offsetWidth,h:el.offsetHeight}
 }
})
document.addEventListener('pointermove',e=>{
 if(!drag)return
 if(drag.tab){
  if(drag.y-e.screenY>12){drag=null;originButton=null;send('open_keyboard')}
  return
 }
 if(drag.level)return levelMove(e)
 const d=drag,dx=e.clientX-d.x,dy=e.clientY-d.y
 const cam=$('cam')
 if(!cam)return
 if(d.size){
  let a=clamp(d.cfg.mouse_area*(1+2*dx/d.w),.35,.9)
  a=Math.round(a*100)/100
  document.querySelector('[data-cfg=mouse_area]').value=a
  set('mouse_areaVal',a);d.patch={mouse_area:a}
 }else d.patch={area_x:clamp(d.cfg.area_x+dx/(cam.clientWidth-d.w),0,1),area_y:clamp(d.cfg.area_y+dy/(cam.clientHeight-d.h),0,1)}
 Object.assign(state.cfg,d.patch);paint()
})
// Reconfigurar el motor durante un arrastre liberaría el botón antes de tiempo.
for(const type of ['pointerup','pointercancel','lostpointercapture'])document.addEventListener(type,()=>{
 if(drag?.patch&&type==='pointerup')changeCfg(drag.patch)
 drag=null
})
document.addEventListener('input',e=>{
 const t=e.target
 if(t.id==='editor'){writing=t.value;count()}
 if(t.id==='sample')sample=t.value
 if(t.dataset.cfg&&t.type==='range'){
  set(t.dataset.cfg+'Val',t.value)
  if(t.dataset.cfg==='mouse_area'){state.cfg.mouse_area=+t.value;paint()}
 }
})
document.addEventListener('change',e=>{
 const t=e.target,k=t.dataset.cfg
 if(k)changeCfg({[k]:t.type==='checkbox'?t.checked:t.type==='range'?+t.value:t.value})
 if(k==='pointer_mode')$('pinchOptions').hidden=t.value==='palm'
 if(t.id==='mesh'&&t.files[0])loadMesh(t.files[0]).catch(()=>set('meshInfo','No se pudo leer el STL.'))
})
document.addEventListener('keydown',e=>{
 if(document.getElementById('gestureGuide')?.open)return
 if(e.key==='Enter'&&e.target.id==='phoneDigits'){e.preventDefault();document.querySelector('[data-act=confirm_phone]').click();return}
 if(e.key==='Escape'&&role==='main'&&mode==='lsc'&&state.typing&&!$('modal').open){
  e.preventDefault();send('typing',false);return
 }
 const k=e.target.dataset.level
 if(k&&['ArrowDown','ArrowUp'].includes(e.key)){
  e.preventDefault();send('multimedia',{key:k,value:(state.levels[k]||0)+(e.key==='ArrowUp'?5:-5)})
 }
})
// Abre un panel temporal con el contenido solicitado.
function modal(name,body){
 if(state.typing)send('typing',false)
 const m=$('modal')
 m.innerHTML='<div class="between"><h2>'+name+'</h2>'+btn('dismiss',icon('close'),'icon','Cerrar')+'</div><div class="stack">'+body+'</div>'
 m.showModal()
 syncMouseModes()
}
// Presenta las opciones de acceso y multimedia que admite Windows.
function lockOptions(){
 if($('modal').open)$('modal').close()
 modal('Bloqueo e inicio de sesión',
  check('lock_media','Multimedia con Win + L')+
  '<small>Con Multimedia y la cámara activos, la cámara seguirá encendida al bloquear. Cualquier persona a la vista podrá controlar la reproducción y los niveles. Requiere que el PC siga despierto.</small>'+
  '<div class="lockGuide"><p><b>Izquierda</b> · Abre la palma en el centro y muévela a un lado para cambiar de pista. Abre y cierra el puño para pausar o seguir.</p>'+
  '<p><b>Niveles</b> · Izquierda en su tercio para brillo y derecha en el suyo para volumen. Dobla los tres últimos dedos, varía la apertura de índice y pulgar y confirma cerrando la otra mano.</p></div>'+
  '<b>Desbloquear con Windows</b><small>Visual Control suspende el mouse y el teclado. Windows gestiona tu PIN. También puedes elegir Accesibilidad → Teclado en pantalla al iniciar sesión.</small>'+
  btn('signin:hello','Configurar Windows Hello facial')+
  '<small>Requiere cámara infrarroja compatible. Si la cámara está ocupada, desactiva Multimedia con Win + L.</small>'+
  '<div class="row wrap">'+btn('signin:try_voice','Probar Acceso por voz','primary')+btn('signin:voice','Ajustes de voz')+'</div>'+
  '<small>En Windows 11, configura la voz y activa su inicio antes de iniciar sesión. Di «Mostrar teclado» para ver las etiquetas numéricas.</small><small role="status" id="signinStatus"></small>')
}
// Reúne los controles de configuración y la consulta de actualizaciones.
function settings(){
 modal('Ajustes · '+state.version, '<section aria-live="polite" id="updatesSettings">'+updatePanel(true)+'</section>'+check('auto_updates','Buscar actualizaciones al abrir la app con Internet')+btn('lock_options','Bloqueo e inicio de sesión')+'<b>Modo de mouse</b>'+mouseModes()+check('swap_hands','Invertir manos de la cámara')+'<label>Mano principal para los atajos'+choices('dominant',{right:'Derecha',left:'Izquierda'})+'</label><label>Control del mouse'+choices('pointer_mode',{palm:'Palma izquierda y puños',index:'Índice y pinzas'})+'</label><label id="pinchOptions" '+(state.cfg.pointer_mode==='palm'?'hidden':'')+'>Clic izquierdo / derecho con el pulgar'+choices('clicks',{ring_middle:'Anular / medio',middle_ring:'Medio / anular',index_middle:'Índice / medio'})+'</label>'+range('fps','FPS objetivo',15,90,5)+range('hold_ms','Confirmar atajo (ms)',150,1200,50)+range('overlay_seconds','Ocultar barras tras (s)',1,10,1)+range('volume_step','Paso de brillo y volumen (%)',1,20,1)+'<label>Avisos de cambio de modo'+choices('feedback',{tone:'Tono',voice:'Voz de Windows',silent:'Silencio'})+'</label><small>Los cambios se guardan automáticamente en este equipo. En modo palma, cierra cada puño para hacer el clic de su lado.</small>')
}
// La captura de puntero puede dirigir el clic al botón inicial aun fuera de él.
let originButton=null,releasedButton=null
document.addEventListener('pointerdown',e=>{
 if(e.button!==0)return
 originButton=e.target.closest('button')
 releasedButton=null
},true)
document.addEventListener('pointerup',e=>{
 if(e.button===0)releasedButton=document.elementFromPoint(e.clientX,e.clientY)?.closest('button')
},true)
document.addEventListener('pointercancel',()=>{originButton=releasedButton=null})
document.addEventListener('click',e=>{
 const b=e.target.closest('button')
 if(!b)return
 if(e.detail>0&&(b!==originButton||b!==releasedButton)){
  e.preventDefault()
  return
 }
 if(b.hasAttribute('data-key'))return press(decodeURIComponent(b.dataset.key))
 const [op,v]=(b.dataset.act||'').split(':')
 if(op==='updates')send(op,v)
 if(op==='guide'){
  if(state.typing)send('typing',false)
  openGestureGuide(mode,state,send)
  return
 }
 if(op==='mode')send('mode',v)
 if(op==='monitor'){window.scrollTo(0,0);send('monitor',!state.monitor)}
 if(op==='liveTyping')send('typing',!state.typing)
 if(op==='test_mouse')send('test_mouse',!state.click_panel)
 if(op==='backend'){
  changeCfg({mouse_backend:v})
  syncMouseModes()
 }
 if(['camera','pause','hide','open_keyboard','fold_keyboard','move_keyboard'].includes(op))send(op)
 if(op==='media')send('multimedia',v)
 if(op==='phone'){
  if(['on','stopping'].includes(state.s.camera))return modal('Celular','<p>Detén primero la cámara activa.</p>')
  modal('Cámara del celular',
    '<div class="pairCard"><span role="status" id="pairInfo"></span><b id="pairCode"></b>'+
    '<div id="pairAnswer"><input id="phoneDigits" aria-label="Número del celular" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="0000">'+btn('confirm_phone','Conectar','primary')+'</div></div>'+
    '<div id="pairOptions"><div class="stack">'+btn('wifi','Recibir por Wi-Fi','primary')+
    '<details><summary>Recibir por Bluetooth</summary><div class="stack"><label>Puerto entrante <input id="port" placeholder="COM5" maxlength="6"></label>'+btn('bt','Recibir por Bluetooth')+'</div></details>'+
    '<label class="row"><input type="checkbox" id="safe"> Solo simular gestos, sin controlar Windows</label>'+
    mouseModes()+'</div></div><div id="pairCancel">'+btn('cancel_phone','Cancelar conexión')+'</div>'+
    '<details><summary>Mi PC no aparece en la lista</summary>En Android, pulsa IP manual y usa la dirección Wi-Fi del PC.<p id="ipList"></p></details>'+
    '<small>El celular vinculado verá el título de la ventana activa mientras uses la cámara.</small>')
  update()
 }
 if(op==='cancel_phone'&&state.s.camera==='starting')send('camera')
 if(op==='confirm_phone'){
  const code=$('phoneDigits').value.trim()
  if(!/^[0-9]{4}$/.test(code))return set('pairInfo','Escribe las cuatro cifras del celular.')
  send('confirm_phone',code)
  $('phoneDigits').value=''
 }
 if(op==='wifi'||op==='bt'){
  const src=op==='wifi'?'wifi':$('port').value.trim().toUpperCase()
  if(src!=='wifi'&&!/^COM[1-9][0-9]{0,2}$/.test(src))return set('pairInfo','Puerto inválido')
  send('phone',{source:src,test:$('safe').checked})
 }
 if(op==='settings')settings()
 if(op==='lock_options')lockOptions()
 if(op==='signin')send('signin',v)
 if(op==='dismiss')$('modal').close()
 if(op==='center')changeCfg({area_x:.5,area_y:.5})
 if(op==='typing')send('typing',!state.typing)
 if(op==='erase'){
  const t=$('editor');let a=t.selectionStart,b=t.selectionEnd
  if(a===b)a=Math.max(0,a-1)
  t.setRangeText('',a,b,'end');writing=t.value;count();t.focus()
 }
 if(op==='copy'){
  const t=$('editor');t.focus();t.select()
  if(!document.execCommand('copy'))alert('Copia la selección con Ctrl + C.')
  t.setSelectionRange(t.value.length,t.value.length)
 }
 if(op==='read'&&writing){
  if(!window.speechSynthesis)return alert('Esta vista no tiene voz instalada.')
  speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(writing);u.lang='es-CO';speechSynthesis.speak(u)
 }
 if(op==='commands')modal('Ctrl gestual','<p>Haz la V con la '+(state.cfg.dominant==='right'?'izquierda':'derecha')+'. Separa índice y medio, dobla anular y meñique. Muestra la letra con la otra mano, sin cruzarlas. Suelta la V antes del siguiente comando.</p><div class="row wrap">'+shortcuts()+'</div><p>En oculto, V + M o Ctrl + Alt + 1 recupera el mouse. V + D vuelve a Multimedia. En Multimedia, junta pulgar y meñique de cualquiera de las dos manos para cambiar entre Niveles, Flechas y Reproductor.</p><p>Ctrl + Alt + V muestra la ventana. Ctrl + Alt + 0 pausa las acciones. Ctrl + Alt + V recupera la ventana.</p>')
 if(op==='report'){send('clear_files');modal('Comunidad','<select id="cat">'+['Reseña','Corrección de reconocimiento','Soporte de entrenamiento','Sugerencia','Reporte de bug'].map(c=>'<option>'+c+'</option>').join('')+'</select><input id="subject" type="text" maxlength="120" placeholder="Título"><textarea id="desc" rows="5" maxlength="5000" placeholder="Describe lo que ocurrió"></textarea><div class="row">'+btn('attach','Adjuntar')+btn('clear_files','Quitar archivos')+'</div><small id="files">Sin adjuntos</small><small>Solo el borrador local guarda archivos. GitHub recibe título y texto. No incluyas datos privados.</small><div class="row">'+btn('draft','Guardar local')+btn('github','Abrir en GitHub','primary')+'</div>')
 }
 if(op==='attach'||op==='clear_files')send(op)
 if(op==='draft'||op==='github'){
  if(!$('subject').value.trim()||!$('desc').value.trim())return alert('Completa el título y la descripción.')
  send('report',{title:$('subject').value,details:$('desc').value,category:$('cat').value,github:op==='github'});$('modal').close()
 }
 if(op==='stl'){send('cad',true);modal('Visor STL','<input id="mesh" type="file" accept=".stl"><canvas id="model" width="880" height="570"></canvas><p id="meshInfo">Arrastra o junta índice y pulgar para girar. Rueda para acercar.</p>')
  // Al cerrar el visor se anula su función de giro para no seguir procesando movimientos sobre
  // una malla antigua.
  $('modal').onclose=()=>{rotateModel=null;send('cad',false);$('modal').onclose=null}
 }
})
// Lee la geometría STL elegida y prepara una vista escalada.
async function loadMesh(file){
 if(file.size>52428800)throw Error()
 const d=new DataView(await file.arrayBuffer()),n=d.byteLength>=84?d.getUint32(80,true):0
 let faces=[]
 if(n&&84+n*50===d.byteLength){
  for(let i=0;i<n;i+=Math.ceil(n/2200))faces.push(Array.from({length:9},(_,j)=>d.getFloat32(96+i*50+j*4,true)))
 }else{
  const text=new TextDecoder().decode(d),re=/vertex\s+([-+.eE\d]+)\s+([-+.eE\d]+)\s+([-+.eE\d]+)/ig
  let v=[],match
  while((match=re.exec(text))){v.push(...match.slice(1).map(Number));if(v.length===9){faces.push(v);v=[]}}
  faces=faces.filter((_,i)=>i%Math.ceil(faces.length/2200)===0)
 }
 if(!faces.length||!faces.flat().every(Number.isFinite))throw Error()
 const c=$('model'),ctx=c.getContext('2d'),lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x)
 faces.forEach(f=>f.forEach((v,i)=>{let k=i%3;lo[k]=Math.min(lo[k],v);hi[k]=Math.max(hi[k],v)}))
 let scale=430/Math.max(...hi.map((v,i)=>v-lo[i])),a=.45,b=.37
 if(!Number.isFinite(scale))throw Error()
 // Proyecta la malla con los ángulos actuales y pinta sus caras en el lienzo.
 function draw(){
  ctx.clearRect(0,0,880,570);ctx.beginPath();ctx.strokeStyle='#b4a1ff';ctx.lineWidth=1.4
  for(const f of faces){
   for(let i=0;i<9;i+=3){
    const [x,y,z]=f.slice(i,i+3).map((v,j)=>(v-(lo[j]+hi[j])/2)*scale)
    const X=x*Math.cos(a)+z*Math.sin(a),Y=y*Math.cos(b)-(z*Math.cos(a)-x*Math.sin(a))*Math.sin(b)
    ctx[i?'lineTo':'moveTo'](440+X,285-Y)
   }
   ctx.closePath()
  }
  ctx.stroke()
 }
 // Acumula los cambios de orientación de la malla y solicita un repintado.
 rotateModel=(dx,dy)=>{a+=dx;b+=dy;draw()}
 // Registra la posición inicial para girar la malla con el puntero.
 c.onpointerdown=e=>c.setPointerCapture(e.pointerId)
 // Convierte el arrastre sobre el lienzo en rotación.
 c.onpointermove=e=>{if(e.buttons){a+=e.movementX*.012;b+=e.movementY*.012;draw()}}
 // Modifica la escala de la proyección al girar la rueda.
 c.onwheel=e=>{e.preventDefault();scale*=e.deltaY>0?.9:1.1;draw()}
 set('meshInfo',faces.length+' triángulos visibles · arrastra o haz pinza para girar');draw()
}
// Notifica al puente que esta ventana ya puede recibir datos.
function boot(){send('ready')}
if(window.__TAURI__||window.pywebview?.api?.post)boot()
else window.addEventListener('pywebviewready',boot,{once:true})
