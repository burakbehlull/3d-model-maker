# CI/CD Durum Raporu

Son güncelleme: 2026-12-12

## 📊 Mevcut Durum

### ✅ Çalışan Sistemler

1. **CI Pipeline (ci.yml)**
   - ✅ Development branch'inde otomatik test
   - ✅ PR'larda test kontrolü
   - ✅ Backend, Frontend, Rust ayrı ayrı test
   - ✅ Codecov entegrasyonu

2. **Release Pipeline (release.yml)**
   - ✅ Tag push → Otomatik build
   - ✅ Windows/macOS/Linux build'leri
   - ✅ GitHub Release oluşturma
   - ✅ Build başarılıysa main'e merge

3. **PR Checks (pr-checks.yml)** - YENİ
   - ✅ Main branch'ine PR engelleme
   - ✅ Conventional commits kontrolü
   - ✅ Branch name konvansiyonu kontrolü

### ⚠️ Eksik/Yapılacaklar

1. **Branch Protection Rules**
   - ⚠️ GitHub Settings'den manuel olarak yapılmalı
   - 📄 Detaylar: `.github/BRANCH_PROTECTION.md`

2. **Tag Protection**
   - ⚠️ GitHub Settings'den manuel olarak yapılmalı
   - Pattern: `v*.*.*`

3. **Dependabot Auto-Merge**
   - ✅ Workflow var (dependabot-auto-merge.yml)
   - ⚠️ Branch protection ayarlanınca aktif olacak

## 🔄 Git Workflow

### Development → Production Akışı

```
1. Feature Branch
   └─> feature/yeni-ozellik (lokal)
       └─> PR → development
           └─> CI testleri çalışır
               └─> Merge edilir
                   └─> development güncel

2. Release Tag
   └─> git tag v1.0.0
       └─> git push origin v1.0.0
           └─> GitHub Actions tetiklenir
               ├─> Windows build
               ├─> macOS build
               ├─> Linux build
               └─> Hepsi başarılıysa:
                   ├─> GitHub Release oluştur
                   └─> development → main merge
```

### Branch Koruma Mantığı

```
main (production)
  ↑
  └─── Sadece release tag'leri ile güncellenir
  └─── Direkt PR/push yasak
  └─── Status checks: build-windows, build-macos, build-linux

development (active development)
  ↑
  └─── PR ile güncellenir (1 review gerekli)
  └─── Direkt push yasak (branch protection sonrası)
  └─── Status checks: test-backend, test-frontend, lint-rust

feature/* (geliştirme)
  └─── Serbest çalışma
  └─── PR ile development'e merge
```

## 🎯 Hedef Workflow

### Günlük Geliştirme

```bash
# 1. Development'ten branch oluştur
git checkout development
git pull origin development
git checkout -b feature/yeni-ozellik

# 2. Kod yaz, commit et
git add .
git commit -m "feat: yeni özellik eklendi"
git push origin feature/yeni-ozellik

# 3. GitHub'da PR aç (development'e)
# 4. CI testleri çalışır
# 5. 1 kişi review yapar (branch protection sonrası)
# 6. Merge et
```

### Release Yapma

```bash
# 1. Development'te olduğundan emin ol
git checkout development
git pull origin development

# 2. CHANGELOG.md güncelle
# ... changelog güncelle ...
git add CHANGELOG.md
git commit -m "docs: update changelog for v0.2.0"
git push origin development

# 3. Tag oluştur ve push et
git tag -a v0.2.0 -m "Release v0.2.0: Settings Panel & CI/CD"
git push origin v0.2.0

# 4. GitHub Actions otomatik olarak:
#    - Build yapar
#    - Release oluşturur
#    - Main'e merge eder
```

### Hotfix (Acil Durum)

```bash
# 1. Main'den branch oluştur
git checkout main
git pull origin main
git checkout -b hotfix/kritik-hata

# 2. Fix yap
git commit -m "fix: kritik hata düzeltildi"

# 3. Main'e merge (branch protection geçici devre dışı)
git checkout main
git merge hotfix/kritik-hata
git tag -a v1.0.1 -m "Hotfix v1.0.1"
git push origin main --tags

# 4. Development'e de merge et
git checkout development
git merge main
git push origin development
```

## 🔒 Güvenlik Katmanları

### 1. CI Testleri
- Backend tests (pytest)
- Frontend lint (eslint)
- Rust format ve clippy

### 2. PR Checks
- Main'e direkt PR yasak
- Conventional commits kontrolü
- Branch name kontrolü

### 3. Branch Protection (Yapılacak)
- Development: PR + 1 review + status checks
- Main: Sadece GitHub Actions merge edebilir
- Tags: Sadece owner oluşturabilir

### 4. Status Checks
- Tüm testler geçmeli
- Build başarılı olmalı
- Coverage düşmemeli (codecov)

## 📈 Metrikler

### CI/CD Pipeline Süreleri (Tahmini)

| Pipeline | Süre | Tetikleyici |
|----------|------|-------------|
| PR Checks | ~2 dk | PR açılınca |
| CI Tests | ~5 dk | Development push |
| Full Release | ~30-45 dk | Tag push |
| - Windows Build | ~12 dk | Tag push |
| - macOS Build | ~15 dk | Tag push |
| - Linux Build | ~8 dk | Tag push |

### Test Coverage Hedefleri

- Backend: >80%
- Frontend: >70%
- Overall: >75%

## 🚀 Hızlı Başlangıç

### Projeyi Clone Ettikten Sonra

```bash
# 1. Development branch'e geç
git checkout development

# 2. Dependencies yükle
cd backend && pip install -r requirements.txt
cd ../frontend && npm install
cd ../desktop-tauri && npm install

# 3. Yeni feature için branch oluştur
git checkout -b feature/benim-ozelligim

# 4. Geliştir ve test et
npm run dev  # veya Python server çalıştır

# 5. Commit et (Conventional Commits)
git commit -m "feat: yeni özellik"

# 6. Push et ve PR aç
git push origin feature/benim-ozelligim
```

### İlk Defa Release Yapıyorsan

```bash
# 1. CHANGELOG.md hazır mı kontrol et
cat CHANGELOG.md

# 2. Tag oluştur
git tag -a v0.2.0 -m "Release v0.2.0"

# 3. Push et ve bekle
git push origin v0.2.0

# 4. GitHub Actions'ı takip et
# https://github.com/<username>/3d-model-maker/actions

# 5. Release oluştu mu kontrol et
# https://github.com/<username>/3d-model-maker/releases
```

## 🐛 Sorun Giderme

### "CI Failed" Durumu

```bash
# 1. GitHub Actions loglarını kontrol et
# 2. Lokal'de testleri çalıştır
cd backend && pytest
cd frontend && npm run lint

# 3. Düzelt ve push et
git commit -m "fix: test hatası düzeltildi"
git push
```

### "Main'e PR Açılamıyor"

```
❌ Yanlış: feature/x → main (PR açamazsın)
✅ Doğru: feature/x → development (PR aç)
```

### "Release Build Failed"

```bash
# Bir platform build'i başarısız oldu

# Seçenek 1: Tag'i sil ve tekrar dene
git tag -d v1.0.0
git push --delete origin v1.0.0

# Düzelt...

git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# Seçenek 2: Manuel release yap
# GitHub'da Release draft'ı manuel düzenle
```

## 📚 Referanslar

- [Git Workflow Guide](../GIT_WORKFLOW.md)
- [Branch Protection Setup](.github/BRANCH_PROTECTION.md)
- [Contributing Guide](../CONTRIBUTING.md)
- [Release Process](../RELEASE.md)

## ✅ Yapılacaklar Listesi

### Acil (GitHub Settings)
- [ ] Main branch protection rule ekle
- [ ] Development branch protection rule ekle
- [ ] Tag protection rule ekle (v*.*.*)
- [ ] Workflow permissions kontrol et

### Önemli
- [ ] CODEOWNERS dosyası oluştur (opsiyonel)
- [ ] Release notları template'i iyileştir
- [ ] Test coverage minimumlarını belirle

### Gelecek
- [ ] Docker image build & push ekle
- [ ] NPM package publish ekle (eğer gerekirse)
- [ ] Automated dependency updates (Dependabot zaten var)
- [ ] Security scanning (CodeQL)
- [ ] Performance benchmarks

## 🎉 Sonuç

**Mevcut Durum:** 🟡 Kısmen Hazır

- ✅ CI/CD pipeline'ları çalışıyor
- ✅ Release otomasyonu var
- ⚠️ Branch protection manuel kurulmalı
- ⚠️ Tag protection manuel kurulmalı

**Hedef Durum:** 🟢 Tam Otomatik

Branch protection kuralları GitHub Settings'den uygulandıktan sonra sistem tamamen hazır olacak.

---

**Not:** Branch protection kurallarını uygulamak için `.github/BRANCH_PROTECTION.md` dosyasındaki adımları takip edin.
