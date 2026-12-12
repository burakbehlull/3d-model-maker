# Mesh Processing & Export Guide

## 📚 Overview

The mesh post-processing system provides comprehensive tools for cleaning, optimizing, and exporting 3D models in multiple formats.

---

## 🛠️ Features

### Mesh Processing

✅ **Mesh Cleaning:**
- Remove duplicate vertices and faces
- Remove degenerate faces
- Remove unreferenced vertices
- Remove small isolated components

✅ **Normal Fixing:**
- Fix winding order
- Ensure consistent face orientation
- Recompute vertex normals

✅ **Watertight Generation:**
- Hole filling
- Convex hull generation
- Manifold verification

✅ **3D Print Optimization:**
- Make mesh watertight
- Fix normals
- Remove small components
- Verify printability

✅ **Mesh Simplification:**
- Quadric decimation
- Target face count or reduction factor
- Aggressive mode for maximum reduction

### Export Formats

| Format | Extension | Use Case | Features |
|--------|-----------|----------|----------|
| **GLB** | `.glb` | Web, AR/VR | Binary glTF, textures, animations |
| **STL** | `.stl` | 3D Printing | Binary/ASCII, watertight |
| **OBJ** | `.obj` | Universal | Normals, UVs, MTL materials |
| **PLY** | `.ply` | Point clouds | Binary/ASCII, colors |
| **3MF** | `.3mf` | 3D Printing | Manufacturing metadata |

---

## 🔧 Mesh Processing API

### Basic Usage

```python
from app.postprocessing.mesh_processor import mesh_processor
import trimesh

# Load mesh
mesh = trimesh.load("model.glb")

# Clean mesh
mesh = mesh_processor.clean_mesh(mesh)

# Fix normals
mesh = mesh_processor.fix_normals(mesh)

# Make watertight
mesh, success = mesh_processor.make_watertight(mesh)

# Get mesh info
info = mesh_processor.get_mesh_info(mesh)
print(info)
```

### Advanced Processing

#### Mesh Cleaning

```python
# Basic cleaning
mesh = mesh_processor.clean_mesh(mesh, aggressive=False)

# Aggressive cleaning (removes small components)
mesh = mesh_processor.clean_mesh(mesh, aggressive=True)
```

**What it does:**
- Merges duplicate vertices
- Removes degenerate faces (zero area)
- Removes duplicate faces
- Removes unreferenced vertices
- (Aggressive) Keeps only largest component

#### Normal Fixing

```python
mesh = mesh_processor.fix_normals(mesh)
```

**What it does:**
- Fixes winding order (clockwise/counter-clockwise consistency)
- Ensures all face normals point outward
- Recomputes vertex normals

#### Watertight Generation

```python
# Auto method (tries filling, then convex hull)
mesh, success = mesh_processor.make_watertight(mesh, method="auto")

# Fill holes only
mesh, success = mesh_processor.make_watertight(mesh, method="fill_holes")

# Convex hull (guaranteed watertight, but changes shape)
mesh, success = mesh_processor.make_watertight(mesh, method="convex_hull")

if not success:
    print("Warning: Could not make mesh watertight")
```

**When to use:**
- 3D printing (requires watertight mesh)
- Volume calculations
- Physics simulations

#### Mesh Decimation

```python
# Reduce to target face count
mesh = mesh_processor.decimate_mesh(mesh, target_faces=10000)

# Reduce by percentage
mesh = mesh_processor.decimate_mesh(mesh, reduction_factor=0.5)  # 50% reduction

# Aggressive decimation
mesh = mesh_processor.decimate_mesh(
    mesh,
    target_faces=5000,
    aggressive=True
)
```

**Use cases:**
- Web optimization (reduce file size)
- Real-time rendering
- LOD (Level of Detail) generation

#### 3D Print Optimization

```python
mesh = mesh_processor.optimize_for_3d_printing(
    mesh,
    make_solid=True,          # Make watertight
    fix_normals=True,         # Fix orientation
    remove_small_components=True  # Remove small parts
)
```

**Output:**
- Cleaned mesh
- Fixed normals
- Watertight (if possible)
- Manifold verification

**Checks performed:**
```python
info = mesh_processor.get_mesh_info(mesh)
print(f"Watertight: {info['is_watertight']}")
print(f"Manifold: {info['is_winding_consistent']}")
print(f"Volume: {info['volume']} mm³")
```

#### PyMeshLab Processing (Optional)

If PyMeshLab is installed, advanced operations are available:

```python
mesh = mesh_processor.process_with_pymeshlab(
    mesh,
    operations=[
        'remove_duplicate_vertices',
        'remove_duplicate_faces',
        'repair_non_manifold',
        'close_holes',
        'smooth'
    ]
)
```

**Installation:**
```bash
pip install pymeshlab
```

---

## 📤 Export API

### Basic Usage

```python
from app.postprocessing.mesh_exporter import mesh_exporter
import trimesh

mesh = trimesh.load("input.glb")

# Export to different formats
mesh_exporter.export_glb(mesh, "output.glb")
mesh_exporter.export_stl(mesh, "output.stl")
mesh_exporter.export_obj(mesh, "output.obj")
mesh_exporter.export_ply(mesh, "output.ply")
mesh_exporter.export_3mf(mesh, "output.3mf")
```

### Format-Specific Options

#### GLB Export

```python
mesh_exporter.export_glb(
    mesh,
    "output.glb",
    include_normals=True,  # Include vertex normals
    include_colors=True    # Include vertex colors
)
```

**Features:**
- Binary glTF format
- Embeds textures and materials
- Best for web and AR/VR
- Smallest file size with textures

#### STL Export

```python
mesh_exporter.export_stl(
    mesh,
    "output.stl",
    binary=True  # True = binary (smaller), False = ASCII (readable)
)
```

**Features:**
- Industry standard for 3D printing
- Binary or ASCII format
- No color or texture support
- Watertight meshes recommended

#### OBJ Export

```python
mesh_exporter.export_obj(
    mesh,
    "output.obj",
    include_normals=True,   # Vertex normals
    include_texture=True    # UV coordinates
)
```

**Features:**
- Universal format
- Text-based (human readable)
- Supports materials (MTL file)
- Good for editing in other software

#### PLY Export

```python
mesh_exporter.export_ply(
    mesh,
    "output.ply",
    binary=True,           # Binary or ASCII
    include_colors=True    # Vertex colors
)
```

**Features:**
- Polygon file format
- Supports vertex colors
- Good for point clouds
- Research and academic use

#### 3MF Export

```python
try:
    mesh_exporter.export_3mf(mesh, "output.3mf")
except ValueError as e:
    print(f"3MF export failed: {e}")
    # Fallback to STL
    mesh_exporter.export_stl(mesh, "output.stl")
```

**Features:**
- 3D Manufacturing Format
- Successor to STL for 3D printing
- Supports metadata and multiple objects
- **Requires py3mf library** (optional)

**Installation:**
```bash
pip install py3mf
```

**Fallback:** If py3mf not installed, STL is used instead.

### Generic Export

```python
# Export to any format
mesh_exporter.export_to_format(
    mesh,
    "output.glb",
    format="glb",
    # Format-specific options
    include_normals=True
)
```

### Format Conversion

```python
# Convert between formats
mesh_exporter.convert_format(
    input_path="model.glb",
    output_path="model.stl",
    output_format="stl",  # Optional, inferred from path
    process=True          # Apply basic cleaning
)
```

---

## 🌐 REST API

### Export Endpoint

```http
GET /api/v1/jobs/{job_id}/export?format=glb|stl|obj|ply|3mf
```

**Example:**

```bash
# Export as GLB (original)
curl http://localhost:8000/api/v1/jobs/abc123/export?format=glb \
  -o model.glb

# Export as STL (3D printing)
curl http://localhost:8000/api/v1/jobs/abc123/export?format=stl \
  -o model.stl

# Export as OBJ (universal)
curl http://localhost:8000/api/v1/jobs/abc123/export?format=obj \
  -o model.obj
```

**Response:**
- File download with appropriate Content-Type
- Filename: `{job_id}.{format}`

**Errors:**

```json
// Job not found
{
  "detail": "Job abc123 not found"
}

// Job not completed
{
  "detail": "Job is not completed yet. Current status: generating_mesh"
}

// Unsupported format
{
  "detail": "Unsupported format: xyz. Supported: glb, stl, obj, ply, 3mf"
}

// 3MF library missing
{
  "detail": "3MF format not supported. Install py3mf library for 3MF export. Alternatively, use STL format for 3D printing."
}
```

---

## 🎯 Use Cases

### 1. Web Viewer

```python
# Optimize for web
mesh = mesh_processor.clean_mesh(mesh)
mesh = mesh_processor.decimate_mesh(mesh, target_faces=50000)
mesh_exporter.export_glb(mesh, "web_model.glb")
```

**Result:**
- Small file size
- Fast loading
- Preserves textures

### 2. 3D Printing

```python
# Prepare for printing
mesh = mesh_processor.optimize_for_3d_printing(mesh)

# Check printability
info = mesh_processor.get_mesh_info(mesh)
if not info['is_watertight']:
    print("⚠️ Warning: Mesh is not watertight")
    
# Export
mesh_exporter.export_stl(mesh, "print_model.stl", binary=True)
# or
mesh_exporter.export_3mf(mesh, "print_model.3mf")
```

**Output:**
- Watertight mesh
- Fixed normals
- No small artifacts
- Ready to slice

### 3. Game Assets

```python
# High detail (hero asset)
mesh_high = mesh_processor.clean_mesh(mesh)
mesh_exporter.export_glb(mesh_high, "hero_high.glb")

# Medium detail (LOD1)
mesh_mid = mesh_processor.decimate_mesh(mesh, reduction_factor=0.5)
mesh_exporter.export_glb(mesh_mid, "hero_mid.glb")

# Low detail (LOD2)
mesh_low = mesh_processor.decimate_mesh(mesh, reduction_factor=0.75)
mesh_exporter.export_glb(mesh_low, "hero_low.glb")
```

**Result:**
- Multiple LOD levels
- Optimized for performance
- Preserves visual quality

### 4. Universal Export

```python
# Export to all formats for maximum compatibility
formats = ["glb", "stl", "obj", "ply"]

for fmt in formats:
    try:
        mesh_exporter.export_to_format(mesh, f"model.{fmt}", fmt)
        print(f"✅ Exported {fmt.upper()}")
    except Exception as e:
        print(f"❌ {fmt.upper()} export failed: {e}")
```

---

## 🔍 Mesh Quality Checks

### Get Mesh Information

```python
info = mesh_processor.get_mesh_info(mesh)
```

**Output:**
```python
{
    "vertices": 1234,
    "faces": 2468,
    "edges": 3702,
    "is_watertight": True,
    "is_winding_consistent": True,
    "volume": 125000.0,  # mm³ (if watertight)
    "surface_area": 50000.0,  # mm²
    "bounds": {
        "min": [-50.0, -50.0, -50.0],
        "max": [50.0, 50.0, 50.0],
        "extents": [100.0, 100.0, 100.0]
    },
    "center_mass": [0.0, 0.0, 0.0],
    "euler_number": 2  # 2 = sphere-like topology
}
```

### Quality Checks

```python
# 3D Print Readiness
is_printable = (
    info['is_watertight'] and
    info['is_winding_consistent'] and
    info['volume'] is not None
)

if is_printable:
    print("✅ Ready for 3D printing")
else:
    print("❌ Not print-ready:")
    if not info['is_watertight']:
        print("  - Not watertight (has holes)")
    if not info['is_winding_consistent']:
        print("  - Non-manifold edges")
```

---

## 📊 Performance Guidelines

### File Size Comparison

For a typical model (50K faces, textured):

| Format | Size | Compression | Use Case |
|--------|------|-------------|----------|
| GLB | 2-5 MB | High | Web, AR/VR |
| STL (Binary) | 5-10 MB | Medium | 3D printing |
| STL (ASCII) | 15-30 MB | Low | Debugging |
| OBJ | 10-20 MB | Low | Universal |
| PLY (Binary) | 5-10 MB | Medium | Research |
| 3MF | 3-6 MB | High | Manufacturing |

### Processing Time

On a typical workstation:

| Operation | 10K faces | 100K faces | 1M faces |
|-----------|-----------|------------|----------|
| Clean | < 0.1s | < 0.5s | < 2s |
| Fix Normals | < 0.1s | < 0.3s | < 1s |
| Watertight | < 0.5s | < 2s | < 10s |
| Decimate 50% | < 0.2s | < 1s | < 5s |
| Export GLB | < 0.1s | < 0.3s | < 1s |
| Export STL | < 0.1s | < 0.5s | < 2s |

---

## ⚠️ Troubleshooting

### "Mesh is not watertight"

**Cause:** Mesh has holes or open edges

**Solution:**
```python
mesh, success = mesh_processor.make_watertight(mesh, method="auto")
if not success:
    # Try convex hull (changes shape but guaranteed watertight)
    mesh, _ = mesh_processor.make_watertight(mesh, method="convex_hull")
```

### "Non-manifold edges detected"

**Cause:** Edges shared by more than 2 faces

**Solution:**
```python
mesh = mesh_processor.clean_mesh(mesh, aggressive=True)
mesh = mesh_processor.fix_normals(mesh)
```

### "3MF export not supported"

**Cause:** py3mf library not installed

**Solution:**
```bash
# Install py3mf
pip install py3mf

# Or use STL instead
mesh_exporter.export_stl(mesh, "model.stl")
```

### "File too large"

**Solution:**
```python
# Decimate mesh
mesh = mesh_processor.decimate_mesh(mesh, target_faces=50000)

# Or use binary formats
mesh_exporter.export_stl(mesh, "model.stl", binary=True)
mesh_exporter.export_ply(mesh, "model.ply", binary=True)
```

---

## 🔗 Integration with Engines

### In Engine Implementation

```python
async def export_model(self, mesh_data, texture_data, params, progress_callback):
    """Export with post-processing"""
    from app.postprocessing.mesh_processor import mesh_processor
    from app.postprocessing.mesh_exporter import mesh_exporter
    
    # Get mesh
    mesh = mesh_data["mesh"]
    
    # Process
    if progress_callback:
        progress_callback(0.1, "Cleaning mesh...")
    mesh = mesh_processor.clean_mesh(mesh)
    
    if progress_callback:
        progress_callback(0.3, "Fixing normals...")
    mesh = mesh_processor.fix_normals(mesh)
    
    # Watertight for 3D printing formats
    if params.output_format in ["stl", "3mf"]:
        if progress_callback:
            progress_callback(0.5, "Making watertight...")
        mesh, _ = mesh_processor.make_watertight(mesh)
    
    # Export
    if progress_callback:
        progress_callback(0.8, f"Exporting to {params.output_format}...")
    
    output_file = mesh_exporter.export_to_format(
        mesh,
        f"output.{params.output_format}",
        params.output_format
    )
    
    return JobResult(output_file=str(output_file), ...)
```

---

## 📚 Additional Resources

### Dependencies

```bash
# Core (required)
pip install trimesh numpy

# Optional enhancements
pip install pymeshlab  # Advanced mesh repair
pip install py3mf      # 3MF export support
```

### Related Documentation

- [Engines Guide](./ENGINES_GUIDE.md)
- [Hardware Profile Guide](./HARDWARE_PROFILE_GUIDE.md)
- [API Documentation](./README.md)

### External Links

- [Trimesh Documentation](https://trimsh.org/)
- [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab)
- [3MF Specification](https://3mf.io/)
- [glTF Specification](https://www.khronos.org/gltf/)

---

**Last Updated:** 2026-12-12  
**Version:** 1.0.0
