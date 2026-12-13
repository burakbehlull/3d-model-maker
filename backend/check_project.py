"""
Comprehensive project check - diagnose all issues
"""

import sys
import os
from pathlib import Path

print("=" * 60)
print("  3D MODEL MAKER - PROJECT DIAGNOSTIC")
print("=" * 60)
print()

issues = []
warnings = []

# 1. Check Python version
print("[1/10] Python Version Check...")
py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
print(f"  Python: {py_version}")
if sys.version_info < (3, 8):
    issues.append("Python version too old (need 3.8+)")
elif sys.version_info >= (3, 13):
    warnings.append("Python 3.13+ may have compatibility issues")
print()

# 2. Check PyTorch and CUDA
print("[2/10] PyTorch & CUDA Check...")
try:
    import torch
    print(f"  PyTorch: {torch.__version__}")
    cuda_available = torch.cuda.is_available()
    print(f"  CUDA Available: {cuda_available}")
    
    if cuda_available:
        print(f"  GPU: {torch.cuda.get_device_name(0)}")
        vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"  VRAM: {vram:.1f} GB")
        if vram < 4:
            warnings.append("Low VRAM (<4GB) - may cause OOM errors")
    else:
        issues.append("CUDA not available - GPU engines won't work")
except ImportError:
    issues.append("PyTorch not installed - run setup-gpu.bat")
print()

# 3. Check TripoSR
print("[3/10] TripoSR Check...")
try:
    from tsr.system import TSR
    print("  ✓ TripoSR installed")
except ImportError:
    issues.append("TripoSR not installed - run setup-triposr.bat")
print()

# 4. Check Core Dependencies
print("[4/10] Core Dependencies...")
deps = {
    'fastapi': 'FastAPI',
    'uvicorn': 'Uvicorn',
    'trimesh': 'Trimesh',
    'PIL': 'Pillow',
    'numpy': 'NumPy',
}

for module, name in deps.items():
    try:
        __import__(module)
        print(f"  ✓ {name}")
    except ImportError:
        issues.append(f"{name} not installed")
print()

# 5. Check Storage Directories
print("[5/10] Storage Directories...")
storage_dirs = [
    Path('storage'),
    Path('storage/uploads'),
    Path('storage/outputs'),
]

for dir_path in storage_dirs:
    if dir_path.exists():
        print(f"  ✓ {dir_path}")
    else:
        warnings.append(f"Directory missing: {dir_path}")
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"  ✓ Created {dir_path}")
        except:
            issues.append(f"Cannot create {dir_path}")
print()

# 6. Check .env file
print("[6/10] Environment Configuration...")
env_file = Path('../.env')
if env_file.exists():
    print("  ✓ .env file exists")
    with open(env_file) as f:
        content = f.read()
        if 'MOCK_3D_ENGINE=true' in content:
            warnings.append(".env has MOCK_3D_ENGINE=true (only test mode)")
else:
    warnings.append(".env file missing - using defaults")
print()

# 7. Check Engine Adapters
print("[7/10] Engine Adapters...")
adapters = [
    'app/engines/mock.py',
    'app/engines/adapters/triposr_adapter.py',
    'app/engines/adapters/trellis_adapter.py',
    'app/engines/adapters/hunyuan3d_adapter.py',
]

for adapter in adapters:
    if Path(adapter).exists():
        print(f"  ✓ {Path(adapter).name}")
    else:
        warnings.append(f"Adapter missing: {adapter}")
print()

# 8. Check Backend Main
print("[8/10] Backend Entry Point...")
if Path('app/main.py').exists():
    print("  ✓ app/main.py exists")
else:
    issues.append("app/main.py missing")
print()

# 9. Test Import
print("[9/10] Import Test...")
try:
    sys.path.insert(0, '.')
    from app.engines import list_engines
    engines = list_engines()
    print(f"  ✓ Registered engines: {len(engines)}")
    for engine in engines:
        print(f"    - {engine.display_name} ({engine.name})")
except Exception as e:
    issues.append(f"Engine import failed: {e}")
print()

# 10. Check Frontend
print("[10/10] Frontend Check...")
frontend_path = Path('../frontend')
if frontend_path.exists():
    print("  ✓ Frontend directory exists")
    
    if (frontend_path / 'package.json').exists():
        print("  ✓ package.json exists")
    else:
        warnings.append("Frontend package.json missing")
        
    if (frontend_path / 'node_modules').exists():
        print("  ✓ node_modules exists")
    else:
        warnings.append("Run 'npm install' in frontend/")
else:
    warnings.append("Frontend directory missing")
print()

# Summary
print("=" * 60)
print("  DIAGNOSTIC SUMMARY")
print("=" * 60)
print()

if not issues and not warnings:
    print("✅ ALL CHECKS PASSED!")
    print()
    print("Your project is ready. Next steps:")
    print("  1. Start backend: run-backend.bat")
    print("  2. Start frontend: run-frontend-only.bat")
    print("  3. Open: http://localhost:5173")
    print("  4. Select TripoSR engine and generate!")
else:
    if issues:
        print(f"❌ CRITICAL ISSUES ({len(issues)}):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        print()
    
    if warnings:
        print(f"⚠️  WARNINGS ({len(warnings)}):")
        for i, warning in enumerate(warnings, 1):
            print(f"  {i}. {warning}")
        print()
    
    print("RECOMMENDED ACTIONS:")
    if any('PyTorch' in i for i in issues):
        print("  → Run: setup-gpu.bat")
    if any('TripoSR' in i for i in issues):
        print("  → Run: setup-triposr.bat")
    if any('node_modules' in str(w) for w in warnings):
        print("  → Run: cd frontend && npm install")
    if any('MOCK_3D_ENGINE' in str(w) for w in warnings):
        print("  → Edit .env: MOCK_3D_ENGINE=false")

print()
print("=" * 60)
