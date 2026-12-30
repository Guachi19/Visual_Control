// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// Misma distribución para la vista de prueba y la ventana sin foco.
// key — Asocia la etiqueta visible y el valor que se enviará al pulsar.
// Parámetros → v → valor asociado al control. label=v → etiqueta visible. style='' → estilos adicionales.
// cls='' → clase CSS adicional.
// Llamadas posibles → encodeURIComponent, label.replaceAll('&','&amp;').replaceAll, label.replaceAll.
// Devuelve el marcado que se inserta en la vista.
function key(v,label=v,style='',cls=''){
 // Genera el HTML del botón. Codifica el valor de la tecla y escapa los caracteres especiales de la etiqueta
 // para que se vean como texto.
 return '<button type="button" data-key="'+encodeURIComponent(v)+'" class="'+cls+'" style="'+style+'">'+label.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</button>'
// Cierra el bloque o la expresión de key.
}
// Asocia «symbolsPage» con «false». Asocia «shift» con «false». Asocia «sample» con «''».
let symbolsPage=false,shift=false,sample=''
// deck — Distribuye letras y teclas especiales en filas.
// Sin parámetros explícitos.
// Llamadas posibles → row, ks, key, special.
// Devuelve el marcado que se inserta en la vista.
function deck(){
 // row — Une las teclas de una fila dentro de un contenedor keyrow.
 // Parámetros → a → teclas de la fila.
 // Llamadas posibles → a.join.
 // Devuelve el marcado que se inserta en la vista.
 const row=a=>'<div class="keyrow">'+a.join('')+'</div>'
 // ks — Convierte cada carácter de la fila en botón y decide su mayúscula según shift.
 // Parámetros → s → caracteres de la fila.
 // Llamadas posibles → [...s].map.
 // Retornos con valor → [...s].map(c=>key(shift?c.toUpperCase():c)).
 const ks=s=>[...s].map(c=>key(shift?c.toUpperCase():c))
 // special — Llama a key con el texto visible y el peso flexible que determina el ancho relativo del botón.
 // Parámetros → v → valor asociado al control. t → texto en pantalla. w=1.5 → ancho relativo.
 // Llamadas posibles → key.
 // Retornos con valor → key(v,t,'flex:'+w,'special').
 const special=(v,t,w=1.5)=>key(v,t,'flex:'+w,'special')
 // Devuelve «'<div class="keydeck"><div class="qwerty">'+ row(ks(symbolsPage?'1234567890':'qw».
 return '<div class="keydeck"><div class="qwerty">'+
 // Escoge la alternativa según «symbolsPage». Operaciones row(ks(symbolsPage?'1234567890':'qwertyuiop')) ·
 // ks(symbolsPage?'1234567890':'qwertyuiop').
 row(ks(symbolsPage?'1234567890':'qwertyuiop'))+
 // Escoge la alternativa según «symbolsPage». Operaciones row(ks(symbolsPage?'@#$%&*+-/=':'asdfghjklñ')) ·
 // ks(symbolsPage?'@#$%&*+-/=':'asdfghjklñ').
 row(ks(symbolsPage?'@#$%&*+-/=':'asdfghjklñ'))+
 // Escoge la alternativa según «shift». Operaciones row([key('shift','Mayús','flex:1.6',shift?'on…) ·
 // key('shift', 'Mayús', 'flex:1.6', shift?'on':'special') · ks(symbolsPage?'!?¿¡()_':'zxcvbnm') ·
 // special('Backspace', '⌫', 1.6).
 row([key('shift','Mayús','flex:1.6',shift?'on':'special'),...ks(symbolsPage?'!?¿¡()_':'zxcvbnm'),special('Backspace','⌫',1.6)])+
 // Escoge la alternativa según «symbolsPage». Operaciones row([special('numbers',symbolsPage?'ABC':'123…) ·
 // special('numbers', symbolsPage?'ABC':'123') · special('F11', 'F11', 1.25) · key(',') · special(' ',
 // 'Espacio', 4.5) · key('.') · special('Enter', 'Enter', 1.5).
 row([special('numbers',symbolsPage?'ABC':'123'),special('F11','F11',1.25),key(','),special(' ','Espacio',4.5),key('.'),special('Enter','Enter',1.5)])+
 // Añade al HTML del componente los elementos que se ven en esta plantilla.
 '</div></div>'
// Cierra el bloque o la expresión de deck.
}
// keyboard — Compone la superficie de teclas de esta vista.
// Sin parámetros explícitos.
// Llamadas posibles → title, btn, check, mouseModes, deck.
// Retornos con valor → title('Teclado','En oculto, pulsa la pestaña inferior o arrástrala hacia a…
function keyboard(){
 // Devuelve «title('Teclado','En oculto, pulsa la pestaña inferior o arrástrala hacia arriba.». Construye el
 // botón con su acción. Operaciones title('Teclado', 'En oculto, pulsa la pestaña inferior o a…,
 // btn('hide','Usar en Windows','primary'… · btn('hide', 'Usar en Windows', 'primary').
 return title('Teclado','En oculto, pulsa la pestaña inferior o arrástrala hacia arriba.',btn('hide','Usar en Windows','primary'))+
 // Operaciones check('keyboard_auto', 'Abrir al hacer clic en un campo de texto') · mouseModes() · deck().
 '<div class="keyboardPrefs">'+check('keyboard_auto','Abrir al hacer clic en un campo de texto')+mouseModes()+'</div>'+'<textarea id="sample" class="preview" placeholder="Escribe aquí…" aria-label="Campo de prueba"></textarea>'+deck()+'<div class="notice" id="lastkey">F11 se envía desde el teclado flotante. Mayús cambia la siguiente letra.</div>'
// Cierra el bloque o la expresión de keyboard.
}
// press — Interpreta una pulsación virtual y decide si cambia el teclado o envía una orden.
// Parámetros → v → tecla que se pulsó.
// Llamadas posibles → document.querySelector, deck, send, $, t.focus, Math.max, Math.min, t.setSelectionRange,
// ['Enter','Tab','Backspace','Delete'].includes, t.setRangeText, set, sample.slice.
// No retorna un valor explícito. Al terminar devuelve undefined.
function press(v){
 // Si la tecla cambia mayúsculas o símbolos, actualiza el panel de teclas y termina antes de insertar texto.
 if(v==='shift'||v==='numbers'){if(v==='shift')shift=!shift;else symbolsPage=!symbolsPage;document.querySelector('.keydeck').outerHTML=deck();return}
 // La ventana flotante pasa la tecla al motor para que llegue al campo seleccionado en Windows.
 if(role==='keyboard'){send('key',v)}
 // Sigue esta rama si la condición previa es falsa.
 else{
  // El panel de configuración escribe en el campo local de prueba.
  const t=$('sample')
  // Coloca el foco en el campo donde se muestra el ejemplo.
  t.focus()
  // Guarda los extremos de la selección. Si coinciden, únicamente hay un cursor de inserción.
  let a=t.selectionStart,b=t.selectionEnd
  // Al borrar hacia atrás sin selección, incluye el carácter anterior sin cruzar el principio del texto.
  if(v==='Backspace'&&a===b)a=Math.max(0,a-1)
  // Al suprimir sin selección, incluye el siguiente carácter sin exceder el final del texto.
  if(v==='Delete'&&a===b)b=Math.min(t.value.length,b+1)
  // Calcula el destino para cada tecla de navegación y lo mantiene dentro de la longitud del texto.
  const pos={Home:0,End:t.value.length,Left:Math.max(0,a-1),Right:Math.min(t.value.length,b+1),Up:0,Down:t.value.length}
  // Si se pulsó una tecla de navegación, coloca ambos extremos en el mismo punto para mover el cursor.
  if(v in pos)t.setSelectionRange(pos[v],pos[v])
  // Evalúa «v.length===1||['Enter','Tab','Backspace','Delete'].includes(v)» antes de entrar en esta rama.
  // Operaciones ['Enter','Tab','Backspace','Delete'].includes(v).
  else if(v.length===1||['Enter','Tab','Backspace','Delete'].includes(v))
   // Escoge la alternativa según «v==='Enter'». Escoge la alternativa según «v==='Tab'». Operaciones
   // t.setRangeText(v==='Enter'?'\n':v==='Tab'?'\t':v.length=…, a, b, 'end').
   t.setRangeText(v==='Enter'?'\n':v==='Tab'?'\t':v.length===1?v:'',a,b,'end')
  // Entra en la rama si se cumple «state.monitor». Actualiza «sample» a partir de «t.value». Evalúa
  // «state.monitor» antes de entrar en esta rama. Actualiza el texto del indicador. Operaciones
  // set('liveDetail', sample.slice(-45)) · sample.slice(-45) · set('lastkey', 'Última tecla · '+(v==='
  // '?'Espacio':v)).
  sample=t.value;if(state.monitor)set('liveDetail',sample.slice(-45));set('lastkey','Última tecla · '+(v===' '?'Espacio':v))
 // Cierra el bloque o la expresión de press.
 }
 // Mayúsculas vuelve a apagarse después de introducir un carácter. Operaciones
 // document.querySelector('.keydeck') · deck().
 if(shift&&v.length===1){shift=false;document.querySelector('.keydeck').outerHTML=deck()}
// Cierra el bloque o la expresión de press.
}
