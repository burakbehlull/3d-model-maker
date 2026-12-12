# Quick Start Guide

Get Universal 3D Studio running in 5 minutes!

## Prerequisites Check

```bash
node --version    # Need 18+
python --version  # Need 3.10+
rustc --version   # Need 1.70+
```

Don't have these? See [SETUP.md](SETUP.md) for installation.

## Installation (3 steps)

### 1. Environment Setup
```bash
cp .env.example .env
```

### 2. Install All Dependencies
```bash
npm run install:all
```
⏱️ This takes 2-5 minutes depending on your connection.

### 3. Start Development Servers
```bash
npm run dev
```

This starts:
- ✅ Backend API on http://localhost:8000
- ✅ Web dashboard on http://localhost:5173
- ✅ Desktop app (opens automatically)

## First Test

### Option A: Web Dashboard
1. Open http://localhost:5173
2. Click "Jobs" in sidebar
3. Type "A red cube" in the prompt box
4. Click "Generate"
5. Watch job progress in real-time!

### Option B: Desktop App
1. App opens automatically
2. Same steps as web dashboard
3. Try system tray (minimize to tray)

## Verify Everything Works

### 1. Check Backend Health
Open http://localhost:8000/health

Should see:
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### 2. Check Hardware Detection
1. Click "Hardware" in sidebar (second icon)
2. Should see your CPU, RAM, and GPU info
3. Note your hardware profile (low_vram/balanced/high_detail)

### 3. Test API
Open http://localhost:8000/docs
- Interactive API documentation
- Try GET `/api/v1/engines` to see available engines
- Try GET `/api/v1/hardware/info` to see your hardware

## What Just Happened?

You now have a complete 3D studio with:

✅ **Backend** - FastAPI server with job queue and hardware profiling  
✅ **Frontend** - React app with 3D viewport and job management  
✅ **Desktop** - Native app with system tray  
✅ **Storage** - Local directories for uploads and outputs  

## Next Steps

### For Users
- **Create models**: Try different prompts in the job panel
- **Check hardware**: View your system specs in hardware panel
- **Explore API**: Visit http://localhost:8000/docs

### For Developers
- **Read Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Add Features**: Check [CONTRIBUTING.md](CONTRIBUTING.md)
- **Integrate AI**: Ready for prompt-to-3D models!

## Common Issues

### "Port already in use"
```bash
# Backend port 8000 busy?
# Change in .env: BACKEND_PORT=8001

# Frontend port 5173 busy?
# Edit frontend/vite.config.ts
```

### "Python dependencies fail"
```bash
cd backend
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### "Rust compilation error"
```bash
rustup update
cd desktop-tauri/src-tauri
cargo clean
```

### "No GPU detected"
Check `.env`:
```env
HARDWARE_PROFILE=balanced  # Force specific profile
FORCE_CPU=false           # or true to disable GPU
```

## Project Structure

```
universal-3d-studio/
├── 📱 desktop-tauri/     Desktop app (Tauri v2)
├── 🔧 backend/           API server (FastAPI)
├── 🎨 frontend/          Web UI (React + Three.js)
├── 💾 storage/           Local data (uploads, outputs)
└── 📚 docs/              Documentation
```

## Development Mode

Each component can run separately:

```bash
# Backend only
cd backend
python -m uvicorn app.main:app --reload

# Frontend only
cd frontend
npm run dev

# Desktop only
cd desktop-tauri
npm run tauri dev
```

## Building for Production

```bash
# Build everything
npm run build

# Desktop installers in:
desktop-tauri/src-tauri/target/release/bundle/

# Web build in:
frontend/dist/
```

## Getting Help

- 📖 Detailed setup: [SETUP.md](SETUP.md)
- 🏗️ Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
- 🤝 Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- 📋 Changelog: [CHANGELOG.md](CHANGELOG.md)

## Features Overview

### Current (v0.1.0)
- ✅ Hardware profiling (auto-detect GPU/VRAM)
- ✅ Job queue with real-time progress
- ✅ 3D viewport with Three.js
- ✅ Web + Desktop interfaces
- ✅ Mock engine (testing)
- ✅ Export formats (.glb, .stl, .3mf, .obj, .ply)

### Coming Soon
- 🔄 Prompt-to-3D models
- 🔄 Advanced materials
- 🔄 Animation timeline
- 🔄 Cloud storage
- 🔄 Collaboration

## Tips

### Speed Up Development
```bash
# Frontend changes only? Skip backend:
cd frontend && npm run dev

# Backend changes only?
cd backend && python -m uvicorn app.main:app --reload
```

### Clear Cache
```bash
# Windows
Remove-Item storage/cache/* -Recurse -Force

# macOS/Linux
rm -rf storage/cache/*
```

### View Logs
```bash
# Backend logs
tail -f logs/app.log

# Or check console output in terminal
```

### Hot Reload
- Frontend: Changes appear instantly (Vite HMR)
- Backend: Auto-reloads on file save
- Desktop: Rebuilds on Rust changes

## Ready to Build?

🎉 You're all set! Start creating 3D content or extend the platform with new engines.

**Happy coding!** 🚀
