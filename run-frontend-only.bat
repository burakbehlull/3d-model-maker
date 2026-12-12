@echo off
REM Quick launcher for frontend only (web mode without Tauri)

echo ========================================
echo   Universal 3D Studio - Frontend Only
echo ========================================
echo.

cd frontend

echo [1/2] Installing dependencies...
call npm install
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/2] Starting development server...
echo.
echo Frontend will be available at: http://localhost:5173
echo Backend should be running at: http://127.0.0.1:8000
echo.
echo Press Ctrl+C to stop the server
echo.

call npm run dev

pause
