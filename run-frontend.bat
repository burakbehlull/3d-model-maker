@echo off
echo ========================================
echo Starting Frontend Dev Server
echo ========================================
title Frontend Dev Server
echo.
echo Checking dependencies...
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
    echo.
)
echo.
echo Frontend URL: http://localhost:5173
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

call npm run dev
