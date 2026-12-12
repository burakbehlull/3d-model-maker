# Frontend Application

React + TypeScript + Tailwind CSS + Three.js frontend for Universal 3D Studio. Works in both Tauri desktop app and web browser.

## Features

- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **Three.js** / **React Three Fiber** for 3D rendering
- **Tanstack Query** for data fetching and caching
- **Zustand** for state management
- **Lucide React** for icons
- **Responsive** design that adapts to Tauri and web environments

## Project Structure

```
frontend/
├── src/
│   ├── components/        # React components
│   │   ├── Sidebar.tsx
│   │   ├── ViewportCanvas.tsx
│   │   ├── JobPanel.tsx
│   │   └── HardwarePanel.tsx
│   ├── hooks/            # Custom React hooks
│   ├── lib/              # API client and utilities
│   ├── types/            # TypeScript type definitions
│   ├── App.tsx           # Main app component
│   ├── main.tsx          # Entry point
│   └── index.css         # Global styles + Tailwind
├── index.html
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## Development

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Access at http://localhost:5173
```

## Building

```bash
# Build for production
npm run build

# Output will be in dist/
```

## Environment Detection

The frontend automatically detects if it's running in:
- **Tauri Desktop App**: Uses direct API calls to localhost:8000
- **Web Browser**: Uses Vite proxy for API calls

See `src/hooks/useIsTauri.ts` and `src/lib/api.ts` for implementation.

## Adding Components

1. Create component in `src/components/`
2. Import and use in `App.tsx` or other components
3. Types go in `src/types/`

## API Integration

API client is in `src/lib/api.ts`. All endpoints return typed responses:

```typescript
import { jobsApi } from '@/lib/api';

// Create a job
const job = await jobsApi.create({
  engine: 'mock',
  output_format: 'glb',
  prompt: 'A red cube',
});

// List jobs
const jobs = await jobsApi.list();
```

## Styling

Using Tailwind CSS with custom theme in `tailwind.config.js`:

```tsx
<div className="bg-gray-800 text-white p-4 rounded-lg">
  Content
</div>
```

## 3D Viewport

The viewport uses React Three Fiber:

```tsx
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';

<Canvas>
  <OrbitControls />
  <mesh>
    <boxGeometry />
    <meshStandardMaterial />
  </mesh>
</Canvas>
```
