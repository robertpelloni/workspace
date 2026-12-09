@echo off
:: RESET_WORKSPACE.bat - thin launcher for the CANONICAL script at
:: unitedcore/tools/reset/RESET_WORKSPACE.ps1 (tracked there so it is versioned;
:: this .bat is the double-click entry point). See that file
:: for WHY: the old blanket-taskkill version was rewritten 2026-12-08 after it
:: proved to be a machine-scale landmine - it killed the agent runtime, the QA
:: scheduled tasks mid-flight, and any in-flight git push).
::
::   RESET_WORKSPACE.bat          -> dry-run (list matching dev processes)
::   RESET_WORKSPACE.bat RESET    -> kill them (infrastructure never touched)
setlocal
if /I "%~1"=="RESET" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\hyper\workspace\unitedcore\tools\reset\RESET_WORKSPACE.ps1" -Reset
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\hyper\workspace\unitedcore\tools\reset\RESET_WORKSPACE.ps1"
)
endlocal
