# Hardware Profile System Guide

## 📊 Overview

The backend automatically detects your GPU and system memory to recommend the optimal hardware profile for 3D generation. This ensures stable operation across different hardware configurations.

## 🎯 Hardware Profiles

### Profile Selection Logic

The system analyzes **VRAM (GPU memory)** to determine the best profile:

| Profile | VRAM Range | GPU Examples | Description |
|---------|------------|--------------|-------------|
| **LOW_VRAM** | < 10GB | GTX 1660 Ti (6GB), RTX 3060 (8GB) | Conservative settings for limited memory |
| **BALANCED** | 10-15GB | RTX 3080 (10GB), RTX 4070 (12GB) | Good balance of quality and performance |
| **HIGH_DETAIL** | ≥ 16GB | RTX 4080 (16GB), RTX 4090 (24GB), A100 | Maximum quality settings |

### Profile Settings

Each profile configures multiple parameters:

```python
LOW_VRAM:
  - Max Resolution: 512px
  - Max Concurrent Jobs: 1
  - GPU Acceleration: Disabled (CPU fallback)
  - Batch Size: 1
  - Texture Quality: Low

BALANCED:
  - Max Resolution: 1024px
  - Max Concurrent Jobs: 2
  - GPU Acceleration: Enabled
  - Batch Size: 2
  - Texture Quality: Medium

HIGH_DETAIL:
  - Max Resolution: 2048px
  - Max Concurrent Jobs: 4
  - GPU Acceleration: Enabled
  - Batch Size: 4
  - Texture Quality: High
```

## 🔧 Configuration

### Automatic Detection (Recommended)

By default, the system auto-detects hardware:

```bash
# .env file
HARDWARE_PROFILE=auto
```

The backend will:
1. Detect all GPUs using PyTorch CUDA (primary) or GPUtil (fallback)
2. Calculate total VRAM across all GPUs
3. Select the appropriate profile
4. Log the decision

### Manual Override

You can override auto-detection:

```bash
# .env file
HARDWARE_PROFILE=balanced
```

Options: `low_vram`, `balanced`, `high_detail`

### Per-Job Override

Users can also override profiles per-job via API:

```bash
POST /api/v1/jobs/image-to-3d
{
  "hardware_profile": "high_detail",
  ...
}
```

## 🧠 Memory Management

### Automatic Cleanup Hooks

The system automatically cleans up memory after each processing stage:

```
queued → preprocessing → [cleanup]
         ↓
      generating_mesh → [cleanup]
         ↓
      texturing → [cleanup]
         ↓
      exporting → [cleanup]
         ↓
      completed
```

Each cleanup performs:
- Python garbage collection (`gc.collect()`)
- CUDA cache clearing (`torch.cuda.empty_cache()`)
- CUDA synchronization

### Manual Cleanup

You can manually trigger aggressive cleanup:

```bash
POST /api/v1/hardware/memory/cleanup
```

This performs:
- Multiple passes of garbage collection
- CUDA cache clearing
- Peak memory stats reset

Use this when:
- Encountering OOM (Out of Memory) errors
- Before starting a heavy operation
- After multiple failed jobs

## 📡 API Endpoints

### Get Hardware Info

```bash
GET /api/v1/hardware/info
```

Response:
```json
{
  "cpu_count": 16,
  "cpu_freq_max": 4500.0,
  "total_memory": 34359738368,
  "available_memory": 25769803776,
  "gpus": [
    {
      "name": "NVIDIA GeForce RTX 3080",
      "memory_total": 10737418240,
      "memory_used": 2147483648,
      "memory_free": 8589934592,
      "uuid": "cuda:0",
      "driver_version": "12.1"
    }
  ],
  "recommended_profile": "balanced",
  "can_use_gpu": true
}
```

### Get Profile Settings

```bash
GET /api/v1/hardware/profile
```

Response:
```json
{
  "profile": "balanced",
  "max_resolution": 1024,
  "max_concurrent_jobs": 2,
  "use_gpu": true,
  "batch_size": 2,
  "texture_quality": "medium"
}
```

### Get Memory Statistics

```bash
GET /api/v1/hardware/memory
```

Response:
```json
{
  "system_memory": {
    "total_mb": 32768.0,
    "available_mb": 24576.0,
    "used_mb": 8192.0,
    "percent": 25.0
  },
  "cuda": {
    "available": true,
    "devices": [
      {
        "id": 0,
        "name": "NVIDIA GeForce RTX 3080",
        "allocated_mb": 2048.0,
        "reserved_mb": 2560.0,
        "total_mb": 10240.0,
        "free_mb": 8192.0
      }
    ]
  }
}
```

## 🔍 Job Status Tracking

Jobs now track processing stages:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "generating_mesh",
  "current_stage": "generating_mesh",
  "progress": 0.45,
  "message": "Building geometry..."
}
```

### Status Enum

- `queued` - Waiting for processing slot
- `preprocessing` - Preparing input data
- `generating_mesh` - Creating 3D geometry
- `texturing` - Generating/applying textures
- `exporting` - Writing output file
- `completed` - Successfully finished
- `failed` - Error occurred
- `cancelled` - Cancelled by user

## 🚀 Usage Examples

### Image-to-3D Job

```bash
curl -X POST http://localhost:8000/api/v1/jobs/image-to-3d \
  -F "images=@model.jpg" \
  -F "engine=mock" \
  -F "quality=high" \
  -F "mesh_detail=high" \
  -F "output_format=glb" \
  -F "hardware_profile=balanced"
```

### Poll Job Status

```bash
curl http://localhost:8000/api/v1/jobs/{job_id}
```

### Monitor Memory

```bash
# Get current memory usage
curl http://localhost:8000/api/v1/hardware/memory

# Trigger cleanup if needed
curl -X POST http://localhost:8000/api/v1/hardware/memory/cleanup
```

## ⚠️ Troubleshooting

### OOM (Out of Memory) Errors

If you encounter memory errors:

1. **Check current profile:**
   ```bash
   curl http://localhost:8000/api/v1/hardware/profile
   ```

2. **Lower the profile:**
   ```bash
   # In .env
   HARDWARE_PROFILE=low_vram
   ```

3. **Reduce concurrent jobs:**
   ```bash
   # In .env
   MAX_CONCURRENT_JOBS=1
   ```

4. **Force CPU mode:**
   ```bash
   # In .env
   FORCE_CPU=true
   ```

5. **Trigger manual cleanup:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/hardware/memory/cleanup
   ```

### GPU Not Detected

If GPUs aren't detected:

1. **Install PyTorch with CUDA:**
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
   ```

2. **Check NVIDIA drivers:**
   ```bash
   nvidia-smi
   ```

3. **Verify GPUtil:**
   ```bash
   python -c "import GPUtil; print(GPUtil.getGPUs())"
   ```

### Low VRAM Warning

If you see "Very low VRAM detected" warnings:

- Your GPU has < 6GB VRAM
- System will use `low_vram` profile automatically
- Consider using CPU mode for stability:
  ```bash
  FORCE_CPU=true
  ```

## 📚 For Developers

### Implementing New Engines

Use the abstract base classes for type safety:

```python
from app.engines.abstract_generators import Base3DGenerator

class MyEngine(Base3DGenerator):
    async def preprocess(self, params, progress_callback):
        # Your preprocessing logic
        pass
    
    async def generate_mesh(self, preprocessed_data, params, progress_callback):
        # Your mesh generation logic
        pass
    
    async def generate_texture(self, mesh_data, params, progress_callback):
        # Your texturing logic
        pass
    
    async def export_model(self, mesh_data, texture_data, params, progress_callback):
        # Your export logic
        pass
```

The base class automatically:
- Tracks processing stages
- Reports progress
- Triggers memory cleanup between stages

### Adding Memory Cleanup Hooks

Register custom cleanup logic:

```python
from app.core.job_queue import job_queue
from app.models.job import JobStatus

def my_cleanup_hook(job):
    # Custom cleanup for specific job status
    print(f"Cleaning up after {job.status}")

job_queue.register_status_hook(JobStatus.COMPLETED, my_cleanup_hook)
```

## 🔗 Related Documentation

- [API Documentation](../README.md)
- [Architecture Overview](../../ARCHITECTURE.md)
- [Contributing Guide](../../CONTRIBUTING.md)
