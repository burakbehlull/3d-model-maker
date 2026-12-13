"""Test Trimesh API methods used in mesh_processor.py"""

import sys
sys.path.insert(0, '.')

import trimesh
import numpy as np

print("Testing Trimesh API methods...")
print(f"Trimesh version: {trimesh.__version__}")
print()

# Create a simple test mesh
mesh = trimesh.creation.box()
print(f"Test mesh created: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces")
print()

# Test 1: merge_vertices
print("1. Testing merge_vertices()...")
try:
    mesh.merge_vertices()
    print("   ✅ merge_vertices() works")
except AttributeError as e:
    print(f"   ❌ merge_vertices() failed: {e}")

# Test 2: remove_unreferenced_vertices
print("2. Testing remove_unreferenced_vertices()...")
try:
    mesh.remove_unreferenced_vertices()
    print("   ✅ remove_unreferenced_vertices() works")
except AttributeError as e:
    print(f"   ❌ remove_unreferenced_vertices() failed: {e}")

# Test 3: trimesh.repair.fix_winding
print("3. Testing trimesh.repair.fix_winding()...")
try:
    trimesh.repair.fix_winding(mesh)
    print("   ✅ fix_winding() works")
except AttributeError as e:
    print(f"   ❌ fix_winding() failed: {e}")

# Test 4: trimesh.repair.fix_normals
print("4. Testing trimesh.repair.fix_normals()...")
try:
    trimesh.repair.fix_normals(mesh)
    print("   ✅ fix_normals() works")
except AttributeError as e:
    print(f"   ❌ fix_normals() failed: {e}")

# Test 5: trimesh.repair.fill_holes
print("5. Testing trimesh.repair.fill_holes()...")
try:
    trimesh.repair.fill_holes(mesh)
    print("   ✅ fill_holes() works")
except AttributeError as e:
    print(f"   ❌ fill_holes() failed: {e}")

# Test 6: Manual face filtering (our implementation)
print("6. Testing manual degenerate/duplicate face removal...")
try:
    valid_faces = []
    seen_faces = set()
    
    for face in mesh.faces:
        if len(set(face)) != 3:
            continue
        sorted_face = tuple(sorted(face))
        if sorted_face in seen_faces:
            continue
        seen_faces.add(sorted_face)
        valid_faces.append(face)
    
    new_mesh = trimesh.Trimesh(
        vertices=mesh.vertices,
        faces=np.array(valid_faces),
        process=False
    )
    print(f"   ✅ Manual filtering works: {len(mesh.faces)} -> {len(new_mesh.faces)} faces")
except Exception as e:
    print(f"   ❌ Manual filtering failed: {e}")

print()
print("✅ All Trimesh API tests completed!")
