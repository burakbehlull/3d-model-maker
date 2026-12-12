# Release Süreci

Bu doküman Universal 3D Studio için release süreci rehberidir.

## 📋 Release Checklist

### 1. Hazırlık (Development Branch)

- [ ] Tüm özellikler tamamlandı
- [ ] Testler yazıldı ve geçiyor
- [ ] Dokümantasyon güncellendi
- [ ] CHANGELOG.md güncellendi
- [ ] Bug'lar düzeltildi

### 2. Versiyon Belirleme

Semantic Versioning kullanıyoruz: `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking changes (geriye uyumsuz değişiklikler)
- **MINOR**: Yeni özellikler (geriye uyumlu)
- **PATCH**: Bug düzeltmeleri

Örnek: `v0.1.0` → `v0.2.0` (yeni özellik) veya `v0.1.1` (bug fix)

### 3. CHANGELOG.md Güncelleme

```markdown
## [0.2.0] - 2026-12-15

### Eklenenler
- Yeni ayarlar paneli
- Donanım profili özelleştirme
- CI/CD pipeline

### Değişenler
- Backend API endpoint'leri güncellendi

### Düzeltilenler
- Job queue memory leak sorunu
- GPU tespit hatası

### Kırılma Değişiklikleri
- API v1 endpoint'leri değişti
```

### 4. Release Oluşturma

```bash
# 1. Development branch'te olduğunuzdan emin olun
git checkout development
git pull origin development

# 2. CHANGELOG.md'yi güncelleyin ve commit edin
git add CHANGELOG.md
git commit -m "docs: update changelog for v0.2.0"
git push origin development

# 3. Tag oluşturun
git tag -a v0.2.0 -m "Release v0.2.0: Settings Panel & CI/CD"

# 4. Tag'i push edin (bu GitHub Actions'ı tetikler)
git push origin v0.2.0
```

### 5. Otomatik Süreç (GitHub Actions)

Tag push edildiğinde otomatik olarak:

1. ✅ Release oluşturulur
2. ✅ Windows build (MSI + EXE)
3. ✅ macOS build (DMG)
4. ✅ Linux build (DEB + AppImage)
5. ✅ Tüm dosyalar release'e eklenir
6. ✅ Development → Main merge edilir

### 6. Release Kontrolü

Release yayınlandıktan sonra:

- [ ] GitHub Releases sayfasını kontrol edin
- [ ] İndirme linklerini test edin
- [ ] Release notes'u gözden geçirin
- [ ] Installer'ları test edin (her platform için)

### 7. Duyuru

Release tamamlandıktan sonra:

- [ ] README.md'deki versiyon numarasını güncelleyin
- [ ] Kullanıcılara duyuru yapın
- [ ] Social media paylaşımı (opsiyonel)

## 🔧 Manuel Build (Gerekirse)

### Windows

```bash
cd desktop-tauri
npm run tauri build
# Çıktı: src-tauri/target/release/bundle/
```

### macOS

```bash
cd desktop-tauri
npm run tauri build -- --target universal-apple-darwin
# Çıktı: src-tauri/target/release/bundle/
```

### Linux

```bash
cd desktop-tauri
npm run tauri build
# Çıktı: src-tauri/target/release/bundle/
```

## 🚨 Hata Durumunda

### Build Başarısız Olursa

1. GitHub Actions loglarını inceleyin
2. Hatayı düzeltin
3. Tag'i silin: `git tag -d v0.2.0 && git push origin :refs/tags/v0.2.0`
4. Yeniden tag oluşturun

### Yanlış Release

```bash
# Tag'i sil
git tag -d v0.2.0
git push origin :refs/tags/v0.2.0

# GitHub'da release'i manuel sil
# Doğru versiyonla tekrar oluştur
```

## 📊 Release İstatistikleri

Her release sonrası takip edin:

- İndirme sayıları
- Platform dağılımı
- Bildirilen bug'lar
- Kullanıcı geri bildirimleri

## 🎯 Release Döngüsü

- **Patch releases**: Her 1-2 haftada (bug fixes)
- **Minor releases**: Her 1-2 ayda (yeni özellikler)
- **Major releases**: Yılda 1-2 kez (büyük değişiklikler)

## 📝 Versiyon Örnekleri

```
v0.1.0 - İlk stable release
v0.1.1 - Bug fixes
v0.2.0 - Ayarlar paneli eklendi
v0.2.1 - Ayarlar paneli bug fix
v0.3.0 - Prompt-to-3D eklendi
v1.0.0 - Production-ready, breaking changes
```

## 🔗 Linkler

- [GitHub Releases](https://github.com/kullanici/universal-3d-studio/releases)
- [CI/CD Status](https://github.com/kullanici/universal-3d-studio/actions)
- [CHANGELOG.md](./CHANGELOG.md)
