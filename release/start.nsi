; Activa los caracteres Unicode → True.
Unicode True
; Establece el nombre del producto → "Visual Control".
Name "Visual Control"
; Fija el nombre del ejecutable generado → "VisualControl.exe".
OutFile "VisualControl.exe"
; Ejecuta con permisos de usuario → user.
RequestExecutionLevel user
; Suprime la interfaz del lanzador → silent.
SilentInstall silent
; Indica la imagen del ejecutable → "VisualControl.ico".
Icon "VisualControl.ico"
; Codifica la versión numérica del ejecutable → "${VC_VERSION}.0".
VIProductVersion "${VC_VERSION}.0"
; Añade un campo a las propiedades del archivo → "ProductName" "Visual Control".
VIAddVersionKey "ProductName" "Visual Control"
; Añade un campo a las propiedades del archivo → "FileDescription" "Visual Control".
VIAddVersionKey "FileDescription" "Visual Control"
; Añade un campo a las propiedades del archivo → "LegalCopyright" "Visual Control".
VIAddVersionKey "LegalCopyright" "Visual Control"
; Añade un campo a las propiedades del archivo → "FileVersion" "${VC_VERSION}".
VIAddVersionKey "FileVersion" "${VC_VERSION}"
; Inicia la serie de operaciones de esta sección.
Section
  ; Cambia el directorio de salida de las próximas operaciones → "$EXEDIR".
  SetOutPath "$EXEDIR"
  ; Limpia el indicador de error para comprobar la próxima operación.
  ClearErrors
  ; Lanza el programa sin esperar a que termine → '"$EXEDIR\runtime\pythonw.exe" -I -B
  ; "$EXEDIR\desktop_entry.pyw"'.
  Exec '"$EXEDIR\runtime\pythonw.exe" -I -B "$EXEDIR\desktop_entry.pyw"'
  ; Comprueba el indicador de fallo para decidir el destino → 0 done.
  IfErrors 0 done
  ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "No se pudo abrir el motor. Vuelve a ejecutar el
  ; instalador de Visual Contr…
  MessageBox MB_ICONSTOP "No se pudo abrir el motor. Vuelve a ejecutar el instalador de Visual Control."
  ; Marca un destino para los saltos del script.
  done:
; Termina la sección actual.
SectionEnd
