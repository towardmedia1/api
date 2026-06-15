@echo off
echo ========================================
echo   Video Player Tool - Quick Start
echo ========================================
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [Node.js detected]
    echo.
    echo Checking dependencies...
    
    if not exist "node_modules\" (
        echo Installing dependencies...
        call npm install
    )
    
    echo.
    echo Starting Node.js server...
    echo Server will be available at: http://localhost:3000
    echo Press Ctrl+C to stop the server
    echo.
    call npm start
    goto :end
)

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [Python detected]
    echo.
    echo Checking dependencies...
    python -c "import flask" 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo Installing dependencies...
        pip install -r requirements.txt
    )
    
    echo.
    echo Starting Python server...
    echo Server will be available at: http://localhost:3000
    echo Press Ctrl+C to stop the server
    echo.
    python server.py
    goto :end
)

echo ERROR: Neither Node.js nor Python found!
echo Please install Node.js from: https://nodejs.org/
echo Or Python from: https://www.python.org/
pause

:end
