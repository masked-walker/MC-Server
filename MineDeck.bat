@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python -B minedeck\server.py
) else (
    py -3 -B minedeck\server.py
)
if errorlevel 1 (
    echo MineDeck requires Python 3.9 or newer. See MineDeck.md.
    pause
    exit /b 1
)
