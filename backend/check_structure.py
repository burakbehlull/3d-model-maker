#!/usr/bin/env python
"""Check backend file structure"""

from pathlib import Path

def check_structure():
    """Check if all required files exist"""
    print("Checking backend structure...\n")
    
    required_files = [
        "app/__init__.py",
        "app/main.py",
        "app/config.py",
        "app/core/__init__.py",
        "app/core/hardware.py",
        "app/core/job_queue.py",
        "app/core/memory_manager.py",
        "app/models/__init__.py",
        "app/models/job.py",
        "app/models/hardware.py",
        "app/engines/__init__.py",
        "app/engines/base.py",
        "app/engines/mock.py",
        "app/engines/abstract_generators.py",
        "app/engines/adapters/__init__.py",
        "app/engines/adapters/trellis_adapter.py",
        "app/engines/adapters/hunyuan3d_adapter.py",
        "app/preprocessing/__init__.py",
        "app/preprocessing/background_removal.py",
        "app/preprocessing/image_utils.py",
        "app/postprocessing/__init__.py",
        "app/postprocessing/mesh_processor.py",
        "app/postprocessing/mesh_exporter.py",
        "app/api/__init__.py",
        "app/api/v1/__init__.py",
        "app/api/v1/jobs.py",
        "app/api/v1/hardware.py",
        "app/api/v1/engines.py",
        "requirements.txt",
        "ENGINES_GUIDE.md",
        "HARDWARE_PROFILE_GUIDE.md",
        "MESH_PROCESSING_GUIDE.md",
    ]
    
    missing = []
    present = []
    
    for file_path in required_files:
        full_path = Path(file_path)
        if full_path.exists():
            present.append(file_path)
            print(f"✅ {file_path}")
        else:
            missing.append(file_path)
            print(f"❌ {file_path} - MISSING")
    
    print(f"\n{'='*60}")
    print(f"Present: {len(present)}/{len(required_files)}")
    print(f"Missing: {len(missing)}/{len(required_files)}")
    
    if missing:
        print(f"\n❌ Missing files:")
        for f in missing:
            print(f"   - {f}")
        return False
    else:
        print(f"\n✅✅✅ ALL FILES PRESENT ✅✅✅")
        return True

if __name__ == "__main__":
    import sys
    success = check_structure()
    sys.exit(0 if success else 1)
