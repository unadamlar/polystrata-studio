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

!include "FileFunc.nsh"
!include "LogicLib.nsh"
Var ParentPID
Var Stage

Section
    ${GetParameters} $0
    ${GetOptions} $0 "/UPDATE=" $ParentPID
    ${If} $ParentPID != ""
        StrCpy $INSTDIR "$EXEDIR"
        IfFileExists "$INSTDIR\app\manager.py" +2
        Abort "PolyStudio installation not found."
        ClearErrors
        GetTempFileName $Stage "$INSTDIR"
        IfErrors 0 +2
        Abort "Cannot prepare the update in $INSTDIR."
        Delete "$Stage"
        SetOutPath "$Stage\new"
    ${Else}
        SetOutPath "$INSTDIR\app"
    ${EndIf}
    File /r "app\*"
    ${If} $ParentPID != ""
        SetOutPath "$INSTDIR"
        System::Call 'kernel32::OpenProcess(i 0x100000, i 0, i $ParentPID) p.r1'
        ${If} $1 != 0
            System::Call 'kernel32::WaitForSingleObject(p r1, i 30000) i.r2'
            System::Call 'kernel32::CloseHandle(p r1)'
            IntCmp $2 0 +2
            Goto failed
        ${EndIf}
        ClearErrors
        Rename "$INSTDIR\app" "$Stage\previous"
        IfErrors failed
        Rename "$Stage\new" "$INSTDIR\app"
        IfErrors restore
        Exec '"$INSTDIR\app\python\pythonw.exe" -I -B -X utf8 "$INSTDIR\app\manager.py"'
        IfErrors restore
        RMDir /r "$Stage"
        SetAutoClose true
    ${EndIf}
    CreateShortcut "$SMPROGRAMS\PolyStudio.lnk" "$INSTDIR\app\python\pythonw.exe" '-I -B -X utf8 "$INSTDIR\app\manager.py"' "$INSTDIR\app\PolyStudio.ico"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "${KEY}" "DisplayName" "PolyStudio"
    WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\app\PolyStudio.ico"
    WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    Goto done
restore:
    Rename "$INSTDIR\app" "$Stage\new"
    ClearErrors
    Rename "$Stage\previous" "$INSTDIR\app"
    IfErrors 0 failed
    Abort "Restore the previous copy from $Stage\previous."
failed:
    RMDir /r "$Stage"
    MessageBox MB_OK "Could not update PolyStudio. Close all copies and try again." /SD IDOK
    Abort
done:
SectionEnd

Section "Uninstall"
    Delete "$SMPROGRAMS\PolyStudio.lnk"
    DeleteRegKey HKCU "${KEY}"
    RMDir /r "$INSTDIR\app"
    Delete "$INSTDIR\PolyStudio-Update.exe"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
SectionEnd
