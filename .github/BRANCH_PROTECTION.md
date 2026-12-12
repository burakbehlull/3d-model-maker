# Branch Protection Rules

Bu dosya, GitHub repository settings'lerinde yapılması gereken branch protection kurallarını açıklar.

## 🔒 Main Branch Protection

**Settings → Branches → Add rule** bölümünden `main` branch'i için:

### Zorunlu Kurallar:

- ✅ **Require a pull request before merging**
  - ❌ Devre dışı (sadece GitHub Actions merge edebilsin)
  
- ✅ **Require status checks to pass before merging**
  - Status checks:
    - `build-windows`
    - `build-macos`
    - `build-linux`
    - `create-release`

- ✅ **Require branches to be up to date before merging**
  - Aktif

- ✅ **Require signed commits**
  - İsteğe bağlı (güvenlik için önerilir)

- ✅ **Include administrators**
  - Aktif (admin'ler de kurallara uysun)

- ✅ **Restrict who can push to matching branches**
  - Sadece GitHub Actions
  - **VEYA** Repository owner (acil durumlar için)

- ✅ **Allow force pushes**
  - ❌ Devre dışı

- ✅ **Allow deletions**
  - ❌ Devre dışı

### GitHub Settings Yolu:

```
Repository Settings 
  → Branches 
  → Branch protection rules 
  → Add rule
  → Branch name pattern: main
```

### Ayarlar:

```json
{
  "branch": "main",
  "rules": {
    "required_status_checks": {
      "strict": true,
      "contexts": [
        "build-windows",
        "build-macos", 
        "build-linux",
        "create-release"
      ]
    },
    "enforce_admins": true,
    "required_pull_request_reviews": null,
    "restrictions": {
      "users": [],
      "teams": [],
      "apps": ["github-actions"]
    },
    "allow_force_pushes": false,
    "allow_deletions": false
  }
}
```

## 🔧 Development Branch Protection

**Settings → Branches → Add rule** bölümünden `development` branch'i için:

### Zorunlu Kurallar:

- ✅ **Require a pull request before merging**
  - Required approving reviews: **1**
  - Dismiss stale PR approvals when new commits are pushed
  - Require review from Code Owners (eğer CODEOWNERS dosyası varsa)

- ✅ **Require status checks to pass before merging**
  - Status checks:
    - `test-backend`
    - `test-frontend`
    - `lint-rust`
    - `check-pr-target`
    - `validate-commit-messages`

- ✅ **Require branches to be up to date before merging**
  - Aktif

- ✅ **Require conversation resolution before merging**
  - Aktif (tüm yorumlar çözülmeli)

- ✅ **Include administrators**
  - Aktif

- ✅ **Allow force pushes**
  - ❌ Devre dışı

- ✅ **Allow deletions**
  - ❌ Devre dışı

### Ayarlar:

```json
{
  "branch": "development",
  "rules": {
    "required_status_checks": {
      "strict": true,
      "contexts": [
        "test-backend",
        "test-frontend",
        "lint-rust",
        "check-pr-target",
        "validate-commit-messages"
      ]
    },
    "enforce_admins": true,
    "required_pull_request_reviews": {
      "dismissal_restrictions": {},
      "dismiss_stale_reviews": true,
      "require_code_owner_reviews": false,
      "required_approving_review_count": 1
    },
    "allow_force_pushes": false,
    "allow_deletions": false,
    "required_conversation_resolution": true
  }
}
```

## 🏷️ Tag Protection Rules

**Settings → Tags → Add rule** bölümünden version tag'leri için:

### Pattern: `v*.*.*`

- ✅ **Restrict tag creation**
  - Sadece repository owner veya maintainers

- ✅ **Require signed tags**
  - İsteğe bağlı (güvenlik için önerilir)

## 📋 Workflow Permissions

**Settings → Actions → General → Workflow permissions**:

- ✅ **Read and write permissions**
  - GitHub Actions'ın release oluşturması ve main'e merge etmesi için gerekli

- ✅ **Allow GitHub Actions to create and approve pull requests**
  - Dependabot auto-merge için

## 🔐 Repository Secrets

**Settings → Secrets and variables → Actions**:

Şu an için ekstra secret gerekmez, `GITHUB_TOKEN` otomatik sağlanır.

Gelecekte ihtiyaç olabilecekler:
- `CODECOV_TOKEN` (codecov.io için)
- `NPM_TOKEN` (npm publish için)
- `DOCKER_USERNAME` ve `DOCKER_PASSWORD` (Docker Hub için)

## ✅ Hızlı Kontrol Listesi

Branch protection ayarlarını yapmak için:

1. ☐ GitHub'da repository'e git
2. ☐ Settings → Branches
3. ☐ "Add rule" tıkla
4. ☐ Branch name pattern: `main`
5. ☐ Yukarıdaki "Main Branch Protection" kurallarını uygula
6. ☐ "Create" tıkla
7. ☐ Tekrar "Add rule" tıkla
8. ☐ Branch name pattern: `development`
9. ☐ Yukarıdaki "Development Branch Protection" kurallarını uygula
10. ☐ "Create" tıkla
11. ☐ Settings → Tags → "Add rule"
12. ☐ Pattern: `v*.*.*` ve yukarıdaki kuralları uygula
13. ☐ Settings → Actions → General
14. ☐ Workflow permissions ayarlarını kontrol et

## 📝 Notlar

### Main Branch'e Merge Sadece Release İle

Main branch sadece şu şekilde güncellenir:

1. Development'te kod hazır
2. Tag oluştur: `git tag -a v1.0.0 -m "Release v1.0.0"`
3. Tag'i push et: `git push origin v1.0.0`
4. GitHub Actions otomatik olarak:
   - Build'leri oluşturur
   - Release yapar
   - Main'e merge eder

### Hotfix Durumu

Acil production fix gerekirse:

1. `main`'den `hotfix/acil-durum` branch'i oluştur
2. Fix'i yap
3. **Manuel olarak** main'e merge et (branch protection geçici devre dışı bırakılabilir)
4. Tag oluştur: `git tag -a v1.0.1 -m "Hotfix v1.0.1"`
5. Development'e de merge et

### Solo Developer Mode

Eğer tek kişi çalışıyorsanız ve review yapmak istemiyorsanız:

- Development branch protection'da "Required approving reviews" kısmını 0 yapabilirsiniz
- Ama status checks mutlaka çalışsın (testler geçmeli)

## 🔗 GitHub Docs

- [Branch Protection Rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [Required Status Checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-status-checks-before-merging)
- [Tag Protection](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/configuring-tag-protection-rules)
