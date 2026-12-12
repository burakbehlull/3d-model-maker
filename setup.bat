@echo off
echo ========================================
echo 3D Model Maker - Setup Script
echo ========================================
echo.

echo [1/5] Creating directories...
if not exist "storage\uploads" mkdir "storage\uploads"
if not exist "storage\cache" mkdir "storage\cache"
if not exist "storage\outputs" mkdir "storage\outputs"
if not exist "logs" mkdir "logs"
echo ✓ Directories created
echo.

echo [2/5] Checking Python...
python --version
if errorlevel 1 (
    echo ✗ Python not found! Please install Python 3.10+
    pause
    exit /b 1
)
echo ✓ Python found
echo.

echo [3/5] Installing backend dependencies...
cd backend
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn[standard] python-multipart pydantic-settings
python -m pip install numpy trimesh pillow psutil loguru aiofiles
python -m pip install python-dotenv pytest httpx
echo ✓ Backend dependencies installed
cd ..
echo.

echo [4/5] Checking Node.js...
where node >nul 2>&1
if errorlevel 1 (
    echo ! Node.js not found - skipping frontend setup
    echo   Install Node.js from https://nodejs.org/ and run:
    echo   cd frontend ^&^& npm install
) else (
    node --version
    echo ✓ Node.js found
    echo.
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    echo ✓ Frontend dependencies installed
    cd ..
)
echo.

echo [5/5] Setup complete!
echo.
echo ========================================
echo Next steps:
echo ========================================
echo.
echo Backend:
echo   cd backend
echo   python -m uvicorn app.main:app --reload
echo.
echo Frontend (if Node.js installed):
echo   cd frontend
echo   npm run dev
echo.
echo Desktop App (if Node.js installed):
echo   cd desktop-tauri
echo   npm install
echo   npm run tauri dev
echo.
echo ========================================
pause
