import { useState, useRef } from 'react';
import { Upload, X, Image as ImageIcon, Settings, Sparkles, Loader2 } from 'lucide-react';
import clsx from 'clsx';
import { aiApi } from '@/lib/api';
import type { ImageUpload, HardwareProfile, ImageAnalysisResult } from '@/types';

interface UploadPanelProps {
  onGenerate: (params: {
    images: File[];
    engine?: string;
    hardware_profile?: HardwareProfile;
    texture_resolution?: number;
    with_background_removal?: boolean;
    quality_preset?: 'fast' | 'balanced' | 'quality';
    ai_analysis?: ImageAnalysisResult | null;
  }) => void;
  isGenerating: boolean;
}

export function UploadPanel({ onGenerate, isGenerating }: UploadPanelProps) {
  const [images, setImages] = useState<ImageUpload[]>([]);
  const [engine, setEngine] = useState<string>('ai_procedural'); // Works directly with active Vision AI (Qwen/Gemini/GPT/Claude)
  const [hardwareProfile, setHardwareProfile] = useState<HardwareProfile>('balanced');
  const [textureResolution, setTextureResolution] = useState(1024);
  const [withBackgroundRemoval, setWithBackgroundRemoval] = useState(true);
  const [qualityPreset, setQualityPreset] = useState<'fast' | 'balanced' | 'quality'>('balanced');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [analyzingAi, setAnalyzingAi] = useState(false);
  const [aiAnalysis, setAiAnalysis] = useState<ImageAnalysisResult | null>(null);
  const [aiError, setAiError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (files: FileList | null) => {
    if (!files) return;

    const newImages: ImageUpload[] = [];
    Array.from(files).forEach((file) => {
      if (file.type.startsWith('image/')) {
        const preview = URL.createObjectURL(file);
        newImages.push({
          file,
          preview,
          id: `${Date.now()}-${Math.random()}`,
        });
      }
    });

    setImages((prev) => [...prev, ...newImages]);
  };

  const handleRemoveImage = (id: string) => {
    setImages((prev) => {
      const removed = prev.find((img) => img.id === id);
      if (removed) {
        URL.revokeObjectURL(removed.preview);
      }
      return prev.filter((img) => img.id !== id);
    });
  };

  const handleGenerate = () => {
    if (images.length === 0) return;

    onGenerate({
      images: images.map((img) => img.file),
      engine: engine, // Add engine parameter
      hardware_profile: hardwareProfile,
      texture_resolution: textureResolution,
      with_background_removal: withBackgroundRemoval,
      quality_preset: qualityPreset,
      ai_analysis: aiAnalysis,
    });
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <h2 className="text-lg font-semibold mb-4">Create 3D Model</h2>

        {/* Upload Area */}
        <div
          onClick={() => fileInputRef.current?.click()}
          className={clsx(
            'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors',
            images.length === 0
              ? 'border-gray-600 hover:border-gray-500 bg-gray-800/50'
              : 'border-gray-700'
          )}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            multiple
            onChange={(e) => handleFileSelect(e.target.files)}
            className="hidden"
          />

          <Upload className="w-12 h-12 mx-auto mb-3 text-gray-500" />
          <p className="text-sm text-gray-400 mb-1">
            Click to upload or drag and drop
          </p>
          <p className="text-xs text-gray-500">
            PNG, JPG, WebP (Multiple images for better results)
          </p>
        </div>

        {/* Image Previews */}
        {images.length > 0 && (
          <div className="mt-4 grid grid-cols-3 gap-2">
            {images.map((img) => (
              <div
                key={img.id}
                className="relative aspect-square rounded-lg overflow-hidden bg-gray-800 group"
              >
                <img
                  src={img.preview}
                  alt="Upload preview"
                  className="w-full h-full object-cover"
                />
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleRemoveImage(img.id);
                  }}
                  className="absolute top-1 right-1 p-1 bg-red-600 hover:bg-red-700 rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}
            <div
              onClick={() => fileInputRef.current?.click()}
              className="aspect-square rounded-lg border-2 border-dashed border-gray-600 hover:border-gray-500 flex items-center justify-center cursor-pointer transition-colors"
            >
              <ImageIcon className="w-8 h-8 text-gray-500" />
            </div>
          </div>
        )}
      </div>

      {/* Settings */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Engine Selection */}
        <div>
          <label className="block text-sm font-medium mb-2">
            AI Engine
          </label>
          <select
            value={engine}
            onChange={(e) => setEngine(e.target.value)}
            className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
          >
            <option value="ai_procedural">AI Direct 3D (Qwen / Gemini / GPT / Claude)</option>
            <option value="cloud_3d">Cloud 3D (Tripo AI / Meshy API)</option>
            <option value="triposr">TripoSR (Lokal GPU - Kurulum Gerekir)</option>
            <option value="trellis">Trellis (Lokal GPU - Kurulum Gerekir)</option>
            <option value="hunyuan3d">Hunyuan3D (Lokal GPU - Kurulum Gerekir)</option>
            <option value="mock">Mock (Test Only)</option>
          </select>
          <p className="text-xs text-gray-500 mt-1">
            {engine === 'ai_procedural' && '🤖 Modeller sekmesindeki aktif AI (Qwen/Gemini/GPT/Claude) ile doğrudan çok parçalı 3D model üretir'}
            {engine === 'mock' && '⚠️ Test mode - generates simple cube'}
            {engine === 'triposr' && '✅ Requires GPU + setup-triposr.bat (4-8 GB VRAM)'}
            {engine === 'trellis' && '✅ Requires GPU + Trellis package (8-16 GB VRAM)'}
            {engine === 'hunyuan3d' && '✅ Requires GPU + Hunyuan3D package (12-24 GB VRAM)'}
            {engine === 'cloud_3d' && '☁️ Uses API key from Modeller tab (no local GPU needed)'}
          </p>
        </div>

        {/* AI Image & Pattern Analysis */}
        {images.length > 0 && (
          <div className="p-3 bg-gray-900/60 border border-gray-700 rounded-lg space-y-2">
            <button
              type="button"
              disabled={analyzingAi}
              onClick={async () => {
                setAnalyzingAi(true);
                setAiError(null);
                try {
                  const res = await aiApi.analyzeImage(images[0].file);
                  setAiAnalysis(res);
                  if (res.recommended_3d_settings?.texture_resolution) {
                    setTextureResolution(Number(res.recommended_3d_settings.texture_resolution));
                  }
                  if (typeof res.recommended_3d_settings?.background_removal === 'boolean') {
                    setWithBackgroundRemoval(res.recommended_3d_settings.background_removal);
                  }
                } catch (err: any) {
                  setAiError(err?.response?.data?.detail || err?.message || 'AI analizi başarısız.');
                } finally {
                  setAnalyzingAi(false);
                }
              }}
              className="w-full py-2 px-3 bg-indigo-600/80 hover:bg-indigo-600 disabled:bg-gray-700 text-white text-xs font-medium rounded-lg flex items-center justify-center gap-1.5 transition-colors"
            >
              {analyzingAi ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
              AI ile Desen & Malzeme Analizi Yap
            </button>

            {aiError && <p className="text-xs text-red-400">{aiError}</p>}

            {aiAnalysis && (
              <div className="text-xs space-y-1.5 pt-1">
                <div className="flex justify-between font-medium text-indigo-300">
                  <span>{aiAnalysis.object_category}</span>
                  <span className="text-gray-400">{aiAnalysis.symmetry}</span>
                </div>
                <p className="text-gray-300">{aiAnalysis.summary}</p>
                {aiAnalysis.surface_patterns.length > 0 && (
                  <p className="text-gray-400">
                    Desenler: <span className="text-gray-200">{aiAnalysis.surface_patterns.join(', ')}</span>
                  </p>
                )}
              </div>
            )}
          </div>
        )}

        {/* Hardware Profile */}
        <div>
          <label className="block text-sm font-medium mb-2">
            Hardware Profile
          </label>
          <div className="grid grid-cols-3 gap-2">
            {(['low_vram', 'balanced', 'high_detail'] as const).map((profile) => (
              <button
                key={profile}
                onClick={() => setHardwareProfile(profile)}
                className={clsx(
                  'px-3 py-2 rounded-lg text-xs font-medium transition-colors',
                  hardwareProfile === profile
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                )}
              >
                {profile === 'low_vram' && 'Low VRAM'}
                {profile === 'balanced' && 'Balanced'}
                {profile === 'high_detail' && 'High Detail'}
              </button>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-1">
            {hardwareProfile === 'low_vram' && '≤8GB VRAM • 512px • Fast'}
            {hardwareProfile === 'balanced' && '10-15GB VRAM • 1024px • Balanced'}
            {hardwareProfile === 'high_detail' && '≥16GB VRAM • 2048px • Quality'}
          </p>
        </div>

        {/* Quality Preset */}
        <div>
          <label className="block text-sm font-medium mb-2">
            Quality Preset
          </label>
          <div className="grid grid-cols-3 gap-2">
            {(['fast', 'balanced', 'quality'] as const).map((preset) => (
              <button
                key={preset}
                onClick={() => setQualityPreset(preset)}
                className={clsx(
                  'px-3 py-2 rounded-lg text-xs font-medium transition-colors capitalize',
                  qualityPreset === preset
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                )}
              >
                {preset}
              </button>
            ))}
          </div>
        </div>

        {/* Advanced Settings Toggle */}
        <button
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="flex items-center gap-2 text-sm text-gray-400 hover:text-gray-300 transition-colors"
        >
          <Settings className="w-4 h-4" />
          Advanced Settings
        </button>

        {/* Advanced Settings */}
        {showAdvanced && (
          <div className="space-y-4 pl-4 border-l-2 border-gray-700">
            {/* Texture Resolution */}
            <div>
              <label className="block text-sm font-medium mb-2">
                Texture Resolution: {textureResolution}px
              </label>
              <input
                type="range"
                min="512"
                max="2048"
                step="512"
                value={textureResolution}
                onChange={(e) => setTextureResolution(Number(e.target.value))}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>512px</span>
                <span>1024px</span>
                <span>2048px</span>
              </div>
            </div>

            {/* Background Removal */}
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium">
                Remove Background
              </label>
              <button
                onClick={() => setWithBackgroundRemoval(!withBackgroundRemoval)}
                className={clsx(
                  'relative w-11 h-6 rounded-full transition-colors',
                  withBackgroundRemoval ? 'bg-primary-600' : 'bg-gray-700'
                )}
              >
                <span
                  className={clsx(
                    'absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full transition-transform',
                    withBackgroundRemoval && 'translate-x-5'
                  )}
                />
              </button>
            </div>
          </div>
        )}

        {/* Prompt-based Generation (Coming Soon) */}
        <div className="p-4 bg-gray-800/50 border border-gray-700 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-medium text-gray-400">
              Prompt-based Generation
            </span>
            <span className="text-xs px-2 py-0.5 bg-blue-600/20 text-blue-400 rounded-full">
              Coming Soon
            </span>
          </div>
          <p className="text-xs text-gray-500">
            Generate 3D models directly from text descriptions
          </p>
        </div>
      </div>

      {/* Generate Button */}
      <div className="p-4 border-t border-gray-700">
        <button
          onClick={handleGenerate}
          disabled={images.length === 0 || isGenerating}
          className={clsx(
            'w-full py-3 rounded-lg font-medium transition-colors',
            images.length === 0 || isGenerating
              ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
              : 'bg-primary-600 hover:bg-primary-700 text-white'
          )}
        >
          {isGenerating ? 'Generating...' : `Generate 3D Model (${images.length} ${images.length === 1 ? 'image' : 'images'})`}
        </button>
      </div>
    </div>
  );
}
