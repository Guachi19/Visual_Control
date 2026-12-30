# tauri.conf.json explicado línea por línea

**Línea 1**  
`{`

Abre la configuración.

**Línea 2**  
`"productName":"Visual Control",`

Nombre del producto.

**Línea 3**  
`"version":"0.1.1",`

Versión del ejecutable.

**Línea 4**  
`"identifier":"com.guachi19.visualcontrol",`

Identificador de la aplicación.

**Línea 5**  
`"build":{"frontendDist":"../frontend"},`

Ruta de los recursos web que se empaquetan.

**Línea 6**  
`"app":{`

Abre la configuración de las ventanas.

**Línea 7**  
`"withGlobalTauri":true,`

Expone Tauri al JavaScript de la ventana.

**Línea 8**  
`"windows":[{"label":"main","title":"Visual Control","width":980,"height":700,"minWidth":680,"minHeight":540,"center":true}],`

Define la ventana principal, su tamaño inicial y mínimo y la centra.

**Línea 9**  
`"security":{"csp":null}`

Deja sin configurar la política de contenido de Tauri.

**Línea 10**  
`},`

Cierra los ajustes de las ventanas.

**Línea 11**  
`"bundle":{"active":false,"icon":["icons/VisualControl.ico"]}`

Desactiva el empaquetado integrado y declara el icono.

**Línea 12**  
`}`

Termina la configuración.
