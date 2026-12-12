# Backend Service

FastAPI-based backend for Universal 3D Studio with hardware profiling, job queue, and modular 3D engine adapters.

## Features

- **Hardware Profiling**: Auto-detect GPU, VRAM, CPU and select optimal settings
- **Job Queue**: Background processing with progress tracking
- **Modular Engines**: Plugin architecture for 3D generation backends
- **Export Pipeline**: Support for .glb, .stl, .3mf, .obj, .ply formats
- **Web Dashboard**: Serves static frontend files

## API Endpoints

### Health & Status
- `GET /health` - Health check
- `GET /api/v1/hardware/info` - Get hardware information and profile
- `GET /api/v1/hardware/profile` - Get current hardware profile settings

### Jobs
- `POST /api/v1/jobs` - Create new job
- `GET /api/v1/jobs` - List all jobs
- `GET /api/v1/jobs/{job_id}` - Get job details
- `DELETE /api/v1/jobs/{job_id}` - Cancel/delete job
- `GET /api/v1/jobs/{job_id}/status` - Get job status

### Models
- `GET /api/v1/models` - List generated models
- `GET /api/v1/models/{model_id}` - Get model details
- `GET /api/v1/models/{model_id}/download` - Download model file
- `DELETE /api/v1/models/{model_id}` - Delete model

### Engines
- `GET /api/v1/engines` - List available 3D engines
- `GET /api/v1/engines/{engine_id}` - Get engine capabilities

## Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
python -m uvicorn app.main:app --reload --port 8000
```

## Adding New 3D Engines

1. Create a new file in `app/engines/your_engine.py`:

```python
from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult

class YourEngine(BaseEngine):
    @property
    def name(self) -> str:
        return "your_engine"
    
    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj"],
            max_resolution=2048,
            supports_texture=True,
        )
    
    async def generate(self, params: JobParameters) -> JobResult:
        # Your implementation
        pass
```

2. Register in `app/engines/__init__.py`
3. Configure in `.env` if needed

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration management
│   ├── api/
│   │   └── v1/              # API v1 endpoints
│   ├── core/
│   │   ├── hardware.py      # Hardware detection
│   │   ├── job_queue.py     # Job queue manager
│   │   └── export.py        # Export pipeline
│   ├── engines/
│   │   ├── base.py          # Base engine interface
│   │   ├── mock.py          # Mock engine for testing
│   │   └── __init__.py      # Engine registry
│   ├── models/              # Pydantic models
│   └── utils/               # Utilities
├── requirements.txt
└── README.md
```
