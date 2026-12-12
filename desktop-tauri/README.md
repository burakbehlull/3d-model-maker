# Desktop Tauri Application

Tauri v2 desktop wrapper for Universal 3D Studio with native system integration.

## Features

- **System Tray**: Background service with quick access
- **Backend Lifecycle**: Start/stop Python backend service
- **Hardware Detection**: Read GPU, VRAM, CPU info
- **Native Dialogs**: File/folder picker integration
- **Auto-start**: Optional backend auto-start on app launch

## Commands

### `get_hardware_info()`
Returns system hardware information including GPU and VRAM.

```typescript
import { invoke } from '@tauri-apps/api/core';

const info = await invoke('get_hardware_info');
// { total_memory, available_memory, cpu_count, gpu_info, recommended_profile }
```

### `start_backend()`
Starts the FastAPI backend service.

### `stop_backend()`
Stops the running backend service.

### `check_backend_status()`
Returns backend running status and health check.

### `open_file_in_explorer(path: string)`
Opens file location in native file explorer.

## Development

```bash
npm install
npm run tauri dev
```

## Building

```bash
npm run tauri build
```

Installers will be created in `src-tauri/target/release/bundle/`.

## Icons

Place your app icons in `src-tauri/icons/`:
- `32x32.png`
- `128x128.png`
- `128x128@2x.png`
- `icon.icns` (macOS)
- `icon.ico` (Windows)
