"""Test mesh processor fix"""

import sys
sys.path.insert(0, '.')

from app.postprocessing.mesh_processor import MeshProcessor
import trimesh
import numpy as np

print("Creating test mesh...")
mesh = trimesh.creation.box()
print(f"Original: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces")

print("\nCleaning mesh...")
cleaned = MeshProcessor.clean_mesh(mesh)
print(f"Cleaned: {len(cleaned.vertices)} vertices, {len(cleaned.faces)} faces")

print("\nTest PASSED - no AttributeError!")
