; L'appli s'appelait « Dionysos Glass » jusqu'à la 2026.12.1 : son installeur posait un autre dossier et un autre
; raccourci. On la retire avant de poser celle-ci ; les réglages et la session, rangés ailleurs, restent.
!macro NSIS_HOOK_PREINSTALL
  IfFileExists "$LOCALAPPDATA\Dionysos Glass\uninstall.exe" 0 dionysos_no_old
    DetailPrint "Removing Dionysos Glass, the former name of this app"
    ExecWait '"$LOCALAPPDATA\Dionysos Glass\uninstall.exe" /S _?=$LOCALAPPDATA\Dionysos Glass'
    Delete "$LOCALAPPDATA\Dionysos Glass\uninstall.exe"
    RMDir "$LOCALAPPDATA\Dionysos Glass"
  dionysos_no_old:
!macroend
