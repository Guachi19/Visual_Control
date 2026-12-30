Unicode True
!include "MUI2.nsh"
!include "x64.nsh"
!include "WinVer.nsh"
!define APPKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\VisualControl"
!define WEBKEY "Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
Name "Visual Control ${VC_VERSION}"
OutFile "Instalar-VisualControl-${VC_VERSION}-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\VisualControl"
RequestExecutionLevel user
ManifestDPIAware true
SetCompressor /SOLID lzma
SetCompressorDictSize 16
VIProductVersion "${VC_VERSION}.0"
VIAddVersionKey "ProductName" "Visual Control"
VIAddVersionKey "FileDescription" "Instalador de Visual Control para Windows x64"
VIAddVersionKey "LegalCopyright" "Visual Control"
VIAddVersionKey "FileVersion" "${VC_VERSION}"
!define MUI_ICON "VisualControl.ico"
!define MUI_UNICON "VisualControl.ico"
!define MUI_ABORTWARNING
Var UpdateTitle
!define MUI_WELCOMEPAGE_TITLE "$UpdateTitle"
!define MUI_WELCOMEPAGE_TEXT "Controla el PC con las manos usando una webcam o la cámara del celular.$\r$\n$\r$\nCierra Visual Control antes de continuar. Si ya lo tienes, se actualizará conservando tus ajustes. Se crearán accesos en Inicio y en el escritorio.$\r$\n$\r$\nSi faltan componentes de Microsoft, puede hacer falta Internet o permiso de administrador."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\app\VisualControl.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Abrir Visual Control"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Spanish"

; Comprueba el entorno de ejecución y detecta una instancia de instalación simultánea.
Function .onInit
  ${IfNot} ${RunningX64}
  ${OrIfNot} ${AtLeastWin10}
    MessageBox MB_ICONSTOP "Necesitas Windows 10 o Windows 11 de 64 bits."
    Abort
  ${EndIf}
  SetRegView 64
  ReadRegDWORD $0 HKLM "Software\Microsoft\NET Framework Setup\NDP\v4\Full" "Release"
  ${If} $0 < 394802
    MessageBox MB_ICONSTOP "Actualiza Windows para incluir .NET Framework 4.6.2 o posterior."
    Abort
  ${EndIf}
  StrCpy $UpdateTitle "Instalar Visual Control ${VC_VERSION}"
  IfFileExists "$INSTDIR\app\desktop-release" 0 setup_mutex
  StrCpy $UpdateTitle "Actualizar Visual Control ${VC_VERSION}"
  setup_mutex:
  System::Call 'kernel32::CreateMutexW(p 0,i 0,w "Local\VisualControlSetup") p .r0 ?e'
  Pop $1
  ${If} $1 = 183
    MessageBox MB_ICONSTOP "Ya hay un instalador de Visual Control abierto."
    Abort
  ${EndIf}
FunctionEnd

; Busca la versión instalada de WebView2 para decidir si se necesita el componente.
Function WebVersion
  ReadRegStr $0 HKLM "Software\WOW6432Node\${WEBKEY}" "pv"
  ${If} $0 == ""
  ${OrIf} $0 == "0.0.0.0"
    ReadRegStr $0 HKCU "Software\${WEBKEY}" "pv"
  ${EndIf}
FunctionEnd

; Prepara dependencias y valida los archivos en una ubicación provisional antes de sustituir la
; aplicación.
Section "Visual Control"
  SetShellVarContext current
  SetRegView 64
  InitPluginsDir
  SetOutPath "$PLUGINSDIR"
  DetailPrint "Preparando los componentes de Windows…"
  ReadRegDWORD $0 HKLM "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Installed"
  ReadRegDWORD $1 HKLM "Software\Microsoft\VisualStudio\14.0\VC\Runtimes\x64" "Minor"
  ${If} $0 != 1
  ${OrIf} $1 < 44
    File "vc_redist.x64.exe"
    ClearErrors
    ExecWait '"$PLUGINSDIR\vc_redist.x64.exe" /install /passive /norestart' $0
    IfErrors vc_failed
    ${If} $0 = 3010
      SetRebootFlag true
    ${ElseIf} $0 != 0
    ${AndIf} $0 != 1638
      vc_failed:
      MessageBox MB_ICONSTOP "No se instaló Visual C++ x64. Acepta el aviso de Windows o instala el componente y vuelve a intentarlo."
      Abort
    ${EndIf}
  ${EndIf}
  Call WebVersion
  ${If} $0 == ""
  ${OrIf} $0 == "0.0.0.0"
    DetailPrint "Instalando Microsoft Edge WebView2…"
    File "WebView2.exe"
    ExecWait '"$PLUGINSDIR\WebView2.exe" /silent /install' $1
    Call WebVersion
    ${If} $0 == ""
    ${OrIf} $0 == "0.0.0.0"
      MessageBox MB_ICONSTOP "No se pudo instalar WebView2. Comprueba Internet y vuelve a intentarlo."
      Abort
    ${EndIf}
  ${EndIf}
  IfFileExists "$INSTDIR\app\*.*" 0 prepare
  IfFileExists "$INSTDIR\app\desktop-release" prepare
  MessageBox MB_ICONSTOP "La carpeta de destino ya existe y no pertenece a este instalador."
  Abort
  prepare:
  CreateDirectory "$INSTDIR"
  GetTempFileName $R0 "$INSTDIR"
  Delete "$R0"
  SetOutPath "$R0"
  SetDetailsPrint textonly
  DetailPrint "Instalando la interfaz y el motor de gestos…"
  File /r "payload\*.*"
  SetDetailsPrint both
  DetailPrint "Preparando el inicio de la aplicación…"
  ClearErrors
  ExecWait '"$R0\runtime\pythonw.exe" -I -B "$R0\desktop_entry.pyw" --prepare' $0
  IfErrors failed
  StrCmp $0 0 commit failed
  failed:
  SetOutPath "$INSTDIR"
  RMDir /r "$R0"
  MessageBox MB_ICONSTOP "El motor no pudo iniciarse. Consulta el registro en $LOCALAPPDATA\VisualControl\startup.log"
  Abort
  commit:
  SetOutPath "$INSTDIR"
  IfFileExists "$INSTDIR\backup\desktop-release" 0 +2
  RMDir /r "$INSTDIR\backup"
  IfFileExists "$INSTDIR\app\desktop-release" 0 activate
  ClearErrors
  Rename "$INSTDIR\app" "$INSTDIR\backup"
  IfErrors busy
  activate:
  ClearErrors
  Rename "$R0" "$INSTDIR\app"
  IfErrors 0 success
  Rename "$INSTDIR\backup" "$INSTDIR\app"
  busy:
  RMDir /r "$R0"
  MessageBox MB_ICONSTOP "Cierra Visual Control y vuelve a intentar la instalación."
  Abort
  success:
  IfFileExists "$INSTDIR\backup\desktop-release" 0 +2
  RMDir /r "$INSTDIR\backup"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  CreateShortcut "$DESKTOP\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe"
  CreateShortcut "$SMPROGRAMS\Visual Control.lnk" "$INSTDIR\app\VisualControl.exe"
  WriteRegStr HKCU "${APPKEY}" "DisplayName" "Visual Control"
  WriteRegStr HKCU "${APPKEY}" "DisplayVersion" "${VC_VERSION}"
  WriteRegStr HKCU "${APPKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${APPKEY}" "DisplayIcon" "$INSTDIR\app\VisualControl.exe"
  WriteRegStr HKCU "${APPKEY}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegDWORD HKCU "${APPKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${APPKEY}" "NoRepair" 1
SectionEnd

; Retira los accesos directos y el programa instalado por este usuario.
Section "Uninstall"
  SetShellVarContext current
  SetRegView 64
  ReadRegStr $0 HKCU "${APPKEY}" "InstallLocation"
  StrCmp "$0" "$INSTDIR" +2
  Abort
  IfFileExists "$INSTDIR\app\desktop-release" 0 shortcuts
  ClearErrors
  Rename "$INSTDIR\app" "$INSTDIR\removing"
  IfErrors 0 +3
  MessageBox MB_ICONSTOP "Cierra Visual Control antes de desinstalar."
  Abort
  RMDir /r "$INSTDIR\removing"
  shortcuts:
  Delete "$DESKTOP\Visual Control.lnk"
  Delete "$SMPROGRAMS\Visual Control.lnk"
  DeleteRegKey HKCU "${APPKEY}"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
SectionEnd
