# Frontend & Desktop UI Guide

This guide covers the web and desktop user interface for the 3D Model Maker application.

## Overview

The application provides two deployment modes:
- **Web Dashboard**: Browser-based interface at `http://localhost:5173` (dev) or served by backend
- **Desktop App**: Tauri-based native application with integrated backend control

Both modes share the same React/TypeScript codebase with platform-specific features enabled via the Tauri runtime detection.

---

## Architecture

### Technology Stack

- **Framework**: React 18 + TypeScript
- **3D Rendering**: Three.js + React Three Fiber (@react-three/fiber)
- **3D Helpers**: @react-three/drei (OrbitControls, Environment, Grid, etc.)
- **State Management**: Zustand (lightweight) + TanStack Query (server state)
- **Styling**: Tailwind CSS
- **Desktop**: Tauri 2.0 (Rust backend for native features)
- **Build Tool**: Vite

### Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Sidebar.tsx              # Navigation sidebar
│   │   ├── UploadPanel.tsx          # Image upload & generation settings
│   │   ├── JobPanel.tsx             # Job queue & progress tracking
│   │   ├── HardwarePanel.tsx        # Hardware info display
│   │   ├── SettingsPanel.tsx        # App settings & Tauri controls
│   │   ├── ModelViewer.tsx          # 3D model viewer with R3F
│   │   └── ViewportCanvas.tsx       # Basic 3D scene (legacy)
│   ├── hooks/
│   │   ├── useIsTauri.ts            # Detect Tauri runtime
│   │   └── useTauriCommands.ts      # Tauri command wrappers
│   ├── lib/
│   │   └── api.ts                   # Backend API client
│   ├── types/
│   │   └── index.ts                 # TypeScript definitions
│   ├── App.tsx                      # Main application component
│   ├── main.tsx                     # React entry point
│   └── index.css                    # Global styles
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

---

## Components

### 1. UploadPanel

**Purpose**: Primary interface for creating 3D models from images

**Features**:
- Multi-image upload (drag & drop or click)
- Image preview grid with remove button
- Hardware profile selector:
  - `low_vram`: ≤8GB VRAM, 512px resolution, fast processing
  - `balanced`: 10-15GB VRAM, 1024px resolution (default)
  - `high_detail`: ≥16GB VRAM, 2048px resolution, quality mode
- Quality preset buttons: `fast`, `balanced`, `quality`
- Advanced settings (collapsible):
  - Texture resolution slider (512px - 2048px)
  - Background removal toggle
- "Prompt-based Generation" placeholder (Coming Soon)

**API Integration**:
```typescript
// Create job from images
const createJobMutation = useMutation({
  mutationFn: jobsApi.createFromImages,
  onSuccess: (job) => {
    // Job created, navigate to jobs panel
  },
});
```

---

### 2. ModelViewer

**Purpose**: Advanced 3D model viewer with Three.js/React Three Fiber

**Features**:

#### View Modes
- **PBR / Texture**: Full physically-based rendering with textures
- **Wireframe**: Green wireframe overlay for mesh analysis
- **Mat / Clay**: Matcap material for form evaluation

#### Controls
- **OrbitControls**: 
  - Left Click + Drag: Rotate camera
  - Right Click + Drag: Pan camera
  - Scroll: Zoom in/out
- **Camera Reset**: Button to reset camera to default position
- **Grid Toggle**: Show/hide infinite grid
- **Environment Toggle**: Show/hide HDRI environment lighting

#### Export Menu
Multi-format export with descriptions:
- `.GLB`: Web/Game engines (default)
- `.STL`: 3D Printing
- `.OBJ`: Universal format
- `.PLY`: Point cloud data
- `.3MF`: Advanced 3D printing

**Technical Details**:
```typescript
// Model loading
const { scene } = useGLTF(modelUrl);

// View mode application
useEffect(() => {
  modelRef.current.traverse((child) => {
    if (child instanceof THREE.Mesh) {
      if (viewMode === 'wireframe') {
        child.material = new THREE.MeshBasicMaterial({ wireframe: true });
      } else if (viewMode === 'matcap') {
        child.material = new THREE.MeshMatcapMaterial();
      }
      // PBR mode keeps original materials
    }
  });
}, [viewMode]);
```

---

### 3. JobPanel

**Purpose**: Monitor and manage 3D generation jobs

**Features**:

#### Job Status Tracking (8 Stages)
1. **Queued** (Clock icon, gray): Waiting in queue
2. **Preprocessing** (Image icon, blue): Background removal, centering
3. **Generating Mesh** (Layers icon, purple): 3D mesh generation
4. **Texturing** (Palette icon, pink): Texture application
5. **Exporting** (FileOutput icon, yellow): Format conversion
6. **Completed** (CheckCircle icon, green): Ready for download
7. **Failed** (AlertCircle icon, red): Error occurred
8. **Cancelled** (XCircle icon, gray): User cancelled

#### Job Actions
- **Active Jobs**: Cancel button
- **Completed Jobs**: 
  - Quick export buttons (.glb, .stl, .obj)
  - Delete button
  - File size and generation time display

#### Real-time Updates
```typescript
const { data: jobs } = useQuery({
  queryKey: ['jobs'],
  queryFn: jobsApi.list,
  refetchInterval: 2000, // Poll every 2 seconds
});
```

---

### 4. SettingsPanel

**Purpose**: Application settings and Tauri desktop controls

**Features**:

#### Desktop Controls (Tauri only)
- **Backend Service Status**:
  - Running (green): Backend healthy
  - Starting (yellow): Backend booting
  - Stopped (gray): Backend not running
- **Service Control Buttons**:
  - Start: Launch backend Python server
  - Stop: Shutdown backend
  - Restart: Stop + Start sequence
- **Desktop Actions**:
  - Open Output Folder: Opens user documents folder
  - Open in Browser: Launches web dashboard in default browser

#### Hardware Profile Settings
- Current hardware status display (CPU, RAM, VRAM)
- Hardware profile override selector
- Force CPU mode toggle (disable GPU)
- VRAM threshold sliders:
  - Low VRAM threshold (< X GB)
  - Balanced threshold (X-Y GB)
  - High detail threshold (> Y GB)
- Max concurrent jobs slider (1-8)

#### Active Profile Display
- Max resolution
- Texture quality
- GPU usage status

**Tauri Integration**:
```typescript
const tauri = useTauriCommands();

// Backend control
await tauri.startBackend();
await tauri.stopBackend();
await tauri.restartBackend();

// Desktop features
await tauri.openOutputFolder();
await tauri.openInBrowser('http://localhost:8000');
```

---

## API Integration

### Base Configuration

```typescript
// lib/api.ts
const getApiBaseUrl = () => {
  if (window.__TAURI__) {
    return 'http://localhost:8000'; // Tauri: direct to backend
  }
  return ''; // Web: use Vite proxy
};

const api = axios.create({
  baseURL: getApiBaseUrl(),
  headers: { 'Content-Type': 'application/json' },
});
```

### Available Endpoints

#### Jobs API

```typescript
// List all jobs
jobsApi.list(): Promise<Job[]>

// Get single job
jobsApi.get(id: string): Promise<Job>

// Create from images (FormData)
jobsApi.createFromImages({
  images: File[],
  hardware_profile?: 'low_vram' | 'balanced' | 'high_detail',
  texture_resolution?: number,
  with_background_removal?: boolean,
  quality_preset?: 'fast' | 'balanced' | 'quality',
}): Promise<Job>

// Cancel job
jobsApi.cancel(id: string): Promise<void>

// Delete job
jobsApi.delete(id: string): Promise<void>

// Export to format
jobsApi.export(id: string, format: ExportFormat): Promise<Blob>

// Download export (creates download link)
jobsApi.downloadExport(id: string, format: ExportFormat, filename?: string): Promise<void>
```

#### Hardware API

```typescript
// Get hardware info
hardwareApi.getInfo(): Promise<HardwareInfo>

// Get active profile
hardwareApi.getProfile(): Promise<ProfileSettings>
```

---

## Tauri Desktop Integration

### Runtime Detection

```typescript
// hooks/useIsTauri.ts
export function useIsTauri() {
  return typeof window !== 'undefined' && window.__TAURI__ !== undefined;
}
```

### Available Commands

#### Backend Management

```rust
#[tauri::command]
async fn start_backend(state: State<'_, AppState>) -> Result<String, String>

#[tauri::command]
async fn stop_backend(state: State<'_, AppState>) -> Result<String, String>

#[tauri::command]
async fn check_backend_status(state: State<'_, AppState>) -> Result<BackendStatus, String>
```

#### Hardware Info

```rust
#[tauri::command]
async fn get_hardware_info() -> Result<HardwareInfo, String>
```

#### File System

```rust
#[tauri::command]
async fn open_output_folder() -> Result<String, String>

#[tauri::command]
async fn open_file_in_explorer(path: String) -> Result<(), String>

#[tauri::command]
async fn open_in_browser(url: Option<String>) -> Result<(), String>
```

### System Tray

The Tauri app includes a system tray with:
- Show Window
- Start Backend
- Stop Backend
- Quit

Clicking the tray icon shows the main window.

---

## Development

### Running Web Dashboard

```bash
cd frontend
npm install
npm run dev
```

Access at `http://localhost:5173`

### Running Desktop App

```bash
cd desktop-tauri
npm install
npm run tauri dev
```

### Building for Production

**Web:**
```bash
cd frontend
npm run build
# Output: frontend/dist/
```

**Desktop:**
```bash
cd desktop-tauri
npm run tauri build
# Output: desktop-tauri/src-tauri/target/release/
```

---

## Styling

### Tailwind Configuration

Custom primary color palette:
```javascript
primary: {
  50: '#f0f9ff',
  100: '#e0f2fe',
  200: '#bae6fd',
  300: '#7dd3fc',
  400: '#38bdf8',
  500: '#0ea5e9',  // Main brand color
  600: '#0284c7',
  700: '#0369a1',
  800: '#075985',
  900: '#0c4a6e',
}
```

### Custom Scrollbar

```css
.scrollbar-thin::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
.scrollbar-thin::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 4px;
}
```

---

## TypeScript Types

### Core Types

```typescript
// Job Status (8 stages)
type JobStatus = 
  | 'queued' 
  | 'preprocessing' 
  | 'generating_mesh' 
  | 'texturing' 
  | 'exporting' 
  | 'completed' 
  | 'failed' 
  | 'cancelled';

// Hardware Profile
type HardwareProfile = 'low_vram' | 'balanced' | 'high_detail';

// View Mode
type ViewMode = 'pbr' | 'wireframe' | 'matcap';

// Export Format
type ExportFormat = 'glb' | 'stl' | 'obj' | 'ply' | '3mf';
```

### Job Interface

```typescript
interface Job {
  id: string;
  status: JobStatus;
  parameters: JobParameters;
  result?: JobResult;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  progress: number;
  message?: string;
  error?: string;
}
```

---

## Best Practices

### 1. Performance

- Use `React.memo()` for expensive 3D components
- Implement virtualization for large job lists
- Lazy load 3D models with Suspense
- Debounce API calls (useQuery handles this)

### 2. Error Handling

```typescript
const { data, error, isLoading } = useQuery({
  queryKey: ['jobs'],
  queryFn: jobsApi.list,
  retry: 3,
  retryDelay: 1000,
});

if (error) {
  return <ErrorDisplay error={error} />;
}
```

### 3. Memory Management

- Dispose of Three.js geometries and materials
- Revoke object URLs after use:
  ```typescript
  useEffect(() => {
    return () => {
      images.forEach(img => URL.revokeObjectURL(img.preview));
    };
  }, []);
  ```

### 4. Accessibility

- Use semantic HTML
- Provide ARIA labels for icon buttons
- Ensure keyboard navigation works
- Test with screen readers

---

## Troubleshooting

### Common Issues

**1. Tauri commands not working**
- Ensure `window.__TAURI__` is defined
- Check Cargo.toml has all required dependencies
- Verify command is registered in `invoke_handler!`

**2. 3D model not loading**
- Check CORS headers on backend
- Verify GLB file is valid (use online viewer)
- Check browser console for errors

**3. API calls failing**
- Web mode: Check Vite proxy configuration
- Tauri mode: Ensure backend is running on port 8000
- Verify network connectivity

**4. Build errors**
- Clear node_modules and reinstall
- Check TypeScript errors: `npm run build`
- Verify all imports are correct

---

## Future Enhancements

### Planned Features

1. **Prompt-based Generation Tab**
   - Text-to-3D generation
   - Negative prompts
   - Guidance scale control

2. **Advanced 3D Viewer**
   - Measurement tools
   - Cross-section view
   - Animation timeline
   - Material editor

3. **Batch Processing**
   - Queue multiple image sets
   - Batch export
   - Template presets

4. **Cloud Integration**
   - Save models to cloud
   - Share via link
   - Version history

5. **AR Preview**
   - View models in AR
   - QR code generation
   - Mobile app integration

---

## Contributing

When adding new features:

1. Update TypeScript types in `types/index.ts`
2. Add new API endpoints to `lib/api.ts`
3. Create reusable components in `components/`
4. Update this guide with documentation
5. Test in both web and desktop modes
6. Ensure responsive design works

---

## Resources

- [React Three Fiber Docs](https://docs.pmnd.rs/react-three-fiber)
- [Three.js Docs](https://threejs.org/docs/)
- [Tauri Docs](https://tauri.app/v1/guides/)
- [TanStack Query Docs](https://tanstack.com/query/latest)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)

---

## License

Part of the Universal 3D Studio project. See main LICENSE file.
