# Setup Instructions

Detailed setup guide for Universal 3D Studio development environment.

## Prerequisites

Before starting, ensure you have the following installed:

### Required

- **Node.js** 18+ and npm 9+
  - Download: https://nodejs.org/
  - Verify: `node --version` and `npm --version`

- **Python** 3.10 or higher
  - Download: https://www.python.org/downloads/
  - Verify: `python --version`
  - Make sure pip is installed: `pip --version`

- **Rust** 1.70+ (for Tauri desktop app)
  - Download: https://rustup.rs/
  - Verify: `rustc --version` and `cargo --version`

### Platform-Specific

#### Windows
- **Visual Studio C++ Build Tools** or Visual Studio 2019+
  - Download: https://visualstudio.microsoft.com/downloads/
  - Install "Desktop development with C++" workload
- **WebView2** (usually pre-installed on Windows 10/11)

#### macOS
- **Xcode Command Line Tools**
  ```bash
  xcode-select --install
  ```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install libwebkit2gtk-4.0-dev \
    build-essential \
    curl \
    wget \
    file \
    libssl-dev \
    libgtk-3-dev \
    libayatana-appindicator3-dev \
    librsvg2-dev
```

## Installation Steps

### 1. Clone and Configure

```bash
# Navigate to project directory
cd universal-3d-studio

# Copy environment template
cp .env.example .env

# Edit .env if needed (optional for development)
# Default settings work for most setups
```

### 2. Install Dependencies

#### Option A: Install Everything at Once (Recommended)
```bash
npm run install:all
```

This will:
- Install root npm dependencies
- Install frontend dependencies
- Install desktop-tauri dependencies
- Install Python backend dependencies

#### Option B: Install Separately

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

**Desktop Tauri:**
```bash
cd desktop-tauri
npm install
cd ..
```

**Backend:**
```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

cd ..
```

### 3. Configuration (Optional)

Edit `.env` to customize settings:

```env
# Hardware profiling (auto-detect by default)
HARDWARE_PROFILE=auto

# Backend settings
BACKEND_PORT=8000
MAX_CONCURRENT_JOBS=2

# Force CPU mode (disable GPU)
FORCE_CPU=false
```

## Running the Application

### Development Mode

#### Option 1: Run All Services Together
```bash
npm run dev
```

This starts:
- Frontend dev server (http://localhost:5173)
- Backend API (http://localhost:8000)
- Tauri desktop app

#### Option 2: Run Services Separately

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend (Web):**
```bash
cd frontend
npm run dev
```
Access at: http://localhost:5173

**Terminal 3 - Desktop App:**
```bash
cd desktop-tauri
npm run tauri dev
```

### Access Points

- **Web Dashboard**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **Desktop App**: Launches automatically

## Verification

### 1. Check Backend Health

```bash
curl http://localhost:8000/health
```

Expected output:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "service": "universal-3d-studio-backend"
}
```

### 2. Test Hardware Detection

Navigate to http://localhost:8000/docs and try:
- GET `/api/v1/hardware/info` - Should return your system specs
- GET `/api/v1/hardware/profile` - Should return recommended profile

### 3. Create Test Job

In the web dashboard or desktop app:
1. Click the Jobs panel
2. Enter a prompt (e.g., "A red cube")
3. Click Generate
4. Watch the job progress in real-time

## Building for Production

### Build Frontend
```bash
cd frontend
npm run build
# Output: frontend/dist/
```

### Build Desktop App
```bash
cd desktop-tauri
npm run tauri build
# Output: desktop-tauri/src-tauri/target/release/bundle/
```

Installers will be created for your platform:
- **Windows**: `.exe` installer
- **macOS**: `.dmg` and `.app`
- **Linux**: `.deb`, `.AppImage`

### Package Backend

```bash
cd backend
pip install build
python -m build
# Output: backend/dist/
```

## Troubleshooting

### Backend Won't Start

**Issue**: Port 8000 already in use
```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux: Find and kill process
lsof -i :8000
kill -9 <PID>
```

**Issue**: Python dependencies fail
```bash
# Upgrade pip
python -m pip install --upgrade pip

# Try installing problematic packages separately
pip install numpy
pip install fastapi uvicorn
```

### Frontend Won't Start

**Issue**: Port 5173 already in use
- Edit `frontend/vite.config.ts` and change server port

**Issue**: Module not found errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Tauri Build Fails

**Issue**: Rust compilation errors
```bash
# Update Rust
rustup update

# Clean Cargo cache
cd desktop-tauri/src-tauri
cargo clean
```

**Issue**: WebView2 missing (Windows)
- Download and install: https://developer.microsoft.com/en-us/microsoft-edge/webview2/

### GPU Not Detected

**Issue**: Hardware profile shows "low_vram" despite having GPU

1. Check GPU drivers are installed
2. Install CUDA (NVIDIA) or ROCm (AMD) if needed
3. Verify with:
   ```bash
   # Try detecting GPU in Python
   python -c "import GPUtil; print(GPUtil.getGPUs())"
   ```
4. Force profile in `.env`:
   ```env
   HARDWARE_PROFILE=balanced
   ```

### Storage Permission Issues

**Issue**: Can't write to storage directories

```bash
# Check permissions (Linux/macOS)
ls -la storage/

# Fix permissions
chmod -R 755 storage/
```

## Development Tips

### Hot Reload

All components support hot reload:
- **Frontend**: Vite HMR - changes reflect immediately
- **Backend**: uvicorn --reload - API restarts on file changes
- **Desktop**: Tauri dev mode - rebuilds on code changes

### API Testing

Use the built-in Swagger UI:
- Navigate to http://localhost:8000/docs
- Try all endpoints interactively
- View request/response schemas

### Database Persistence

Currently uses in-memory storage. To persist jobs:
1. Add Redis or SQLite
2. Update `backend/app/core/job_queue.py`
3. Implement persistence layer

### Adding New 3D Engines

See `backend/app/engines/mock.py` for template:

```python
from app.engines.base import BaseEngine

class MyEngine(BaseEngine):
    @property
    def name(self) -> str:
        return "my_engine"
    
    async def generate(self, params):
        # Your implementation
        pass
```

Register in `backend/app/engines/__init__.py`:
```python
from app.engines.my_engine import MyEngine
register_engine(MyEngine())
```

## Next Steps

1. **Add Icons**: Generate Tauri icons
   ```bash
   npm install -g @tauri-apps/cli
   cargo tauri icon path/to/icon.png
   ```

2. **Configure Git**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Universal 3D Studio skeleton"
   ```

3. **Integrate AI Models**: Follow guide in `docs/INTEGRATIONS.md` (create this for future prompt-to-3D)

4. **Deploy**: See `docs/DEPLOYMENT.md` for production deployment

## Support

- Check logs in `logs/app.log`
- Review error messages in terminal
- Check browser console (F12) for frontend errors
- Verify all services are running

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Tauri Documentation](https://tauri.app/)
- [React Three Fiber](https://docs.pmnd.rs/react-three-fiber)
- [Vite Documentation](https://vitejs.dev/)
