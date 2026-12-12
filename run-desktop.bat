@echo off
REM Quick launcher for Tauri desktop app

echo ========================================
echo   Universal 3D Studio - Desktop App
echo ========================================
echo.

cd desktop-tauri

echo [1/2] Installing dependencies...
call npm install
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/2] Building and running desktop app...
echo NOTE: This requires Rust toolchain to be installed
echo.
echo Press Ctrl+C to stop the application
echo.

call npm run tauri dev

pause
