Unicode True
Name "Visual Control"
OutFile "VisualControl.exe"
RequestExecutionLevel user
SilentInstall silent
Icon "VisualControl.ico"
VIProductVersion "${VC_VERSION}.0"
VIAddVersionKey "ProductName" "Visual Control"
VIAddVersionKey "FileDescription" "Visual Control"
VIAddVersionKey "LegalCopyright" "Visual Control"
VIAddVersionKey "FileVersion" "${VC_VERSION}"
Section
  SetOutPath "$EXEDIR"
  ClearErrors
  Exec '"$EXEDIR\runtime\pythonw.exe" -I -B "$EXEDIR\desktop_entry.pyw"'
  IfErrors 0 done
  MessageBox MB_ICONSTOP "No se pudo abrir el motor. Vuelve a ejecutar el instalador de Visual Control."
  done:
SectionEnd
