# Changelog

Tüm önemli değişiklikler bu dosyada belgelenecektir.

Format [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) standardına uygundur,
ve proje [Semantic Versioning](https://semver.org/spec/v2.0.0.html) kullanır.

## [Unreleased]

### Eklenenler
- Ayarlar paneli ile kullanıcı donanım ayarlarını görüntüleme ve düzenleme
- VRAM eşiklerini ayarlama (düşük/dengeli/yüksek)
- CPU modunu zorlama seçeneği
- Maksimum eşzamanlı iş sayısı ayarı
- Otomatik veya manuel donanım profili seçimi
- GitHub Actions CI/CD pipeline (development ve release)
- Otomatik Windows (MSI/EXE), macOS (DMG), Linux (DEB/AppImage) build'leri
- Versiyonlanmış release'ler (git tag ile)
- Pull Request ve Issue şablonları

## [Unreleased - Planlanan]

### Planned
- Prompt-to-3D model integration (Stable Diffusion 3D, Point-E, etc.)
- Advanced material editor
- Animation timeline
- Cloud storage integration
- Real-time collaboration
- VR preview support
- Model versioning and history
- Batch processing
- API authentication
- Usage analytics dashboard

## [0.1.0] - 2026-12-12

### Added
- Initial project skeleton
- Tauri v2 desktop application with system tray
- FastAPI backend with REST API
- React frontend with Three.js/React Three Fiber
- Hardware detection and profiling (CPU, GPU, VRAM)
- Automatic hardware profile selection (low_vram, balanced, high_detail)
- Job queue system with background processing
- Mock 3D engine for testing
- Modular engine architecture for easy extensibility
- Real-time job progress tracking
- Support for multiple export formats (.glb, .stl, .3mf, .obj, .ply)
- Web dashboard accessible from browser
- Native desktop integration (file explorer, system info)
- Responsive UI with Tailwind CSS
- Dark mode interface
- Interactive 3D viewport with orbit controls
- Hardware information panel
- Job management panel (create, cancel, delete)
- Comprehensive documentation
- Development environment setup

### Infrastructure
- Monorepo structure with workspaces
- TypeScript strict mode
- Python type hints
- Rust with clippy
- Hot reload for all components
- Environment-based configuration
- Logging system
- Storage management
- CORS configuration for cross-origin requests

### Documentation
- README with quick start guide
- SETUP.md with detailed installation instructions
- ARCHITECTURE.md with technical overview
- CONTRIBUTING.md with development guidelines
- Component-specific README files
- API documentation (Swagger/OpenAPI)
- Code examples and templates

## Release Notes

### Version 0.1.0 - Initial Release

This is the first release of Universal 3D Studio, providing a solid foundation for a modular 3D content creation platform.

**Key Features:**
- **Multi-Interface**: Run as desktop app or access via web browser
- **Hardware Aware**: Automatic detection and optimization for your GPU
- **Extensible**: Clean plugin architecture for adding new 3D engines
- **Developer Friendly**: Hot reload, TypeScript, comprehensive docs

**What's Working:**
- Complete UI for job management
- Hardware detection and profiling
- Job queue with progress tracking
- Mock engine for testing workflow
- Cross-platform support (Windows, macOS, Linux)

**What's Next:**
The architecture is ready for integrating actual 3D generation models. The next major release will focus on:
1. Prompt-to-3D model integration
2. Advanced 3D model manipulation
3. Material and texture editing
4. Animation support

**Known Limitations:**
- In-memory job storage (jobs lost on restart)
- Mock engine only (no real 3D generation yet)
- No authentication system
- Local storage only (no cloud sync)
- Single-user mode

**Migration Notes:**
- N/A (first release)

**Deprecations:**
- None

**Security Updates:**
- Initial secure configuration
- Input validation
- CORS protection
- Safe file handling

**Contributors:**
Thank you to all contributors who helped shape this initial release!

---

For detailed changes, see the git history:
```bash
git log --oneline
```
