# Application Icons

Place your application icons here:

- `32x32.png` - Windows taskbar icon
- `128x128.png` - macOS Dock icon
- `128x128@2x.png` - macOS Retina Dock icon
- `icon.icns` - macOS bundle icon
- `icon.ico` - Windows executable icon
- `icon.png` - System tray icon

You can generate these using:
```bash
npm install -g @tauri-apps/cli
cargo tauri icon path/to/your/icon.png
```

This will generate all required icon sizes automatically.
