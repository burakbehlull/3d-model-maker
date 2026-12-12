#!/usr/bin/env python
"""Test backend imports and basic functionality"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test all critical imports"""
    print("Testing backend imports...")
    
    try:
        from app.config import settings
        print("✅ Config imported")
        
        from app.core.hardware import hardware_detector
        print("✅ Hardware detector imported")
        
        from app.core.job_queue import job_queue
        print("✅ Job queue imported")
        
        from app.core.memory_manager import memory_manager
        print("✅ Memory manager imported")
        
        from app.engines import get_engine, list_engines
        print("✅ Engines imported")
        
        from app.engines.mock import MockEngine
        print("✅ MockEngine imported")
        
        from app.preprocessing.image_utils import ImagePreprocessor
        print("✅ Image preprocessor imported")
        
        from app.preprocessing.background_removal import BackgroundRemover
        print("✅ Background remover imported")
        
        from app.models.job import Job, JobParameters, JobStatus
        print("✅ Job models imported")
        
        from app.models.hardware import HardwareProfile
        print("✅ Hardware models imported")
        
        # Test engine registry
        engines = list_engines()
        print(f"\n✅ Available engines: {[e.name for e in engines]}")
        
        # Test mock engine
        mock = get_engine("mock")
        if mock:
            print(f"✅ MockEngine accessible: {mock.display_name}")
        
        print("\n✅✅✅ ALL IMPORTS SUCCESSFUL ✅✅✅")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
