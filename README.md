# Universal 3D Studio

[![Release](https://img.shields.io/github/v/release/username/universal-3d-studio)](https://github.com/username/universal-3d-studio/releases)
[![CI](https://github.com/username/universal-3d-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/username/universal-3d-studio/actions)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Modular 3D content creation platform with scalable VRAM management, supporting both desktop (Tauri v2) and web dashboard interfaces.

## 🏗️ Architecture

```
universal-3d-studio/
├── desktop-tauri/       # Tauri v2 desktop application (Rust + Web)
├── backend/             # FastAPI Python service
├── frontend/            # React + TypeScript + Three.js frontend
└── storage/             # Local data storage (gitignored)
```

## ✨ Features

- **Multi-Interface**: Run as standalone desktop app or access via web dashboard
- **VRAM Scalable**: Automatic hardware profiling (low_vram → balanced → high_detail)
- **Modular 3D Engines**: Plugin architecture for different 3D generation backends
- **Export Formats**: .glb, .stl, .3mf, .obj, .ply support
- **Job Queue**: Background processing with progress tracking
- **System Tray**: Native desktop integration with status monitoring
- **Future-Ready**: Clean interfaces for prompt-to-3D integration

## 🌳 Branch Yapısı

- **`main`**: Production branch - stable releases
- **`development`**: Development branch - active development

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ and npm 9+
- **Python** 3.10+
- **Rust** 1.70+ (for Tauri desktop app)
- **Windows/macOS/Linux** supported

### Installation

1. **Clone and setup environment**:
```bash
# Copy environment template
cp .env.example .env

# Install all dependencies
npm run install:all
```

2. **Configure your .env file** (optional):
```bash
# Edit .env to match your hardware
HARDWARE_PROFILE=auto  # or low_vram, balanced, high_detail
```

### Development

```bash
# Run all services (backend + frontend + desktop)
npm run dev

# Or run individually:
npm run dev:frontend   # React dev server on http://localhost:5173
npm run dev:backend    # FastAPI on http://localhost:8000
npm run dev:tauri      # Tauri desktop app
```

### Access Points

- **Desktop App**: Launches automatically with `npm run dev:tauri`
- **Web Dashboard**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

### Desktop App (`/desktop-tauri`)
- Tauri v2 with Rust backend
- System tray integration
- Native file dialogs and hardware info
- Backend service lifecycle management

### Backend (`/backend`)
- FastAPI REST API
- Hardware detection and VRAM profiling
- Job queue with status tracking
- Modular 3D engine adapters
- Export pipeline (.glb, .stl, .3mf)

### Frontend (`/frontend`)
- React 18 + TypeScript
- Tailwind CSS styling
- Three.js / React Three Fiber 3D rendering
- Shared codebase for both Tauri and web

### Storage (`/storage`)
- `/uploads` - User input files
- `/cache` - Temporary processing data
- `/outputs` - Generated 3D models

## 🔧 Configuration

### Hardware Profiles

The system automatically detects GPU capabilities and selects appropriate settings:

| Profile | VRAM | Quality | Speed |
|---------|------|---------|-------|
| `low_vram` | <4GB | Optimized | Fast |
| `balanced` | 4-12GB | Standard | Medium |
| `high_detail` | >12GB | Maximum | Slower |

Override with `HARDWARE_PROFILE` in `.env`.

### Adding 3D Engines

Create a new adapter in `backend/app/engines/`:

```python
from app.engines.base import BaseEngine

class MyEngine(BaseEngine):
    async def generate(self, params):
        # Your implementation
        pass
```

Register in `backend/app/engines/__init__.py`.

## 🏗️ Building for Production

```bash
# Build all components
npm run build

# Desktop installers will be in:
# desktop-tauri/src-tauri/target/release/bundle/

# Web build will be in:
# frontend/dist/
```

## 🚀 Release Süreci

Release oluşturmak için (maintainer'lar için):

```bash
# 1. Development branch'te CHANGELOG.md'yi güncelle
git checkout development
# CHANGELOG.md'yi düzenle

# 2. Tag oluştur ve push et
git tag -a v0.1.0 -m "Release v0.1.0"
git push origin v0.1.0

# 3. GitHub Actions otomatik olarak:
#    - Windows (MSI/EXE) build
#    - macOS (DMG) build
#    - Linux (DEB/AppImage) build
#    - Release oluşturma
#    - Main branch'e merge
```

Detaylı release süreci için [RELEASE.md](RELEASE.md) dosyasına bakın.

## 🛣️ Roadmap

- [ ] Prompt-to-3D integration (Stable Diffusion, Point-E, etc.)
- [ ] Real-time collaboration
- [ ] Cloud backend option
- [ ] Advanced material editor
- [ ] Animation timeline
- [ ] VR preview support

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.
