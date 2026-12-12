@echo off
echo ========================================
echo Building Frontend for Production
echo ========================================
echo.

echo Checking dependencies...
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
    echo.
)

echo Building...
call npm run build

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Output: frontend/dist/
echo.
echo Backend can now serve the frontend at:
echo   http://127.0.0.1:8000/app
echo.
pause
