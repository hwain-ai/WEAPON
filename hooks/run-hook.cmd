: << 'CMDBLOCK'
@echo off
REM Cross-platform polyglot wrapper for hook scripts.
REM On Windows: cmd.exe runs the batch portion, which finds and calls bash.
REM On Unix: the shell interprets this as a script (: is a no-op in bash).
REM
REM Hook scripts use extensionless filenames (e.g. "session-start" not
REM "session-start.sh") so Claude Code's Windows auto-detection -- which
REM prepends "bash" to any command containing .sh -- doesn't interfere.
REM
REM Usage: run-hook.cmd <script-name> [args...]

if "%~1"=="" (
    echo run-hook.cmd: missing script name >&2
    exit /b 1
)

set "HOOK_DIR=%~dp0"

REM Try Git for Windows bash in standard locations
if exist "C:\Program Files\Git\bin\bash.exe" (
    "C:\Program Files\Git\bin\bash.exe" "%HOOK_DIR%%~1" %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %ERRORLEVEL%
)
if exist "C:\Program Files (x86)\Git\bin\bash.exe" (
    "C:\Program Files (x86)\Git\bin\bash.exe" "%HOOK_DIR%%~1" %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %ERRORLEVEL%
)

REM Try bash on PATH. This may be Git Bash, MSYS2, Cygwin, or WSL's
REM WindowsApps bash shim.
where bash >nul 2>nul
if %ERRORLEVEL% equ 0 (
    for /f "delims=" %%B in ('where bash') do (
        set "BASH_EXE=%%B"
        goto :FOUND_BASH
    )
)
goto :NO_BASH

:FOUND_BASH
echo %BASH_EXE% | findstr /I "\\WindowsApps\\bash.exe" >nul 2>nul
if %ERRORLEVEL% equ 0 (
    for /f "usebackq delims=" %%P in (`powershell -NoProfile -ExecutionPolicy Bypass -Command "$p = Resolve-Path -LiteralPath '%HOOK_DIR%%~1'; $full = $p.Path; $drive = $full.Substring(0,1).ToLowerInvariant(); $rest = $full.Substring(2).Replace('\','/'); Write-Output ('/mnt/' + $drive + $rest)"`) do set "SCRIPT_PATH=%%P"
    bash "%SCRIPT_PATH%" %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %ERRORLEVEL%
)

:REM For Git Bash/MSYS/Cygwin discovered on PATH.
"%BASH_EXE%" "%HOOK_DIR%%~1" %2 %3 %4 %5 %6 %7 %8 %9
exit /b %ERRORLEVEL%

:NO_BASH
REM No bash found - fail loudly so users know the hook did not run.
echo run-hook.cmd: bash not found. Install Git Bash or put bash on PATH. >&2
exit /b 1
CMDBLOCK

# Unix: run the named script directly
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_NAME="$1"
shift
exec bash "${SCRIPT_DIR}/${SCRIPT_NAME}" "$@"
