@echo off
setlocal EnableExtensions

rem Remap a Forge 1.12.2 mod JAR from SRG names to MCP names.
rem Usage:
rem   remap_jar.bat "path\to\mod.jar"
rem   remap_jar.bat "path\to\mod.jar" "path\to\mod-mcp.jar"
rem You can also drag a JAR onto this script.

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0remap_jar.ps1" %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" (
    echo.
    echo Remap failed. Exit code: %RESULT%
)
if "%~1"=="" pause
exit /b %RESULT%
