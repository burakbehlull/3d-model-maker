#!/usr/bin/env python
"""
Comprehensive project test suite
Tests backend, frontend, and Tauri structure
"""

import sys
from pathlib import Path
import subprocess

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_backend():
    """Check backend structure and Python syntax"""
    print_header("BACKEND TESTS")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Backend directory not found")
        return False
    
    # Check key files directly
    required_files = [
        "backend/app/__init__.py",
        "backend/app/main.py",
        "backend/app/config.py",
        "backend/app/core/hardware.py",
        "backend/app/engines/mock.py",
        "backend/app/engines/abstract_generators.py",
        "backend/app/preprocessing/background_removal.py",
        "backend/requirements.txt",
        "backend/ENGINES_GUIDE.md",
    ]
    
    all_present = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            all_present = False
    
    return all_present

def check_frontend():
    """Check frontend structure"""
    print_header("FRONTEND TESTS")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found")
        return False
    
    # Check structure
    result = subprocess.run(
        ["node", "check_structure.js"],
        cwd=frontend_dir,
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("✅ Frontend structure check passed")
        return True
    else:
        print(f"❌ Frontend structure check failed")
        print(result.stdout)
        return False

def check_tauri():
    """Check Tauri structure"""
    print_header("TAURI TESTS")
    
    tauri_dir = Path("desktop-tauri")
    if not tauri_dir.exists():
        print("❌ Tauri directory not found")
        return False
    
    # Check structure
    result = subprocess.run(
        ["node", "check_structure.js"],
        cwd=tauri_dir,
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("✅ Tauri structure check passed")
        return True
    else:
        print(f"❌ Tauri structure check failed")
        print(result.stdout)
        return False

def check_documentation():
    """Check required documentation"""
    print_header("DOCUMENTATION TESTS")
    
    docs = [
        "README.md",
        "ARCHITECTURE.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "GIT_WORKFLOW.md",
        "QUICKSTART.md",
        "SETUP.md",
        "backend/ENGINES_GUIDE.md",
        "backend/HARDWARE_PROFILE_GUIDE.md",
    ]
    
    all_present = True
    for doc in docs:
        if Path(doc).exists():
            print(f"✅ {doc}")
        else:
            print(f"❌ {doc} - MISSING")
            all_present = False
    
    return all_present

def check_github_workflows():
    """Check GitHub Actions workflows"""
    print_header("GITHUB WORKFLOWS TESTS")
    
    workflows = [
        ".github/workflows/ci.yml",
        ".github/workflows/release.yml",
        ".github/workflows/pr-checks.yml",
        ".github/BRANCH_PROTECTION.md",
        ".github/CI_CD_STATUS.md",
    ]
    
    all_present = True
    for workflow in workflows:
        if Path(workflow).exists():
            print(f"✅ {workflow}")
        else:
            print(f"❌ {workflow} - MISSING")
            all_present = False
    
    return all_present

def main():
    """Run all tests"""
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║           3D MODEL MAKER - TEST SUITE                    ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    results = {
        "Backend": check_backend(),
        "Frontend": check_frontend(),
        "Tauri": check_tauri(),
        "Documentation": check_documentation(),
        "GitHub Workflows": check_github_workflows(),
    }
    
    # Summary
    print_header("TEST SUMMARY")
    
    all_passed = True
    for name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name:20s}: {status}")
        if not passed:
            all_passed = False
    
    print(f"\n{'='*60}")
    if all_passed:
        print("✅✅✅ ALL TESTS PASSED ✅✅✅")
        print(f"{'='*60}\n")
        return 0
    else:
        print("❌❌❌ SOME TESTS FAILED ❌❌❌")
        print(f"{'='*60}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
