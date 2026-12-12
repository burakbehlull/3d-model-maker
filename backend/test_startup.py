#!/usr/bin/env python
"""Test backend startup and imports"""

import sys
from pathlib import Path

print("Testing backend imports...")
print("=" * 60)

try:
    print("✓ Python version:", sys.version.split()[0])
    
    import fastapi
    print("✓ FastAPI:", fastapi.__version__)
    
    import uvicorn
    print("✓ Uvicorn installed")
    
    import numpy
    print("✓ NumPy:", numpy.__version__)
    
    import trimesh
    print("✓ Trimesh:", trimesh.__version__)
    
    import PIL
    print("✓ Pillow:", PIL.__version__)
    
    from app.main import app
    print("✓ App imports successfully")
    
    from app.core.hardware import HardwareDetector
    print("✓ Hardware module OK")
    
    from app.engines.mock import MockEngine
    print("✓ Mock engine OK")
    
    print("=" * 60)
    print("✅ All core dependencies installed!")
    print("✅ Backend is ready to run!")
    print()
    print("Start backend with:")
    print("  python -m uvicorn app.main:app --reload")
    print()
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print()
    print("Install missing dependencies:")
    print("  python -m pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
