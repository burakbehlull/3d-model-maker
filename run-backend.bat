@echo off
echo ========================================
echo Starting Backend Server
echo ========================================
title Backend Server
echo.
echo Backend URL: http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
