import { useRef, useState, useEffect, Suspense } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { 
  OrbitControls, 
  Environment, 
  PerspectiveCamera,
  useGLTF,
  Center,
  Grid,
  MeshReflectorMaterial,
} from '@react-three/drei';
import * as THREE from 'three';
import { 
  Eye, 
  Download, 
  RotateCcw, 
  Sun, 
  Grid3x3, 
  Box,
  Zap,
} from 'lucide-react';
import clsx from 'clsx';
import type { ViewMode, ExportFormat } from '@/types';

interface ModelViewerProps {
  modelUrl?: string;
  onExport?: (format: ExportFormat) => void;
}

export function ModelViewer({ modelUrl, onExport }: ModelViewerProps) {
  const [viewMode, setViewMode] = useState<ViewMode>('pbr');
  const [showGrid, setShowGrid] = useState(true);
  const [showEnvironment, setShowEnvironment] = useState(true);
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const controlsRef = useRef<any>(null);

  const handleResetCamera = () => {
    if (controlsRef.current) {
      controlsRef.current.reset();
    }
  };

  const handleExport = (format: ExportFormat) => {
    onExport?.(format);
    setExportMenuOpen(false);
  };

  return (
    <div className="w-full h-full relative">
      {/* 3D Canvas */}
      <Canvas shadows>
        <PerspectiveCamera makeDefault position={[3, 3, 3]} fov={50} />
        <OrbitControls 
          ref={controlsRef}
          makeDefault 
          enableDamping 
          dampingFactor={0.05}
          minDistance={1}
          maxDistance={20}
        />
        
        <Suspense fallback={<LoadingBox />}>
          <Scene 
            modelUrl={modelUrl} 
            viewMode={viewMode}
            showGrid={showGrid}
            showEnvironment={showEnvironment}
          />
        </Suspense>
      </Canvas>

      {/* Top Toolbar */}
      <div className="absolute top-4 left-4 right-4 flex items-center justify-between">
        {/* View Mode Selector */}
        <div className="flex gap-2 bg-black/50 backdrop-blur-sm rounded-lg p-1">
          <button
            onClick={() => setViewMode('pbr')}
            className={clsx(
              'px-3 py-2 rounded-md text-xs font-medium transition-colors flex items-center gap-2',
              viewMode === 'pbr'
                ? 'bg-white/20 text-white'
                : 'text-gray-300 hover:bg-white/10'
            )}
          >
            <Zap className="w-3 h-3" />
            PBR / Texture
          </button>
          <button
            onClick={() => setViewMode('wireframe')}
            className={clsx(
              'px-3 py-2 rounded-md text-xs font-medium transition-colors flex items-center gap-2',
              viewMode === 'wireframe'
                ? 'bg-white/20 text-white'
                : 'text-gray-300 hover:bg-white/10'
            )}
          >
            <Box className="w-3 h-3" />
            Wireframe
          </button>
          <button
            onClick={() => setViewMode('matcap')}
            className={clsx(
              'px-3 py-2 rounded-md text-xs font-medium transition-colors flex items-center gap-2',
              viewMode === 'matcap'
                ? 'bg-white/20 text-white'
                : 'text-gray-300 hover:bg-white/10'
            )}
          >
            <Eye className="w-3 h-3" />
            Mat / Clay
          </button>
        </div>

        {/* Export Button */}
        <div className="relative">
          <button
            onClick={() => setExportMenuOpen(!exportMenuOpen)}
            disabled={!modelUrl}
            className="px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-lg text-sm font-medium transition-colors flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            Export
          </button>

          {/* Export Menu */}
          {exportMenuOpen && (
            <div className="absolute top-full right-0 mt-2 w-48 bg-gray-800 border border-gray-700 rounded-lg shadow-xl overflow-hidden z-10">
              {(['glb', 'stl', 'obj', 'ply', '3mf'] as ExportFormat[]).map((format) => (
                <button
                  key={format}
                  onClick={() => handleExport(format)}
                  className="w-full px-4 py-2 text-left text-sm hover:bg-gray-700 transition-colors"
                >
                  .{format.toUpperCase()}
                  <span className="text-xs text-gray-400 ml-2">
                    {format === 'glb' && '(Web/Game)'}
                    {format === 'stl' && '(3D Print)'}
                    {format === 'obj' && '(Universal)'}
                    {format === 'ply' && '(Point Cloud)'}
                    {format === '3mf' && '(3D Print)'}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Bottom Toolbar */}
      <div className="absolute bottom-4 left-4 right-4 flex items-center justify-between">
        {/* Info */}
        <div className="bg-black/50 backdrop-blur-sm px-4 py-2 rounded-lg text-xs text-gray-300">
          <div>Orbit: Left Click | Pan: Right Click | Zoom: Scroll</div>
        </div>

        {/* Controls */}
        <div className="flex gap-2">
          <button
            onClick={() => setShowGrid(!showGrid)}
            className={clsx(
              'p-2 rounded-lg transition-colors',
              showGrid
                ? 'bg-white/20 text-white'
                : 'bg-black/50 backdrop-blur-sm text-gray-400 hover:bg-white/10'
            )}
            title="Toggle Grid"
          >
            <Grid3x3 className="w-4 h-4" />
          </button>
          <button
            onClick={() => setShowEnvironment(!showEnvironment)}
            className={clsx(
              'p-2 rounded-lg transition-colors',
              showEnvironment
                ? 'bg-white/20 text-white'
                : 'bg-black/50 backdrop-blur-sm text-gray-400 hover:bg-white/10'
            )}
            title="Toggle Environment"
          >
            <Sun className="w-4 h-4" />
          </button>
          <button
            onClick={handleResetCamera}
            className="p-2 bg-black/50 backdrop-blur-sm text-gray-300 hover:bg-white/10 rounded-lg transition-colors"
            title="Reset Camera"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

interface SceneProps {
  modelUrl?: string;
  viewMode: ViewMode;
  showGrid: boolean;
  showEnvironment: boolean;
}

function Scene({ modelUrl, viewMode, showGrid, showEnvironment }: SceneProps) {
  return (
    <>
      {/* Lighting */}
      <ambientLight intensity={0.4} />
      <directionalLight 
        position={[10, 10, 5]} 
        intensity={1} 
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
      />
      <pointLight position={[-10, -10, -5]} intensity={0.5} />
      <pointLight position={[0, 10, 0]} intensity={0.3} />

      {/* Grid */}
      {showGrid && (
        <>
          <Grid
            args={[20, 20]}
            cellSize={1}
            cellThickness={0.5}
            cellColor="#4b5563"
            sectionSize={5}
            sectionThickness={1}
            sectionColor="#6b7280"
            fadeDistance={30}
            fadeStrength={1}
            followCamera={false}
            infiniteGrid
          />
          {/* Ground Plane with Reflection */}
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
            <planeGeometry args={[50, 50]} />
            <MeshReflectorMaterial
              blur={[400, 100]}
              resolution={1024}
              mixBlur={1}
              mixStrength={0.3}
              depthScale={1}
              minDepthThreshold={0.85}
              color="#1a1a1a"
              metalness={0.5}
              roughness={0.8}
            />
          </mesh>
        </>
      )}

      {/* Model */}
      {modelUrl ? (
        <Center>
          <Model url={modelUrl} viewMode={viewMode} />
        </Center>
      ) : (
        <PlaceholderModel viewMode={viewMode} />
      )}

      {/* Environment */}
      {showEnvironment && <Environment preset="city" />}
    </>
  );
}

function Model({ url, viewMode }: { url: string; viewMode: ViewMode }) {
  const { scene } = useGLTF(url);
  const modelRef = useRef<THREE.Group>(null);

  useEffect(() => {
    if (!modelRef.current) return;

    modelRef.current.traverse((child) => {
      if (child instanceof THREE.Mesh) {
        child.castShadow = true;
        child.receiveShadow = true;

        // Apply view mode
        if (viewMode === 'wireframe') {
          child.material = new THREE.MeshBasicMaterial({
            color: 0x00ff00,
            wireframe: true,
          });
        } else if (viewMode === 'matcap') {
          child.material = new THREE.MeshMatcapMaterial({
            color: 0xcccccc,
          });
        }
        // For PBR, keep original materials
      }
    });
  }, [viewMode]);

  return <primitive ref={modelRef} object={scene} />;
}

function PlaceholderModel({ viewMode }: { viewMode: ViewMode }) {
  const meshRef = useRef<THREE.Mesh>(null);

  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.5;
    }
  });

  const getMaterial = () => {
    switch (viewMode) {
      case 'wireframe':
        return <meshBasicMaterial color="#00ff00" wireframe />;
      case 'matcap':
        return <meshMatcapMaterial color="#cccccc" />;
      default:
        return <meshStandardMaterial color="#0ea5e9" metalness={0.5} roughness={0.5} />;
    }
  };

  return (
    <mesh ref={meshRef} castShadow receiveShadow>
      <boxGeometry args={[1, 1, 1]} />
      {getMaterial()}
    </mesh>
  );
}

function LoadingBox() {
  return (
    <mesh>
      <boxGeometry args={[1, 1, 1]} />
      <meshBasicMaterial color="#374151" wireframe />
    </mesh>
  );
}
