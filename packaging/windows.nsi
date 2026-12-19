Unicode true
Name "PolyStudio"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\PolyStudio"
RequestExecutionLevel user
Icon "app\PolyStudio.ico"
UninstallIcon "app\PolyStudio.ico"
SetCompressor /SOLID lzma
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\PolyStudio"

Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section
    SetOutPath "$INSTDIR\app"
    File /r "app\*"
    CreateShortcut "$SMPROGRAMS\PolyStudio.lnk" "$INSTDIR\app\python\pythonw.exe" '-I -B -X utf8 "$INSTDIR\app\manager.py"' "$INSTDIR\app\PolyStudio.ico"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "${KEY}" "DisplayName" "PolyStudio"
    WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\app\PolyStudio.ico"
    WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd

Section "Uninstall"
    Delete "$SMPROGRAMS\PolyStudio.lnk"
    DeleteRegKey HKCU "${KEY}"
    RMDir /r "$INSTDIR\app"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
SectionEnd
