# 3D Generation Engines Guide

## 📚 Available Engines

### 1. MockEngine (Built-in)

**Status:** Always available  
**Purpose:** Testing and development

The MockEngine generates valid GLB files with simple cube geometry for testing purposes.

**Features:**
- ✅ Generates valid GLB/OBJ files
- ✅ Realistic stage progression simulation
- ✅ No GPU required
- ✅ Instant generation

**When to use:**
- Testing API endpoints
- UI development
- When real models aren't downloaded yet
- CI/CD pipelines

**Enable:**
```bash
# .env file
MOCK_3D_ENGINE=true
```

### 2. Trellis (VAST)

**Status:** Optional  
**Paper:** https://trellis3d.github.io/  
**Method:** Gaussian Splatting → Mesh extraction

**Features:**
- ✅ High-quality 3D generation
- ✅ PBR texture support
- ✅ Single image input
- ✅ Mesh extraction from Gaussian Splatting
- ⚠️ Requires GPU (CUDA)

**Hardware Requirements:**
| Profile | VRAM | Resolution | Quality |
|---------|------|------------|---------|
| LOW_VRAM | 6-8GB | 512px | Basic |
| BALANCED | 10-12GB | 1024px | Good + PBR |
| HIGH_DETAIL | 16GB+ | 1024px | Best + PBR |

**Installation:**
```bash
pip install trellis-3d torch torchvision
```

**Configuration:**
```python
# Automatically configured based on hardware profile
# Manual override in job parameters:
{
  "engine": "trellis",
  "hardware_profile": "balanced",  # optional
  "quality": "high"
}
```

### 3. Hunyuan3D

**Status:** Optional  
**Source:** https://github.com/Tencent/Hunyuan3D-1  
**Method:** Diffusion-based 3D reconstruction

**Features:**
- ✅ State-of-the-art quality
- ✅ Single image to 3D
- ✅ Text to 3D (via pipeline)
- ✅ High-quality textures
- ⚠️ Requires GPU (CUDA)
- ⚠️ Higher VRAM usage

**Hardware Requirements:**
| Profile | VRAM | Resolution | Quality |
|---------|------|------------|---------|
| LOW_VRAM | 8GB | 512px | Basic |
| BALANCED | 12GB | 1024px | Good + PBR |
| HIGH_DETAIL | 16GB+ | 1024px | Best + PBR |

**Installation:**
```bash
# Follow official installation guide
git clone https://github.com/Tencent/Hunyuan3D-1
cd Hunyuan3D-1
pip install -e .
```

**Configuration:**
```python
{
  "engine": "hunyuan3d",
  "inference_steps": 25,  # 15-50 depending on profile
  "guidance_scale": 7.5,
  "hardware_profile": "balanced"
}
```

## 🔧 Configuration

### Environment Variables

```bash
# .env file

# Use mock engine only (testing mode)
MOCK_3D_ENGINE=false

# Hardware profile override (auto, low_vram, balanced, high_detail)
HARDWARE_PROFILE=auto

# Force CPU mode (disables GPU)
FORCE_CPU=false

# Storage paths
STORAGE_UPLOADS=./storage/uploads
STORAGE_CACHE=./storage/cache
STORAGE_OUTPUTS=./storage/outputs
```

### Hardware Profile Auto-Detection

The system automatically selects the best profile:

```python
# Detection logic:
if VRAM >= 16GB:
    profile = "high_detail"
elif VRAM >= 10GB:
    profile = "balanced"
else:
    profile = "low_vram"
```

Override per-job:
```json
POST /api/v1/jobs/image-to-3d
{
  "hardware_profile": "low_vram",
  ...
}
```

## 🖼️ Preprocessing Pipeline

All engines use the same preprocessing:

### 1. Background Removal

**Method Priority:**
1. **BiRefNet** (best quality, requires transformers + torch)
2. **rembg** (good fallback, requires rembg package)
3. Skip if neither available

**Installation:**
```bash
# Option 1: BiRefNet (recommended)
pip install transformers torch

# Option 2: rembg (lightweight)
pip install rembg
```

### 2. Image Centering

- Detects object bounding box
- Centers object in frame
- Adds padding
- Resizes to target resolution

### 3. Lighting Normalization

- Auto-contrast adjustment
- Exposure correction

## 🚀 Usage Examples

### Image-to-3D with Trellis

```bash
curl -X POST http://localhost:8000/api/v1/jobs/image-to-3d \
  -F "images=@model.jpg" \
  -F "engine=trellis" \
  -F "quality=high" \
  -F "mesh_detail=high" \
  -F "output_format=glb" \
  -F "with_texture=true"
```

### Image-to-3D with Hunyuan3D

```bash
curl -X POST http://localhost:8000/api/v1/jobs/image-to-3d \
  -F "images=@model.jpg" \
  -F "engine=hunyuan3d" \
  -F "quality=medium" \
  -F "output_format=glb" \
  -F "hardware_profile=balanced"
```

### Mock Testing

```bash
# Test API without downloading models
export MOCK_3D_ENGINE=true

curl -X POST http://localhost:8000/api/v1/jobs/image-to-3d \
  -F "images=@test.jpg" \
  -F "engine=mock" \
  -F "output_format=glb"
```

## 🔍 Monitoring Progress

### Job Status Tracking

```bash
# Create job
JOB_ID=$(curl -X POST http://localhost:8000/api/v1/jobs/image-to-3d \
  -F "images=@model.jpg" \
  -F "engine=trellis" \
  -F "output_format=glb" \
  | jq -r '.id')

# Poll status
while true; do
  STATUS=$(curl http://localhost:8000/api/v1/jobs/$JOB_ID | jq -r '.status')
  PROGRESS=$(curl http://localhost:8000/api/v1/jobs/$JOB_ID | jq -r '.progress')
  STAGE=$(curl http://localhost:8000/api/v1/jobs/$JOB_ID | jq -r '.current_stage')
  
  echo "Status: $STATUS | Stage: $STAGE | Progress: $PROGRESS"
  
  if [[ "$STATUS" == "completed" || "$STATUS" == "failed" ]]; then
    break
  fi
  
  sleep 2
done
```

### Stage Progression

```
queued (0%)
  ↓
preprocessing (0-20%)
  ↓
generating_mesh (20-60%)
  ↓
texturing (60-85%)
  ↓
exporting (85-100%)
  ↓
completed (100%)
```

## ⚠️ Error Handling

### OOM (Out of Memory) Errors

If you encounter GPU OOM:

```json
{
  "error": "GPU out of memory. Try: ..."
}
```

**Solutions:**

1. **Lower hardware profile:**
   ```bash
   HARDWARE_PROFILE=low_vram
   ```

2. **Use CPU mode:**
   ```bash
   FORCE_CPU=true
   ```

3. **Reduce resolution:**
   ```json
   {
     "quality": "low",
     "texture_resolution": 512
   }
   ```

4. **Close other GPU applications**

5. **Manual memory cleanup:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/hardware/memory/cleanup
   ```

### Model Not Found

If engine not available:

```json
{
  "error": "Trellis not installed. Install with: pip install trellis-3d"
}
```

**Solution:** Install the required engine or use MockEngine for testing.

### Background Removal Failed

If preprocessing fails:

```
WARNING: Background removal failed: ..., using original image
```

**Solution:** Install rembg or BiRefNet:
```bash
pip install rembg
# or
pip install transformers torch
```

## 📊 Performance Comparison

| Engine | Speed | Quality | VRAM | PBR |
|--------|-------|---------|------|-----|
| Mock | ⚡ Instant | ⭐ Low | None | ❌ |
| Trellis | 🚀 Fast | ⭐⭐⭐⭐ High | 8-16GB | ✅ |
| Hunyuan3D | 🐢 Slow | ⭐⭐⭐⭐⭐ Best | 12-24GB | ✅ |

**Timing (Balanced Profile, single image):**
- Mock: < 5 seconds
- Trellis: 15-30 seconds
- Hunyuan3D: 30-60 seconds

## 🛠️ Extending with New Engines

### Implement Base3DGenerator

```python
from app.engines.abstract_generators import Base3DGenerator

class MyEngine(Base3DGenerator):
    @property
    def name(self) -> str:
        return "my_engine"
    
    @property
    def display_name(self) -> str:
        return "My Custom Engine"
    
    @property
    def description(self) -> str:
        return "Description of my engine"
    
    async def validate_input(self, params):
        # Validate parameters
        pass
    
    async def preprocess(self, params, progress_callback):
        # Preprocess inputs
        return {"data": ...}
    
    async def generate_mesh(self, preprocessed_data, params, progress_callback):
        # Generate 3D mesh
        return {"mesh": ...}
    
    async def generate_texture(self, mesh_data, params, progress_callback):
        # Generate textures
        return {"textures": ...}
    
    async def export_model(self, mesh_data, texture_data, params, progress_callback):
        # Export to file
        return JobResult(...)
```

### Register Engine

```python
# In app/engines/__init__.py
from app.engines.adapters.my_engine import MyEngine

register_engine(MyEngine())
```

### Auto-cleanup

The base class automatically:
- Tracks processing stages
- Reports progress
- Triggers memory cleanup between stages
- Handles errors

## 🔗 Related Documentation

- [Hardware Profile Guide](./HARDWARE_PROFILE_GUIDE.md)
- [API Documentation](./README.md)
- [Architecture](../ARCHITECTURE.md)

## 📝 Notes

### Mock vs Real Engines

- **Development:** Use MockEngine (`MOCK_3D_ENGINE=true`)
- **Testing:** Use MockEngine for API tests
- **Production:** Use Trellis or Hunyuan3D
- **Demo:** MockEngine generates valid GLB files for quick demos

### Model Weights

Real engines will download model weights on first use:

- **Trellis:** ~2-3GB
- **Hunyuan3D:** ~5-8GB

Ensure sufficient disk space and internet bandwidth.

### CUDA Version

Both Trellis and Hunyuan3D require PyTorch with CUDA:

```bash
# Install PyTorch with CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

Check compatibility: https://pytorch.org/get-started/locally/
