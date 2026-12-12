# Architecture Overview

Technical architecture documentation for Universal 3D Studio.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interfaces                          │
├──────────────────────────┬──────────────────────────────────┤
│   Desktop App (Tauri)    │    Web Dashboard (Browser)       │
│   - System tray          │    - Responsive UI               │
│   - Native integration   │    - Cross-platform              │
│   - Backend lifecycle    │    - No installation             │
└──────────────┬───────────┴───────────────┬──────────────────┘
               │                           │
               └───────────┬───────────────┘
                           │
                    HTTP/REST API
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   FastAPI Backend                            │
├──────────────────────────────────────────────────────────────┤
│  API Layer (REST)                                            │
│  ├─ /api/v1/jobs         (Job management)                   │
│  ├─ /api/v1/hardware     (Hardware info)                    │
│  └─ /api/v1/engines      (Engine capabilities)              │
├──────────────────────────────────────────────────────────────┤
│  Core Services                                               │
│  ├─ Job Queue            (Async task processing)            │
│  ├─ Hardware Detector    (GPU/CPU profiling)                │
│  └─ Export Pipeline      (Format conversion)                │
├──────────────────────────────────────────────────────────────┤
│  3D Engine Abstraction                                       │
│  ├─ BaseEngine          (Plugin interface)                  │
│  ├─ MockEngine          (Testing)                           │
│  └─ [Future Engines]    (Prompt-to-3D, NeRF, etc.)         │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
                 ┌─────────────────┐
                 │  Local Storage  │
                 ├─────────────────┤
                 │ /uploads        │
                 │ /cache          │
                 │ /outputs        │
                 └─────────────────┘
```

## Component Breakdown

### Frontend (React + TypeScript)

**Technology Stack:**
- React 18 (UI framework)
- TypeScript (Type safety)
- Tailwind CSS (Styling)
- Three.js / React Three Fiber (3D rendering)
- Tanstack Query (Data fetching & caching)
- Axios (HTTP client)
- Zustand (State management - optional)

**Key Components:**
```
App.tsx
├─ Sidebar              (Navigation)
├─ ViewportCanvas       (3D preview with Three.js)
└─ Panels
   ├─ JobPanel          (Create & manage jobs)
   └─ HardwarePanel     (System info display)
```

**Data Flow:**
```
User Action → Component → API Call (axios)
                              ↓
                      React Query Cache
                              ↓
                      State Update → Re-render
```

### Backend (FastAPI + Python)

**Technology Stack:**
- FastAPI (Web framework)
- Pydantic (Data validation)
- Uvicorn (ASGI server)
- psutil / GPUtil (Hardware detection)
- asyncio (Async processing)
- loguru (Logging)

**Layers:**

1. **API Layer** (`/api/v1/`)
   - REST endpoints
   - Request validation
   - Response serialization
   - Error handling

2. **Core Services** (`/core/`)
   - `job_queue.py`: Async job management
   - `hardware.py`: System profiling
   - `export.py`: Format conversion (future)

3. **Engine Layer** (`/engines/`)
   - Plugin architecture
   - BaseEngine interface
   - Engine registry

4. **Models** (`/models/`)
   - Pydantic schemas
   - Type definitions
   - Validation rules

**Job Processing Flow:**
```
1. POST /api/v1/jobs
2. Validate parameters
3. Create Job object
4. Add to queue
5. Background processing
   ├─ Select engine
   ├─ Generate 3D model
   ├─ Update progress
   └─ Save output
6. Return result
```

### Desktop App (Tauri v2 + Rust)

**Technology Stack:**
- Tauri v2 (Desktop framework)
- Rust (Native backend)
- sysinfo (System info)
- reqwest (HTTP client)

**Native Commands:**
```rust
get_hardware_info()      // GPU, VRAM, CPU detection
start_backend()          // Launch Python service
stop_backend()           // Terminate service
check_backend_status()   // Health check
open_file_in_explorer()  // Native file manager
```

**System Tray:**
- Show/hide window
- Start/stop backend
- Quick access menu
- Status indicator

**Window Behavior:**
- Close button → Hide (minimize to tray)
- Quit from tray → Actually exits
- Auto-start backend (optional)

## Data Models

### Job

```typescript
interface Job {
  id: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  parameters: JobParameters;
  result?: JobResult;
  created_at: string;
  progress: number;      // 0.0 to 1.0
  message?: string;
  error?: string;
}
```

### Hardware Info

```typescript
interface HardwareInfo {
  cpu_count: number;
  total_memory: number;
  gpus: GPUInfo[];
  recommended_profile: 'low_vram' | 'balanced' | 'high_detail';
  can_use_gpu: boolean;
}
```

### Engine Capabilities

```typescript
interface EngineCapabilities {
  supported_formats: string[];
  max_resolution: number;
  supports_texture: boolean;
  supports_prompt: boolean;
  gpu_required: boolean;
}
```

## Hardware Profiling

### Profile Selection Algorithm

```python
def determine_profile(vram_gb: float) -> Profile:
    if vram_gb >= 12:
        return Profile.HIGH_DETAIL
    elif vram_gb >= 4:
        return Profile.BALANCED
    else:
        return Profile.LOW_VRAM
```

### Profile Settings

| Profile | Max Resolution | Concurrent Jobs | GPU | Texture Quality |
|---------|---------------|-----------------|-----|-----------------|
| Low VRAM | 512px | 1 | Optional | Low |
| Balanced | 1024px | 2 | Yes | Medium |
| High Detail | 2048px | 4 | Yes | High |

## Engine Plugin System

### Interface Definition

```python
class BaseEngine(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Engine identifier"""
        
    @property
    @abstractmethod
    def capabilities(self) -> EngineCapabilities:
        """Engine capabilities"""
        
    @abstractmethod
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable]
    ) -> JobResult:
        """Generate 3D model"""
```

### Adding New Engine

```python
# 1. Create engine class
class MyEngine(BaseEngine):
    @property
    def name(self) -> str:
        return "my_engine"
    
    async def generate(self, params):
        # Implementation
        pass

# 2. Register engine
from app.engines import register_engine
register_engine(MyEngine())
```

## State Management

### Frontend State

**React Query** (Server state):
- Jobs list
- Hardware info
- Engine capabilities
- Automatic caching
- Background refetching

**Component State** (UI state):
- Form inputs
- UI visibility
- Selected items
- Local preferences

**Future: Zustand** (Global state):
- User preferences
- Theme settings
- Recent models

### Backend State

**In-Memory**:
- Job queue (Dict)
- Running jobs (Set)
- Engine registry

**Persistent** (Future):
- Job history (DB)
- User data (DB)
- Model cache (FS)

## Communication Protocols

### REST API

**Base URL**: `http://localhost:8000`

**Endpoints**:
```
GET  /health                    # Health check
GET  /api/v1/jobs               # List jobs
POST /api/v1/jobs               # Create job
GET  /api/v1/jobs/{id}          # Get job
DELETE /api/v1/jobs/{id}        # Delete job
GET  /api/v1/hardware/info      # Hardware info
GET  /api/v1/engines            # List engines
```

**Response Format**:
```json
{
  "id": "uuid",
  "status": "completed",
  "result": {...}
}
```

**Error Format**:
```json
{
  "detail": "Error message"
}
```

### Tauri Commands

**Invocation**:
```typescript
import { invoke } from '@tauri-apps/api/core';

const info = await invoke('get_hardware_info');
```

**Commands**:
- `get_hardware_info()` → `HardwareInfo`
- `start_backend()` → `string`
- `stop_backend()` → `string`
- `check_backend_status()` → `BackendStatus`

## Security Considerations

### CORS Configuration

```python
allow_origins = [
    "http://localhost:5173",    # Vite dev server
    "http://localhost:1420",    # Tauri dev
    "tauri://localhost",        # Tauri production
]
```

### Input Validation

- Pydantic models validate all inputs
- File upload size limits
- Path traversal prevention
- SQL injection prevention (future DB)

### Authentication (Future)

```
User → JWT Token → API
                   ↓
              Verify Token
                   ↓
              Check Permissions
                   ↓
              Execute Request
```

## Performance Optimizations

### Frontend

- Code splitting (lazy loading)
- React.memo for expensive components
- Virtualized lists (future)
- WebGL optimization
- Asset optimization

### Backend

- Async I/O (asyncio)
- Job queue with limits
- Memory profiling
- Response caching (future)

### 3D Rendering

- Level of detail (LOD)
- Texture atlasing
- Geometry instancing
- Frustum culling

## Scalability

### Current Limits

- In-memory job storage
- Single-process backend
- Local file storage
- No distributed processing

### Future Scaling

**Horizontal Scaling**:
- Redis for job queue
- PostgreSQL for persistence
- S3 for file storage
- Celery for distributed tasks

**Vertical Scaling**:
- Multi-GPU support
- Batch processing
- Model caching
- Request queuing

## Monitoring & Observability

### Logging

```python
# Backend logging
logger.info("Job created", job_id=job.id)
logger.error("Generation failed", error=str(e))
```

**Log Levels**:
- DEBUG: Development info
- INFO: Normal operations
- WARNING: Degraded performance
- ERROR: Failed operations

### Metrics (Future)

- Job success/failure rate
- Average generation time
- Memory/GPU usage
- API response times

## Deployment Architecture

### Development
```
Localhost:5173 (Frontend)
Localhost:8000 (Backend)
Tauri Dev (Desktop)
```

### Production (Future)
```
CDN → Frontend (Static)
      ↓
   Load Balancer
      ↓
   Backend Cluster
      ↓
   Database (PostgreSQL)
   Cache (Redis)
   Storage (S3)
```

## Extension Points

### Adding Features

1. **New 3D Engine**: Implement `BaseEngine`
2. **New Export Format**: Extend export pipeline
3. **User Authentication**: Add auth middleware
4. **Cloud Storage**: Replace local storage
5. **Real-time Updates**: Add WebSocket
6. **Model Versioning**: Add version tracking

### Integration Points

- **External APIs**: REST client in backend
- **ML Models**: HuggingFace integration
- **Cloud Services**: AWS/Azure/GCP
- **Analytics**: Telemetry pipeline
