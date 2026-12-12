@echo off
echo ========================================
echo   Service Status Check
echo ========================================
echo.

echo [1/2] Testing Backend (http://127.0.0.1:8000)...
curl -s http://127.0.0.1:8000/api/v1/health >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Backend is RUNNING
    curl -s http://127.0.0.1:8000/api/v1/engines/ | python -m json.tool 2>nul
) else (
    echo [ERROR] Backend is NOT RUNNING
    echo Run: run-backend.bat
)

echo.
echo [2/2] Testing Frontend (http://localhost:5173)...
curl -s http://localhost:5173 >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Frontend is RUNNING
    echo Open in browser: http://localhost:5173
) else (
    echo [ERROR] Frontend is NOT RUNNING
    echo Run: run-frontend-only.bat
)

echo.
echo ========================================
pause
