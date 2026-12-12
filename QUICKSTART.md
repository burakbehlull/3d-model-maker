# 🚀 Quick Start Guide

Bu rehber projeyi 5 dakikada çalıştırmanızı sağlar.

---

## ⚡ Hızlı Kurulum (Windows)

### Otomatik Kurulum

1. **Setup script'ini çalıştır:**
   ```bash
   setup.bat
   ```
   
   Bu script:
   - Gerekli dizinleri oluşturur
   - Python bağımlılıklarını kurar
   - Node.js varsa frontend bağımlıklarını kurar

---

## 🔧 Gereksinimler

### Zorunlu
- **Python 3.10+** ([İndir](https://www.python.org/downloads/))
- **pip** (Python ile birlikte gelir)

### Opsiyonel (Web UI için)
- **Node.js 18+** ([İndir](https://nodejs.org/))
- **npm** (Node.js ile birlikte gelir)

### Opsiyonel (Desktop App için)
- **Rust** ([İndir](https://www.rust-lang.org/tools/install))
- **Tauri Prerequisites** ([Rehber](https://tauri.app/v1/guides/getting-started/prerequisites))

---

## 🏃 Çalıştırma

### Backend (Python/FastAPI)

```bash
# Yöntem 1: Batch file ile
run-backend.bat

# Yöntem 2: Manuel
cd backend
python -m uvicorn app.main:app --reload
```

Backend şu adreste çalışacak:
- **API**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs
- **OpenAPI Spec**: http://127.0.0.1:8000/openapi.json

---

### Frontend (React/Vite)

**Node.js yüklüyse:**

```bash
# Yöntem 1: Batch file ile
run-frontend.bat

# Yöntem 2: Manuel
cd frontend
npm install  # İlk seferinde
npm run dev
```

Frontend şu adreste çalışacak:
- **Web UI**: http://localhost:5173

---

### Desktop App (Tauri)

**Rust ve Node.js yüklüyse:**

```bash
cd desktop-tauri
npm install  # İlk seferinde
npm run tauri dev
```

Desktop app otomatik olarak backend'i başlatır.

---

## 📋 Manuel Kurulum

### 1. Backend Bağımlılıkları

```bash
cd backend

# Core dependencies
python -m pip install fastapi uvicorn[standard] python-multipart pydantic-settings
python -m pip install numpy trimesh pillow psutil loguru aiofiles
python -m pip install python-dotenv pytest httpx

# Opsiyonel: GPU support
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Opsiyonel: Advanced mesh processing
python -m pip install pymeshlab

# Opsiyonel: 3MF export
python -m pip install py3mf
```

### 2. Frontend Bağımlılıkları

```bash
cd frontend
npm install
```

### 3. Tauri Bağımlılıkları

```bash
cd desktop-tauri
npm install
```

---

## 🧪 Test

### Backend Testi

```bash
cd backend
python test_startup.py
```

✅ Başarılı çıktı:
```
✓ Python version: 3.13.x
✓ FastAPI: 0.166.0
✓ NumPy: x.x.x
✓ Trimesh: x.x.x
✓ App imports successfully
✅ Backend is ready to run!
```

### Frontend Testi

```bash
cd frontend
node check_structure.js
```

✅ Çıktı:
```
Present: 19/19
✅✅✅ ALL FILES PRESENT ✅✅✅
```

### Backend Yapı Testi

```bash
cd backend
python check_structure.py
```

✅ Çıktı:
```
Present: 32/32
✅✅✅ ALL FILES PRESENT ✅✅✅
```

---

## 🎯 İlk Kullanım

### 1. Backend'i Başlat

```bash
run-backend.bat
```

Çıktı:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### 2. API'yi Test Et

Tarayıcıda aç: http://127.0.0.1:8000/docs

**Test endpoint'leri:**
- `GET /api/v1/hardware/info` - Donanım bilgisi
- `GET /api/v1/hardware/profile` - Aktif profil
- `GET /api/v1/engines` - Kullanılabilir motorlar
- `GET /api/v1/jobs` - İş listesi

### 3. Web UI'ı Başlat (Opsiyonel)

```bash
run-frontend.bat
```

Tarayıcıda aç: http://localhost:5173

**UI Özellikleri:**
- 📤 **Upload Panel**: Çoklu görsel yükleme
- 🎨 **3D Viewer**: PBR/Wireframe/MatCap modları
- 📊 **Job Queue**: İlerleme takibi
- ⚙️ **Settings**: Donanım profili ayarları

---

## 📁 Proje Yapısı

```
3d-model-maker/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # REST endpoints
│   │   ├── core/        # Hardware, job queue
│   │   ├── engines/     # 3D generation adapters
│   │   ├── preprocessing/  # Image preprocessing
│   │   ├── postprocessing/ # Mesh processing
│   │   └── models/      # Data models
│   ├── storage/         # File storage
│   ├── logs/            # Application logs
│   └── tests/           # Backend tests
│
├── frontend/            # React frontend
│   └── src/
│       ├── components/  # UI components
│       ├── hooks/       # React hooks
│       ├── lib/         # API client
│       └── types/       # TypeScript types
│
├── desktop-tauri/       # Tauri desktop app
│   └── src-tauri/
│       └── src/         # Rust code
│
├── .env                 # Environment config
├── setup.bat            # Setup script
├── run-backend.bat      # Backend launcher
└── run-frontend.bat     # Frontend launcher
```

---

## 🔧 Konfigürasyon

### `.env` Dosyası

Proje kökünde `.env` dosyası otomatik oluşturulur. Özelleştirmek için:

```env
# Hardware profili (auto, low_vram, balanced, high_detail)
HARDWARE_PROFILE=auto

# Mock engine kullan (gerçek model olmadan test için)
MOCK_3D_ENGINE=true

# VRAM eşikleri (GB)
LOW_VRAM_THRESHOLD=8
BALANCED_VRAM_THRESHOLD=16
HIGH_VRAM_THRESHOLD=24

# Job limitleri
MAX_CONCURRENT_JOBS=2
JOB_TIMEOUT=600

# Debug mode
DEBUG=true
```

---

## 🐛 Sorun Giderme

### Backend başlamıyor

**Semptom**: `ModuleNotFoundError`

**Çözüm**:
```bash
cd backend
python -m pip install -r requirements.txt
python test_startup.py
```

---

### Frontend build hatası

**Semptom**: `npm ERR!` veya TypeScript hatası

**Çözüm**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

### Port zaten kullanımda

**Semptom**: `Address already in use`

**Çözüm**:
```bash
# Windows'ta port 8000'i kullanan process'i bul
netstat -ano | findstr :8000

# Process'i öldür (PID ile)
taskkill /F /PID <PID>
```

---

### GPU tespit edilmiyor

**Semptom**: `can_use_gpu: false`

**Kontrol**:
```bash
cd backend
python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

**Çözüm**: PyTorch GPU versiyonunu kur:
```bash
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

---

## 📚 Daha Fazla Bilgi

- **Frontend Guide**: `FRONTEND_GUIDE.md` (592 satır)
- **Backend Engines**: `backend/ENGINES_GUIDE.md`
- **Hardware Profiling**: `backend/HARDWARE_PROFILE_GUIDE.md`
- **Mesh Processing**: `backend/MESH_PROCESSING_GUIDE.md`
- **Architecture**: `ARCHITECTURE.md`
- **Contributing**: `CONTRIBUTING.md`

---

## 🆘 Yardım

Sorun mu yaşıyorsunuz?

1. **Test script'lerini çalıştırın**:
   ```bash
   cd backend && python test_startup.py
   cd frontend && node check_structure.js
   ```

2. **Logları kontrol edin**:
   ```bash
   cat backend/logs/app.log
   ```

3. **GitHub Issues**: Sorun bildirin veya çözüm arayın

---

## ✅ Checklist

Kurulumun tamamlandığını doğrulayın:

- [ ] Python 3.10+ kurulu
- [ ] Backend bağımlılıkları kurulu
- [ ] `python test_startup.py` başarılı
- [ ] `.env` dosyası mevcut
- [ ] Backend http://127.0.0.1:8000 adresinde çalışıyor
- [ ] API docs açılıyor: http://127.0.0.1:8000/docs
- [ ] (Opsiyonel) Frontend http://localhost:5173 adresinde çalışıyor

---

**Proje Durumu**: ✅ Production Ready  
**Son Güncelleme**: December 2026  
**Version**: 0.1.0
