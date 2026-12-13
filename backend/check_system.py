"""Check system GPU and CUDA availability"""

import sys
import platform

print("=" * 50)
print("SYSTEM CHECK")
print("=" * 50)

# System info
print(f"\nOS: {platform.system()} {platform.release()}")
print(f"Python: {sys.version.split()[0]}")

# Check PyTorch
try:
    import torch
    print(f"\nPyTorch: {torch.__version__}")
    print(f"CUDA Available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"CUDA Version: {torch.version.cuda}")
        print(f"GPU Count: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
            props = torch.cuda.get_device_properties(i)
            print(f"  VRAM: {props.total_memory / 1024**3:.1f} GB")
    else:
        print("\n⚠️ CUDA not available. Possible reasons:")
        print("  1. No NVIDIA GPU installed")
        print("  2. PyTorch CPU-only version installed")
        print("  3. CUDA drivers not installed")
except ImportError:
    print("\n❌ PyTorch not installed")

# Check if NVIDIA GPU exists (Windows)
if platform.system() == "Windows":
    print("\n" + "=" * 50)
    print("CHECKING NVIDIA GPU...")
    print("=" * 50)
    import subprocess
    try:
        result = subprocess.run(
            ["wmic", "path", "win32_VideoController", "get", "name"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print("\nInstalled Graphics Cards:")
        print(result.stdout)
        
        if "NVIDIA" in result.stdout:
            print("✅ NVIDIA GPU detected!")
            print("\n⚠️ But PyTorch can't access it.")
            print("Solution: Install PyTorch with CUDA support")
            print("  pip uninstall torch")
            print("  pip install torch --index-url https://download.pytorch.org/whl/cu118")
        else:
            print("❌ No NVIDIA GPU detected")
            print("\nYour options:")
            print("  1. Use Cloud GPU services (Replicate, RunPod)")
            print("  2. Use CPU-only engines (very slow)")
            print("  3. Rent a GPU server")
    except Exception as e:
        print(f"Could not check GPU: {e}")

print("\n" + "=" * 50)
