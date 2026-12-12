# Git Workflow Guide

Universal 3D Studio için Git çalışma akışı rehberi.

## 🌳 Branch Yapısı

```
main (production)
  ↑
  └── development (active development)
       ↑
       ├── feature/ayarlar-paneli
       ├── feature/prompt-to-3d
       ├── fix/gpu-tespit-hatasi
       └── docs/api-dokumantasyon
```

### Branch Türleri

- **`main`**: Production branch
  - Sadece tag'lenmiş release'ler
  - Her zaman stable
  - Direkt commit yapılmaz

- **`development`**: Development branch
  - Aktif geliştirme
  - Feature branch'ler buraya merge edilir
  - CI testleri çalışır

- **`feature/*`**: Yeni özellikler
  - `feature/ayarlar-paneli`
  - `feature/prompt-to-3d-integration`

- **`fix/*`**: Bug düzeltmeleri
  - `fix/job-queue-memory-leak`
  - `fix/gpu-detection-error`

- **`docs/*`**: Dokümantasyon
  - `docs/api-endpoints`
  - `docs/architecture`

- **`refactor/*`**: Kod refactoring
  - `refactor/hardware-detection`

## 🔄 Geliştirme Akışı

### 1. Yeni Özellik Geliştirme

```bash
# 1. Development'ten yeni branch oluştur
git checkout development
git pull origin development
git checkout -b feature/yeni-ozellik

# 2. Geliştirme yap
# ... kod yaz ...

# 3. Commit et (Conventional Commits)
git add .
git commit -m "feat: yeni özellik eklendi"

# 4. Push et
git push origin feature/yeni-ozellik

# 5. GitHub'da Pull Request aç
# development <- feature/yeni-ozellik
```

### 2. Bug Fix

```bash
# 1. Development'ten branch oluştur
git checkout development
git pull origin development
git checkout -b fix/bug-aciklamasi

# 2. Düzeltme yap
# ... kod yaz ...

# 3. Commit et
git commit -m "fix: bug açıklaması düzeltildi"

# 4. Push ve PR
git push origin fix/bug-aciklamasi
```

### 3. Hotfix (Acil Production Fix)

```bash
# 1. Main'den branch oluştur
git checkout main
git pull origin main
git checkout -b hotfix/kritik-hata

# 2. Düzeltme yap
git commit -m "fix: kritik hata düzeltildi"

# 3. Main'e merge (maintainer'lar için)
git checkout main
git merge hotfix/kritik-hata
git tag -a v0.1.1 -m "Hotfix v0.1.1"
git push origin main --tags

# 4. Development'e de merge et
git checkout development
git merge main
git push origin development
```

## 📝 Commit Mesaj Formatı

Conventional Commits standardı kullanıyoruz:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type'lar

- `feat`: Yeni özellik
- `fix`: Bug fix
- `docs`: Dokümantasyon
- `style`: Format, noktalama (kod değişikliği yok)
- `refactor`: Kod refactoring
- `perf`: Performance iyileştirme
- `test`: Test ekleme/düzeltme
- `chore`: Build, CI, dependencies
- `revert`: Önceki commit'i geri alma

### Örnekler

```bash
# Yeni özellik
git commit -m "feat: ayarlar paneli eklendi"
git commit -m "feat(frontend): donanım profili seçme eklendi"

# Bug fix
git commit -m "fix: GPU tespit hatası düzeltildi"
git commit -m "fix(backend): job queue memory leak çözüldü"

# Dokümantasyon
git commit -m "docs: README güncellendi"
git commit -m "docs(api): endpoint dokümantasyonu eklendi"

# Refactoring
git commit -m "refactor: hardware detection kodları yeniden yapılandırıldı"

# Breaking change
git commit -m "feat!: API v2 endpoints eklendi

BREAKING CHANGE: API v1 endpoints kaldırıldı"
```

## 🔀 Pull Request Süreci

### PR Oluştururken

1. **Açıklayıcı başlık** kullan
2. **Template'i doldur** (otomatik gelir)
3. **Reviewers** ekle
4. **Labels** ekle (feature, bug, documentation, etc.)
5. **Linked issues** ekle

### PR Review

```bash
# PR'ı local'de test et
git fetch origin
git checkout -b feature/test origin/feature/test
npm run dev

# Test et, yorumla, approve et veya change request yap
```

### PR Merge

- ✅ **Squash and Merge** (tercih edilen)
  - Tek commit'e indirir
  - Temiz git history

- ⚠️ **Merge Commit**
  - Tüm commit'leri korur
  - Feature branch history'si görünür

- ❌ **Rebase and Merge**
  - Nadiren kullan

## 🏷️ Tag ve Release

### Semantic Versioning

```
MAJOR.MINOR.PATCH
  |     |     |
  |     |     └─ Bug fixes
  |     └─────── New features (backwards compatible)
  └─────────────── Breaking changes
```

### Tag Oluşturma

```bash
# Development'te olduğunuzdan emin olun
git checkout development
git pull origin development

# CHANGELOG.md'yi güncelle
# ... changelog güncelle ...
git add CHANGELOG.md
git commit -m "docs: update changelog for v0.2.0"

# Tag oluştur
git tag -a v0.2.0 -m "Release v0.2.0: Settings Panel & CI/CD"

# Tag'i push et (GitHub Actions tetiklenir)
git push origin v0.2.0
```

### Otomatik Release Süreci

Tag push edildiğinde:

1. ✅ GitHub Actions tetiklenir
2. ✅ Windows/macOS/Linux build'leri oluşturulur
3. ✅ Release oluşturulur ve dosyalar eklenir
4. ✅ Development → Main otomatik merge edilir
5. ✅ Release notes CHANGELOG'dan oluşturulur

## 🛠️ Faydalı Git Komutları

```bash
# Son commit'i düzelt (henüz push edilmemişse)
git commit --amend

# Branch listesi
git branch -a

# Remote branch'leri güncelle
git fetch --prune

# Commit history
git log --oneline --graph --all

# Stash (geçici kaydet)
git stash
git stash pop

# Conflict çözme
git merge development
# ... conflictleri çöz ...
git add .
git commit

# Yanlış branch'teysem
git stash
git checkout dogru-branch
git stash pop

# Branch sil
git branch -d feature/tamamlanan-ozellik
git push origin --delete feature/tamamlanan-ozellik
```

## ⚠️ Dikkat Edilmesi Gerekenler

### ❌ Yapma

- Main'e direkt push yapma
- Force push yapma (`git push -f`) - özellikle shared branch'lerde
- Büyük binary dosyaları commit etme
- Sensitive bilgileri (API keys, passwords) commit etme
- Development'e test commit'leri yapma

### ✅ Yap

- Her özellik için ayrı branch aç
- Küçük, mantıklı commit'ler yap
- Açıklayıcı commit mesajları yaz
- Pull request'lerde template kullan
- Review'lara yanıt ver
- Merge'den önce testleri çalıştır

## 🔐 Güvenlik

### .gitignore Kontrolü

```bash
# Gitignore'da olması gerekenler:
- .env
- node_modules/
- storage/uploads/*
- storage/outputs/*
- *.log
- dist/
- target/
```

### Secret Scanning

GitHub'ın secret scanning özelliği aktif. API key, token gibi bilgiler commit edilirse uyarı gelir.

## 📊 Git Statistikleri

```bash
# Contributor'lar
git shortlog -sn

# Dosya değişiklikleri
git log --stat

# Belirli dosyanın geçmişi
git log --follow -- backend/app/main.py

# Kod satırı istatistikleri
git ls-files | xargs wc -l
```

## 🔗 Linkler

- [Conventional Commits](https://www.conventionalcommits.org/)
- [Semantic Versioning](https://semver.org/)
- [Git Best Practices](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project)
