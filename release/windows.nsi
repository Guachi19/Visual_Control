; Activa los caracteres Unicode → True.
Unicode True
; Importa las macros de la biblioteca → "MUI2.nsh".
!include "MUI2.nsh"
; Importa las macros de la biblioteca → "x64.nsh".
!include "x64.nsh"
; Importa las macros de la biblioteca → "WinVer.nsh".
!include "WinVer.nsh"
; Declara una constante de compilación → APPKEY
; "Software\Microsoft\Windows\CurrentVersion\Uninstall\VisualControl".
!define APPKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\VisualControl"
; Declara una constante de compilación → WEBKEY
; "Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}".
!define WEBKEY "Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
; Establece el nombre del producto → "Visual Control ${VC_VERSION}".
Name "Visual Control ${VC_VERSION}"
; Fija el nombre del ejecutable generado → "Instalar-VisualControl-${VC_VERSION}-x64.exe".
OutFile "Instalar-VisualControl-${VC_VERSION}-x64.exe"
; Elige la carpeta por usuario → "$LOCALAPPDATA\Programs\VisualControl".
InstallDir "$LOCALAPPDATA\Programs\VisualControl"
; Ejecuta con permisos de usuario → user.
RequestExecutionLevel user
; Declara que se contempla la escala de pantalla → true.
ManifestDPIAware true
; Comprime los archivos como un único bloque LZMA → /SOLID lzma.
SetCompressor /SOLID lzma
; Configura el diccionario de compresión en MB → 16.
SetCompressorDictSize 16
; Codifica la versión numérica del ejecutable → "${VC_VERSION}.0".
VIProductVersion "${VC_VERSION}.0"
; Añade un campo a las propiedades del archivo → "ProductName" "Visual Control".
VIAddVersionKey "ProductName" "Visual Control"
; Añade un campo a las propiedades del archivo → "FileDescription" "Instalador de Visual Control para Windows
; x64".
VIAddVersionKey "FileDescription" "Instalador de Visual Control para Windows x64"
; Añade un campo a las propiedades del archivo → "LegalCopyright" "Visual Control".
VIAddVersionKey "LegalCopyright" "Visual Control"
; Añade un campo a las propiedades del archivo → "FileVersion" "${VC_VERSION}".
VIAddVersionKey "FileVersion" "${VC_VERSION}"
; Declara una constante de compilación → MUI_ICON "VisualControl.ico".
!define MUI_ICON "VisualControl.ico"
; Declara una constante de compilación → MUI_UNICON "VisualControl.ico".
!define MUI_UNICON "VisualControl.ico"
; Declara una constante de compilación → MUI_ABORTWARNING.
!define MUI_ABORTWARNING
; Reserva una variable para el instalador → UpdateTitle.
Var UpdateTitle
; Declara una constante de compilación → MUI_WELCOMEPAGE_TITLE "$UpdateTitle".
!define MUI_WELCOMEPAGE_TITLE "$UpdateTitle"
; Declara una constante de compilación → MUI_WELCOMEPAGE_TEXT "Controla el PC con las manos usando una webcam
; o la cámara del ce…
!define MUI_WELCOMEPAGE_TEXT "Controla el PC con las manos usando una webcam o la cámara del celular.$\r$\n$\r$\nCierra Visual Control antes de continuar. Si ya lo tienes, se actualizará conservando tus ajustes. Se crearán accesos en Inicio y en el escritorio.$\r$\n$\r$\nSi faltan componentes de Microsoft, puede hacer falta Internet o permiso de administrador."
; Expande la macro de interfaz → MUI_PAGE_WELCOME.
!insertmacro MUI_PAGE_WELCOME
; Expande la macro de interfaz → MUI_PAGE_INSTFILES.
!insertmacro MUI_PAGE_INSTFILES
; Declara una constante de compilación → MUI_FINISHPAGE_RUN "$INSTDIR\app\VisualControl.exe".
!define MUI_FINISHPAGE_RUN "$INSTDIR\app\VisualControl.exe"
; Declara una constante de compilación → MUI_FINISHPAGE_RUN_TEXT "Abrir Visual Control".
!define MUI_FINISHPAGE_RUN_TEXT "Abrir Visual Control"
; Expande la macro de interfaz → MUI_PAGE_FINISH.
!insertmacro MUI_PAGE_FINISH
; Expande la macro de interfaz → MUI_UNPAGE_CONFIRM.
!insertmacro MUI_UNPAGE_CONFIRM
; Expande la macro de interfaz → MUI_UNPAGE_INSTFILES.
!insertmacro MUI_UNPAGE_INSTFILES
; Expande la macro de interfaz → MUI_LANGUAGE "Spanish".
!insertmacro MUI_LANGUAGE "Spanish"

; Inicia una rutina de NSIS que usa el estado del instalador → .onInit.
Function .onInit
  ; Inicia un bloque si la condición es falsa → ${RunningX64}.
  ${IfNot} ${RunningX64}
  ; Acepta como alternativa que la condición sea falsa → ${AtLeastWin10}.
  ${OrIfNot} ${AtLeastWin10}
    ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "Necesitas Windows 10 o Windows 11 de 64 bits.".
    MessageBox MB_ICONSTOP "Necesitas Windows 10 o Windows 11 de 64 bits."
    ; Interrumpe la operación del instalador.
    Abort
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
  ; Usa la vista del registro indicada en bits → 64.
  SetRegView 64
  ; Lee un entero del registro en la primera variable → $0 HKLM "Software\Microsoft\NET Framework
  ; Setup\NDP\v4\Full" "Release".
  ReadRegDWORD $0 HKLM "Software\Microsoft\NET Framework Setup\NDP\v4\Full" "Release"
  ; Inicia un bloque si se cumple la condición → $0 < 394802.
  ${If} $0 < 394802
    ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "Actualiza Windows para incluir .NET Framework
    ; 4.6.2 o posterior.".
    MessageBox MB_ICONSTOP "Actualiza Windows para incluir .NET Framework 4.6.2 o posterior."
    ; Interrumpe la operación del instalador.
    Abort
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
  ; Copia el texto a la primera variable → $UpdateTitle "Instalar Visual Control ${VC_VERSION}".
  StrCpy $UpdateTitle "Instalar Visual Control ${VC_VERSION}"
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\app\desktop-release" 0 setup_mutex.
  IfFileExists "$INSTDIR\app\desktop-release" 0 setup_mutex
  ; Copia el texto a la primera variable → $UpdateTitle "Actualizar Visual Control ${VC_VERSION}".
  StrCpy $UpdateTitle "Actualizar Visual Control ${VC_VERSION}"
  ; Marca un destino para los saltos del script.
  setup_mutex:
  ; Llama a la función nativa con los tipos y valores indicados → 'kernel32::CreateMutexW(p 0,i 0,w
  ; "Local\VisualControlSetup") p .r0 ?e'.
  System::Call 'kernel32::CreateMutexW(p 0,i 0,w "Local\VisualControlSetup") p .r0 ?e'
  ; Extrae el valor superior de la pila y lo asigna a la variable → $1.
  Pop $1
  ; Inicia un bloque si se cumple la condición → $1 = 183.
  ${If} $1 = 183
    ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "Ya hay un instalador de Visual Control
    ; abierto.".
    MessageBox MB_ICONSTOP "Ya hay un instalador de Visual Control abierto."
    ; Interrumpe la operación del instalador.
    Abort
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
; Finaliza la rutina y devuelve el control a NSIS.
FunctionEnd

; Inicia una rutina de NSIS que usa el estado del instalador → WebVersion.
Function WebVersion
  ; Lee texto del registro en la primera variable → $0 HKLM "Software\WOW6432Node\${WEBKEY}" "pv".
  ReadRegStr $0 HKLM "Software\WOW6432Node\${WEBKEY}" "pv"
  ; Inicia un bloque si se cumple la condición → $0 == "".
  ${If} $0 == ""
  ; Acepta esta condición como alternativa → $0 == "0.0.0.0".
  ${OrIf} $0 == "0.0.0.0"
    ; Lee texto del registro en la primera variable → $0 HKCU "Software\${WEBKEY}" "pv".
    ReadRegStr $0 HKCU "Software\${WEBKEY}" "pv"
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
; Finaliza la rutina y devuelve el control a NSIS.
FunctionEnd

; Inicia la serie de operaciones de esta sección → "Visual Control".
Section "Visual Control"
  ; Selecciona los usuarios para los accesos directos → current.
  SetShellVarContext current
  ; Usa la vista del registro indicada en bits → 64.
  SetRegView 64
  ; Prepara un directorio temporal para los complementos.
  InitPluginsDir
  ; Cambia el directorio de salida de las próximas operaciones → "$PLUGINSDIR".
  SetOutPath "$PLUGINSDIR"
  ; Escribe un mensaje en el registro visible del instalador → "Preparando los componentes de Windows…".
  DetailPrint "Preparando los componentes de Windows…"
  ; Lee un entero del registro en la primera variable → $0 HKLM
  ; "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Installed".
  ReadRegDWORD $0 HKLM "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Installed"
  ; Lee un entero del registro en la primera variable → $1 HKLM
  ; "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Minor".
  ReadRegDWORD $1 HKLM "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Minor"
  ; Inicia un bloque si se cumple la condición → $0 != 1.
  ${If} $0 != 1
  ; Acepta esta condición como alternativa → $1 < 44.
  ${OrIf} $1 < 44
    ; Incluye el recurso para extraerlo en el destino actual → "vc_redist.x64.exe".
    File "vc_redist.x64.exe"
    ; Limpia el indicador de error para comprobar la próxima operación.
    ClearErrors
    ; Ejecuta la orden y espera a que termine el proceso → '"$PLUGINSDIR\vc_redist.x64.exe" /install /passive
    ; /norestart' $0.
    ExecWait '"$PLUGINSDIR\vc_redist.x64.exe" /install /passive /norestart' $0
    ; Comprueba el indicador de fallo para decidir el destino → vc_failed.
    IfErrors vc_failed
    ; Inicia un bloque si se cumple la condición → $0 = 3010.
    ${If} $0 = 3010
      ; Registra si se debe solicitar un reinicio → true.
      SetRebootFlag true
    ; Prueba otra condición si fallaron las anteriores → $0 != 0.
    ${ElseIf} $0 != 0
    ; Exige además esta condición → $0 != 1638.
    ${AndIf} $0 != 1638
      ; Marca un destino para los saltos del script.
      vc_failed:
      ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "No se instaló Visual C++ x64. Acepta el aviso
      ; de Windows o instala el comp…
      MessageBox MB_ICONSTOP "No se instaló Visual C++ x64. Acepta el aviso de Windows o instala el componente y vuelve a intentarlo."
      ; Interrumpe la operación del instalador.
      Abort
    ; Cierra la decisión y reúne las rutas de ejecución.
    ${EndIf}
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
  ; Ejecuta la rutina indicada y regresa al finalizar → WebVersion.
  Call WebVersion
  ; Inicia un bloque si se cumple la condición → $0 == "".
  ${If} $0 == ""
  ; Acepta esta condición como alternativa → $0 == "0.0.0.0".
  ${OrIf} $0 == "0.0.0.0"
    ; Escribe un mensaje en el registro visible del instalador → "Instalando Microsoft Edge WebView2…".
    DetailPrint "Instalando Microsoft Edge WebView2…"
    ; Incluye el recurso para extraerlo en el destino actual → "WebView2.exe".
    File "WebView2.exe"
    ; Ejecuta la orden y espera a que termine el proceso → '"$PLUGINSDIR\WebView2.exe" /silent /install' $1.
    ExecWait '"$PLUGINSDIR\WebView2.exe" /silent /install' $1
    ; Ejecuta la rutina indicada y regresa al finalizar → WebVersion.
    Call WebVersion
    ; Inicia un bloque si se cumple la condición → $0 == "".
    ${If} $0 == ""
    ; Acepta esta condición como alternativa → $0 == "0.0.0.0".
    ${OrIf} $0 == "0.0.0.0"
      ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "No se pudo instalar WebView2. Comprueba
      ; Internet y vuelve a intentarlo.".
      MessageBox MB_ICONSTOP "No se pudo instalar WebView2. Comprueba Internet y vuelve a intentarlo."
      ; Interrumpe la operación del instalador.
      Abort
    ; Cierra la decisión y reúne las rutas de ejecución.
    ${EndIf}
  ; Cierra la decisión y reúne las rutas de ejecución.
  ${EndIf}
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\app\*.*" 0 prepare.
  IfFileExists "$INSTDIR\app\*.*" 0 prepare
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\app\desktop-release" prepare.
  IfFileExists "$INSTDIR\app\desktop-release" prepare
  ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "La carpeta de destino ya existe y no pertenece a
  ; este instalador.".
  MessageBox MB_ICONSTOP "La carpeta de destino ya existe y no pertenece a este instalador."
  ; Interrumpe la operación del instalador.
  Abort
  ; Marca un destino para los saltos del script.
  prepare:
  ; Crea la carpeta especificada → "$INSTDIR".
  CreateDirectory "$INSTDIR"
  ; Guarda un nombre temporal en la variable → $R0 "$INSTDIR".
  GetTempFileName $R0 "$INSTDIR"
  ; Elimina el archivo indicado → "$R0".
  Delete "$R0"
  ; Cambia el directorio de salida de las próximas operaciones → "$R0".
  SetOutPath "$R0"
  ; Controla los detalles mostrados durante la instalación → textonly.
  SetDetailsPrint textonly
  ; Escribe un mensaje en el registro visible del instalador → "Instalando la interfaz y el motor de gestos…".
  DetailPrint "Instalando la interfaz y el motor de gestos…"
  ; Incluye el recurso para extraerlo en el destino actual → /r "payload\*.*".
  File /r "payload\*.*"
  ; Controla los detalles mostrados durante la instalación → both.
  SetDetailsPrint both
  ; Escribe un mensaje en el registro visible del instalador → "Preparando el inicio de la aplicación…".
  DetailPrint "Preparando el inicio de la aplicación…"
  ; Limpia el indicador de error para comprobar la próxima operación.
  ClearErrors
  ; Ejecuta la orden y espera a que termine el proceso → '"$R0\runtime\pythonw.exe" -I -B
  ; "$R0\desktop_entry.pyw" --prepare' $0.
  ExecWait '"$R0\runtime\pythonw.exe" -I -B "$R0\desktop_entry.pyw" --prepare' $0
  ; Comprueba el indicador de fallo para decidir el destino → failed.
  IfErrors failed
  ; Compara los textos para elegir el salto → $0 0 commit failed.
  StrCmp $0 0 commit failed
  ; Marca un destino para los saltos del script.
  failed:
  ; Cambia el directorio de salida de las próximas operaciones → "$INSTDIR".
  SetOutPath "$INSTDIR"
  ; Elimina el directorio y su contenido cuando se usa /r → /r "$R0".
  RMDir /r "$R0"
  ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "El motor no pudo iniciarse. Consulta el registro
  ; en $LOCALAPPDATA\VisualCo…
  MessageBox MB_ICONSTOP "El motor no pudo iniciarse. Consulta el registro en $LOCALAPPDATA\VisualControl\startup.log"
  ; Interrumpe la operación del instalador.
  Abort
  ; Marca un destino para los saltos del script.
  commit:
  ; Cambia el directorio de salida de las próximas operaciones → "$INSTDIR".
  SetOutPath "$INSTDIR"
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\backup\desktop-release" 0 +2.
  IfFileExists "$INSTDIR\backup\desktop-release" 0 +2
  ; Elimina el directorio y su contenido cuando se usa /r → /r "$INSTDIR\backup".
  RMDir /r "$INSTDIR\backup"
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\app\desktop-release" 0 activate.
  IfFileExists "$INSTDIR\app\desktop-release" 0 activate
  ; Limpia el indicador de error para comprobar la próxima operación.
  ClearErrors
  ; Cambia la primera ruta por la segunda → "$INSTDIR\app" "$INSTDIR\backup".
  Rename "$INSTDIR\app" "$INSTDIR\backup"
  ; Comprueba el indicador de fallo para decidir el destino → busy.
  IfErrors busy
  ; Marca un destino para los saltos del script.
  activate:
  ; Limpia el indicador de error para comprobar la próxima operación.
  ClearErrors
  ; Cambia la primera ruta por la segunda → "$R0" "$INSTDIR\app".
  Rename "$R0" "$INSTDIR\app"
  ; Comprueba el indicador de fallo para decidir el destino → 0 success.
  IfErrors 0 success
  ; Cambia la primera ruta por la segunda → "$INSTDIR\backup" "$INSTDIR\app".
  Rename "$INSTDIR\backup" "$INSTDIR\app"
  ; Marca un destino para los saltos del script.
  busy:
  ; Elimina el directorio y su contenido cuando se usa /r → /r "$R0".
  RMDir /r "$R0"
  ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "Cierra Visual Control y vuelve a intentar la
  ; instalación.".
  MessageBox MB_ICONSTOP "Cierra Visual Control y vuelve a intentar la instalación."
  ; Interrumpe la operación del instalador.
  Abort
  ; Marca un destino para los saltos del script.
  success:
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\backup\desktop-release" 0 +2.
  IfFileExists "$INSTDIR\backup\desktop-release" 0 +2
  ; Elimina el directorio y su contenido cuando se usa /r → /r "$INSTDIR\backup".
  RMDir /r "$INSTDIR\backup"
  ; Crea el ejecutable que desinstala el programa → "$INSTDIR\Desinstalar.exe".
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  ; Crea un acceso directo al ejecutable → "$DESKTOP\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe".
  CreateShortcut "$DESKTOP\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe"
  ; Crea un acceso directo al ejecutable → "$SMPROGRAMS\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe".
  CreateShortcut "$SMPROGRAMS\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe"
  ; Guarda una cadena en el registro → HKCU "${APPKEY}" "DisplayName" "Visual Control".
  WriteRegStr HKCU "${APPKEY}" "DisplayName" "Visual Control"
  ; Guarda una cadena en el registro → HKCU "${APPKEY}" "DisplayVersion" "${VC_VERSION}".
  WriteRegStr HKCU "${APPKEY}" "DisplayVersion" "${VC_VERSION}"
  ; Guarda una cadena en el registro → HKCU "${APPKEY}" "InstallLocation" "$INSTDIR".
  WriteRegStr HKCU "${APPKEY}" "InstallLocation" "$INSTDIR"
  ; Guarda una cadena en el registro → HKCU "${APPKEY}" "DisplayIcon" "$INSTDIR\app\VisualControl.exe".
  WriteRegStr HKCU "${APPKEY}" "DisplayIcon" "$INSTDIR\app\VisualControl.exe"
  ; Guarda una cadena en el registro → HKCU "${APPKEY}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'.
  WriteRegStr HKCU "${APPKEY}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  ; Guarda un indicador numérico en el registro → HKCU "${APPKEY}" "NoModify" 1.
  WriteRegDWORD HKCU "${APPKEY}" "NoModify" 1
  ; Guarda un indicador numérico en el registro → HKCU "${APPKEY}" "NoRepair" 1.
  WriteRegDWORD HKCU "${APPKEY}" "NoRepair" 1
; Termina la sección actual.
SectionEnd

; Inicia la serie de operaciones de esta sección → "Uninstall".
Section "Uninstall"
  ; Selecciona los usuarios para los accesos directos → current.
  SetShellVarContext current
  ; Usa la vista del registro indicada en bits → 64.
  SetRegView 64
  ; Lee texto del registro en la primera variable → $0 HKCU "${APPKEY}" "InstallLocation".
  ReadRegStr $0 HKCU "${APPKEY}" "InstallLocation"
  ; Compara los textos para elegir el salto → "$0" "$INSTDIR" +2.
  StrCmp "$0" "$INSTDIR" +2
  ; Interrumpe la operación del instalador.
  Abort
  ; Comprueba la ruta para elegir el salto → "$INSTDIR\app\desktop-release" 0 shortcuts.
  IfFileExists "$INSTDIR\app\desktop-release" 0 shortcuts
  ; Limpia el indicador de error para comprobar la próxima operación.
  ClearErrors
  ; Cambia la primera ruta por la segunda → "$INSTDIR\app" "$INSTDIR\removing".
  Rename "$INSTDIR\app" "$INSTDIR\removing"
  ; Comprueba el indicador de fallo para decidir el destino → 0 +3.
  IfErrors 0 +3
  ; Muestra un mensaje con el icono indicado → MB_ICONSTOP "Cierra Visual Control antes de desinstalar.".
  MessageBox MB_ICONSTOP "Cierra Visual Control antes de desinstalar."
  ; Interrumpe la operación del instalador.
  Abort
  ; Elimina el directorio y su contenido cuando se usa /r → /r "$INSTDIR\removing".
  RMDir /r "$INSTDIR\removing"
  ; Marca un destino para los saltos del script.
  shortcuts:
  ; Elimina el archivo indicado → "$DESKTOP\Visual Control.lnk".
  Delete "$DESKTOP\Visual Control.lnk"
  ; Elimina el archivo indicado → "$SMPROGRAMS\Visual Control.lnk".
  Delete "$SMPROGRAMS\Visual Control.lnk"
  ; Retira del registro la clave de la instalación → HKCU "${APPKEY}".
  DeleteRegKey HKCU "${APPKEY}"
  ; Elimina el archivo indicado → "$INSTDIR\Desinstalar.exe".
  Delete "$INSTDIR\Desinstalar.exe"
  ; Elimina el directorio y su contenido cuando se usa /r → "$INSTDIR".
  RMDir "$INSTDIR"
; Termina la sección actual.
SectionEnd
