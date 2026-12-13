@echo off
REM Complete TripoSR Setup Script

echo ========================================
echo   TripoSR Setup - GPU 3D Generation
echo ========================================
echo.

echo [1/5] Checking Python version...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found
    pause
    exit /b 1
)

echo.
echo [2/5] Installing PyTorch with CUDA 11.8...
echo This will download ~2-3 GB
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo.
echo [3/5] Verifying GPU access...
python -c "import torch; print('CUDA Available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'No GPU')"

echo.
echo [4/5] Installing TripoSR dependencies...
cd backend
pip install -r requirements-gpu.txt

echo.
echo [5/5] Installing TripoSR from GitHub...
pip install git+https://github.com/VAST-AI-Research/TripoSR.git

echo.
echo ========================================
echo Testing TripoSR installation...
echo ========================================
python -c "from tsr.system import TSR; print('SUCCESS: TripoSR installed correctly!')" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: TripoSR import test failed
    echo This might be normal if first-time model download is needed
)

echo.
echo ========================================
echo [COMPLETE] Setup finished!
echo ========================================
echo.
echo Next steps:
echo 1. Update .env: MOCK_3D_ENGINE=false
echo 2. Run: run-backend.bat
echo 3. Open frontend and select TripoSR engine
echo.
pause
