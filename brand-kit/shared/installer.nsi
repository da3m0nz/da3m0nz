; The YoRHa Software installer for Windows (NSIS 3), shared by every YoRHa Software app.
; Copy it into the project as tools/installer.nsi and add the app's own steps where marked.
;
; makensis /DPRODUCT=RoozPod /DVERSION=1.2.0 /DYEAR=2026 /DSOURCE=build\Windows /DICON=icon.ico
;          /DART=tools\installer /DOUT=downloads\RoozPod-Windows-Setup.exe tools\installer.nsi
;
;   PRODUCT  the app's name; its program is <PRODUCT>.exe
;   DATA     optional: the folder name of the app's data under %APPDATA% and %LOCALAPPDATA%
;            (for example io.github.da3m0nz.RoozPod), deleted only when the person chooses so
;
; What every YoRHa Software installer does:
;   - installs for all users to C:\Program Files\YoRHa Software\<App>, after Windows asks for
;     administrator rights, with a Start menu shortcut in the "YoRHa Software" folder
;   - Welcome → Folder → Install → Finish; the welcome page says which version is installed
;   - an open copy of the app: Setup says it will close it (Cancel stops), then closes it
;   - an installed copy (any version) is removed first with its own uninstaller; settings stay,
;     and "open at sign-in" points at the new copy
;   - starts the app afterwards as the signed-in user, not as administrator
; The uninstaller has the same look: Welcome → what to remove → Uninstall → Finish. The
; person's data is deleted only if chosen (never in a silent uninstall, which updates use).
Unicode true
!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"

!ifndef VERSION
  !define VERSION "0.0.0"
!endif
!define PUBLISHER "YoRHa Software"
!define FOLDER "YoRHa Software"
!define EXE "${PRODUCT}.exe"
!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT}"
!define RUN_KEY "Software\Microsoft\Windows\CurrentVersion\Run"
!ifndef ART
  !define ART "${__FILEDIR__}\installer"
!endif

Name "${PRODUCT}"
Caption "${PRODUCT} ${VERSION} Setup"
ManifestDPIAware true
OutFile "${OUT}"
InstallDir "$PROGRAMFILES64\${FOLDER}\${PRODUCT}"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
BrandingText "© ${YEAR} ${PUBLISHER}"
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=0 "ProductName" "${PRODUCT}"
VIAddVersionKey /LANG=0 "CompanyName" "${PUBLISHER}"
VIAddVersionKey /LANG=0 "LegalCopyright" "© ${YEAR} ${PUBLISHER}"
VIAddVersionKey /LANG=0 "FileDescription" "${PRODUCT} Setup"
VIAddVersionKey /LANG=0 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=0 "ProductVersion" "${VERSION}"

Var Previous ; the version already installed, if any
Var Welcome  ; the welcome page's text
Var AtSignIn ; "open at sign-in" as it was, put back after the old copy is removed

!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_ABORTWARNING
!define MUI_WELCOMEFINISHPAGE_BITMAP "${ART}\installer-sidebar.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "${ART}\installer-sidebar.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP "${ART}\installer-header.bmp"
!define MUI_HEADERIMAGE_UNBITMAP "${ART}\installer-header.bmp"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Launch ${PRODUCT}"
!define MUI_FINISHPAGE_RUN_FUNCTION LaunchAsUser
!define MUI_WELCOMEPAGE_TEXT "$Welcome"
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE AskToClose
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!define MUI_WELCOMEPAGE_TITLE "Remove ${PRODUCT}"
!define MUI_WELCOMEPAGE_TEXT "This will remove ${PRODUCT} from this computer.$\r$\n$\r$\nYour settings are kept unless you choose to delete them on the next page.$\r$\n$\r$\nClick Next to continue."
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE un.AskToClose
!insertmacro MUI_UNPAGE_WELCOME
!define MUI_COMPONENTSPAGE_TEXT_TOP "Choose what to remove."
!insertmacro MUI_UNPAGE_COMPONENTS
!insertmacro MUI_UNPAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "${PRODUCT} has been removed"
!define MUI_FINISHPAGE_TEXT "${PRODUCT} is no longer on this computer.$\r$\n$\r$\nThank you for using it."
!insertmacro MUI_UNPAGE_FINISH
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  SetShellVarContext all
  SetRegView 64
  ; Reinstall where the app already is
  ReadRegStr $1 HKLM "${UNINSTALL_KEY}" "InstallLocation"
  ${If} $1 != ""
    StrCpy $INSTDIR $1
  ${EndIf}
  ReadRegStr $Previous HKLM "${UNINSTALL_KEY}" "DisplayVersion"
  ${If} $Previous != ""
    StrCpy $Welcome "${PRODUCT} $Previous is installed on this computer. Setup will remove it first, then install ${PRODUCT} ${VERSION}.$\r$\n$\r$\nYour settings are kept.$\r$\n$\r$\nClick Next to continue."
  ${Else}
    StrCpy $Welcome "Setup will install ${PRODUCT} ${VERSION} on this computer.$\r$\n$\r$\nClick Next to continue."
  ${EndIf}
FunctionEnd

Function un.onInit
  SetShellVarContext all
  SetRegView 64
FunctionEnd

; Start the app without administrator rights, as the signed-in user.
Function LaunchAsUser
  Exec '"$WINDIR\explorer.exe" "$INSTDIR\${EXE}"'
FunctionEnd

; Whether the app is open, and leaving the welcome page: if it is, say it will be closed.
!macro AskToClose UN
Function ${UN}IsOpen
  nsExec::ExecToStack 'cmd /c tasklist /FI "IMAGENAME eq ${EXE}" /NH | find /I "${EXE}"'
  Pop $0 ; 0 when found
  Pop $1
  Push $0
FunctionEnd

Function ${UN}AskToClose
  Call ${UN}IsOpen
  Pop $0
  ${If} $0 == 0
    MessageBox MB_OKCANCEL|MB_ICONINFORMATION "${PRODUCT} is open. Setup will close it to continue." /SD IDOK IDOK +2
    Abort
  ${EndIf}
FunctionEnd
!macroend
!insertmacro AskToClose ""
!insertmacro AskToClose "un."

; Close a running copy so its files can be replaced (also when Setup runs silently).
!macro CloseApp
  nsExec::Exec 'taskkill /IM ${EXE} /F'
  Sleep 800
!macroend

Section "${PRODUCT}"
  !insertmacro CloseApp
  ClearErrors
  ReadRegStr $AtSignIn HKCU "${RUN_KEY}" "${PRODUCT}"
  ; The installed copy goes first, with its own uninstaller (settings stay; _?= keeps it in
  ; place so Setup waits for it), then anything it left.
  ${If} ${FileExists} "$INSTDIR\Uninstall.exe"
    DetailPrint "Removing ${PRODUCT} $Previous"
    ExecWait '"$INSTDIR\Uninstall.exe" /S _?=$INSTDIR'
    Delete "$INSTDIR\Uninstall.exe"
  ${EndIf}
  RMDir /r "$INSTDIR"
  ; <- the app's own steps before copying (for example a runtime it needs)
  SetOutPath "$INSTDIR"
  File /r "${SOURCE}\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\${FOLDER}"
  CreateShortcut "$SMPROGRAMS\${FOLDER}\${PRODUCT}.lnk" "$INSTDIR\${EXE}"
  ; "open at sign-in" points at the new copy, if it was on (the old uninstaller removed it)
  ${If} $AtSignIn != ""
    WriteRegStr HKCU "${RUN_KEY}" "${PRODUCT}" '"$INSTDIR\${EXE}"'
  ${EndIf}
  WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayName" "${PRODUCT}"
  WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "${UNINSTALL_KEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\${EXE}"
  WriteRegStr HKLM "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "${UNINSTALL_KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKLM "${UNINSTALL_KEY}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoModify" 1
  WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoRepair" 1
SectionEnd

Section "-un.${PRODUCT}"
  !insertmacro CloseApp
  Delete "$SMPROGRAMS\${FOLDER}\${PRODUCT}.lnk"
  RMDir "$SMPROGRAMS\${FOLDER}"
  RMDir /r "$INSTDIR"
  RMDir "$INSTDIR\.." ; the "YoRHa Software" folder, if nothing else is in it
  DeleteRegKey HKLM "${UNINSTALL_KEY}"
  DeleteRegValue HKCU "${RUN_KEY}" "${PRODUCT}"
SectionEnd

; Off unless chosen (and never in a silent uninstall, which updates use).
Section /o "un.My settings and data" UnData
  SetShellVarContext current
!ifdef DATA
  RMDir /r "$APPDATA\${DATA}"
  RMDir /r "$LOCALAPPDATA\${DATA}"
!endif
  DeleteRegKey HKCU "Software\${PRODUCT}"
  SetShellVarContext all
SectionEnd

!insertmacro MUI_UNFUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${UnData} "Also delete your settings and everything ${PRODUCT} saved on this computer."
!insertmacro MUI_UNFUNCTION_DESCRIPTION_END
