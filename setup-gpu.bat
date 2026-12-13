@echo off
REM GPU Setup Script - Install PyTorch with CUDA support

echo ========================================
echo   GPU Setup - CUDA PyTorch Installation
echo ========================================
echo.

echo [Step 1/4] Checking current PyTorch...
python -c "import torch; print('Current PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available())" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo PyTorch not installed yet
)

echo.
echo [Step 2/4] Uninstalling CPU-only PyTorch...
pip uninstall -y torch torchvision torchaudio

echo.
echo [Step 3/4] Installing PyTorch with CUDA 11.8...
echo This will download ~2-3 GB, please wait...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo.
echo [Step 4/4] Verifying GPU access...
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA Available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'Not detected')"

echo.
echo ========================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] GPU setup complete!
    echo Now you can use GPU-accelerated engines.
) else (
    echo [ERROR] Something went wrong.
    echo Please check NVIDIA drivers are installed.
)
echo ========================================
pause
