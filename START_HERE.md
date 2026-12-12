# 🚀 START HERE - Quick Setup

## ⚡ 3 Adımda Başla

### 1️⃣ Otomatik Kurulum
Çift tıkla:
```
setup.bat
```

### 2️⃣ Backend'i Başlat
Çift tıkla:
```
run-backend.bat
```

✅ Backend çalışıyor: **http://127.0.0.1:8000/docs**

### 3️⃣ Frontend'i Başlat
Çift tıkla:
```
run-frontend.bat
```

✅ Frontend çalışıyor: **http://localhost:5173**

---

## 📝 Notlar

### ⚠️ Backend Emoji Hatası Düzeltildi
Eğer backend'de Unicode hataları görürseniz, bu düzeltildi. Backend'i yeniden başlatın:
- Backend penceresinde `Ctrl+C`
- `run-backend.bat` çift tıkla

### 📦 Frontend Build (Opsiyonel)
Backend'in frontend'i serve etmesini istiyorsanız:
```
cd frontend
build.bat
```

Sonra backend: **http://127.0.0.1:8000/app**

---

## 🐛 Sorun mu Yaşıyorsun?

### "npm cannot be loaded" Hatası

**PowerShell execution policy hatası:**

**Çözüm 1** (Önerilen): Batch file'ları çift tıklayarak çalıştır
- ✅ setup.bat
- ✅ run-frontend.bat

**Çözüm 2**: CMD kullan
```bash
cmd
cd frontend
npm install
npm run dev
```

**Çözüm 3**: PowerShell policy değiştir (Admin gerekir)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### Frontend Bağımlılıkları Eksik

```bash
cd frontend
install-deps.bat
```

Veya manuel:
```bash
cd frontend
npm install
```

---

### Backend Modül Hatası

```bash
cd backend
python -m pip install -r requirements.txt
python test_startup.py
```

---

## ✅ Hızlı Kontrol

### Backend Çalışıyor mu?
Tarayıcıda aç: http://127.0.0.1:8000/docs

### Frontend Çalışıyor mu?
Tarayıcıda aç: http://localhost:5173

---

## 📚 Daha Fazla Yardım

- **QUICKSTART.md** - Detaylı kurulum rehberi
- **FRONTEND_GUIDE.md** - UI geliştirme dokümantasyonu
- **backend/ENGINES_GUIDE.md** - 3D motor entegrasyonu

---

## 🎯 İlk Kullanım

1. Backend'i başlat → `run-backend.bat`
2. API docs aç → http://127.0.0.1:8000/docs
3. Test endpoint: `GET /api/v1/hardware/info`
4. Frontend başlat → `run-frontend.bat`
5. Web UI aç → http://localhost:5173

---

**Destek gerekirse**: QUICKSTART.md dosyasını oku veya GitHub Issues kullan.
