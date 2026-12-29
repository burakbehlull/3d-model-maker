import { useState, useEffect, useRef } from 'react';
import {
  Brain,
  CheckCircle2,
  XCircle,
  Eye,
  EyeOff,
  RefreshCw,
  Save,
  Sparkles,
  Box,
  Image as ImageIcon,
  AlertTriangle,
  Loader2,
  KeyRound,
} from 'lucide-react';
import clsx from 'clsx';
import { aiApi, enginesApi } from '@/lib/api';
import type {
  AIProviderType,
  AIConfigResponse,
  ConnectionTestResult,
  ImageAnalysisResult,
  ModelAnalysisResult,
  EngineInfo,
} from '@/types';

const PRESET_MODELS: Record<AIProviderType, string[]> = {
  ollama: ['qwen2.5vl:7b', 'qwen2.5vl:32b', 'llama3.2-vision:11b', 'llava:13b', 'minicpm-v'],
  gemini: ['gemini-2.5-flash', 'gemini-2.5-pro', 'gemini-2.0-flash'],
  openai: ['gpt-4o', 'gpt-4.1', 'gpt-4o-mini'],
  claude: ['claude-sonnet-4-20250514', 'claude-3-7-sonnet-latest', 'claude-3-5-haiku-latest'],
};

const PROVIDER_LABELS: Record<AIProviderType, string> = {
  ollama: 'Lokal Ollama (Qwen-VL / Llama)',
  gemini: 'Google Gemini API',
  openai: 'OpenAI GPT API',
  claude: 'Anthropic Claude API',
};

export function ModelsPanel() {
  const [provider, setProvider] = useState<AIProviderType>('ollama');
  const [model, setModel] = useState<string>('qwen2.5vl:7b');
  const [baseUrl, setBaseUrl] = useState<string>('http://localhost:11434');
  const [apiKey, setApiKey] = useState<string>('');
  const [tripoApiKey, setTripoApiKey] = useState<string>('');
  const [meshyApiKey, setMeshyApiKey] = useState<string>('');

  const [savedConfig, setSavedConfig] = useState<AIConfigResponse | null>(null);
  const [ollamaModels, setOllamaModels] = useState<string[]>([]);
  const [engines, setEngines] = useState<EngineInfo[]>([]);

  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState<ConnectionTestResult | null>(null);
  const [loadingOllama, setLoadingOllama] = useState(false);

  // Quick Analysis State
  const [analyzingImg, setAnalyzingImg] = useState(false);
  const [imgAnalysis, setImgAnalysis] = useState<ImageAnalysisResult | null>(null);
  const [analyzingModel, setAnalyzingModel] = useState(false);
  const [modelAnalysis, setModelAnalysis] = useState<ModelAnalysisResult | null>(null);
  const [analysisError, setAnalysisError] = useState<string | null>(null);

  const imgInputRef = useRef<HTMLInputElement>(null);
  const modelInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [cfg, engList] = await Promise.all([
        aiApi.getConfig(),
        enginesApi.list().catch(() => []),
      ]);
      setSavedConfig(cfg);
      setProvider(cfg.provider);
      setModel(cfg.model);
      if (cfg.base_url) setBaseUrl(cfg.base_url);
      if (Array.isArray(engList)) setEngines(engList);
    } catch (err) {
      console.error('AI config yüklenemedi:', err);
    }
  };

  const handleProviderChange = (next: AIProviderType) => {
    setProvider(next);
    setModel(PRESET_MODELS[next][0]);
    setTestResult(null);
    if (next === 'ollama' && !baseUrl) {
      setBaseUrl('http://localhost:11434');
    }
  };

  const handleFetchOllama = async () => {
    setLoadingOllama(true);
    try {
      const res = await aiApi.listOllamaModels(baseUrl);
      if (res.connected) {
        setOllamaModels(res.models);
        if (res.models.length > 0 && !res.models.includes(model)) {
          setModel(res.models[0]);
        }
      } else {
        setOllamaModels([]);
        setTestResult({
          connected: false,
          provider: 'ollama',
          model,
          supports_vision: false,
          vision_verified: false,
          message: 'Ollama sunucusuna ulaşılamadı.',
          details: res.error,
        });
      }
    } finally {
      setLoadingOllama(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setSaveMsg(null);
    try {
      const updated = await aiApi.saveConfig({
        provider,
        model,
        base_url: provider === 'ollama' || provider === 'openai' ? baseUrl : undefined,
        api_key: apiKey.trim() ? apiKey.trim() : undefined,
        tripo_api_key: tripoApiKey.trim() ? tripoApiKey.trim() : undefined,
        meshy_api_key: meshyApiKey.trim() ? meshyApiKey.trim() : undefined,
      });
      setSavedConfig(updated);
      setApiKey('');
      setTripoApiKey('');
      setMeshyApiKey('');
      setSaveMsg('Ayarlar kaydedildi.');
    } catch (err: any) {
      setSaveMsg(`Hata: ${err?.message || 'Kaydedilemedi'}`);
    } finally {
      setSaving(false);
    }
  };

  const handleTestConnection = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const res = await aiApi.testConnection({
        provider,
        model,
        api_key: apiKey.trim() ? apiKey.trim() : undefined,
        base_url: baseUrl,
        use_saved_key: true,
      });
      setTestResult(res);
    } catch (err: any) {
      setTestResult({
        connected: false,
        provider,
        model,
        supports_vision: false,
        vision_verified: false,
        message: 'Test isteği başarısız oldu.',
        details: err?.message,
      });
    } finally {
      setTesting(false);
    }
  };

  const handleAnalyzeImageFile = async (file: File) => {
    setAnalyzingImg(true);
    setAnalysisError(null);
    setImgAnalysis(null);
    try {
      const res = await aiApi.analyzeImage(file);
      setImgAnalysis(res);
    } catch (err: any) {
      setAnalysisError(err?.response?.data?.detail || err?.message || 'Görsel analizi başarısız.');
    } finally {
      setAnalyzingImg(false);
    }
  };

  const handleAnalyzeModelFile = async (file: File) => {
    setAnalyzingModel(true);
    setAnalysisError(null);
    setModelAnalysis(null);
    try {
      const res = await aiApi.analyzeModel(file);
      setModelAnalysis(res);
    } catch (err: any) {
      setAnalysisError(err?.response?.data?.detail || err?.message || 'Model analizi başarısız.');
    } finally {
      setAnalyzingModel(false);
    }
  };

  return (
    <div className="flex flex-col h-full overflow-y-auto p-4 space-y-5">
      {/* Title */}
      <div className="flex items-center gap-2 border-b border-gray-700 pb-3">
        <Brain className="w-5 h-5 text-primary-400" />
        <div>
          <h2 className="text-lg font-semibold text-white">Modeller & AI Bağlantısı</h2>
          <p className="text-xs text-gray-400">Desen, malzeme ve 3D model analizi için AI seçimi</p>
        </div>
      </div>

      {/* Section 1: VLM / AI Provider Selection */}
      <div className="bg-gray-900/60 border border-gray-700 rounded-lg p-3.5 space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm font-semibold text-gray-200 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-primary-400" />
            Görsel & Desen Analiz AI (VLM)
          </span>
        </div>

        {/* Provider */}
        <div>
          <label className="block text-xs text-gray-400 mb-1">Sağlayıcı</label>
          <select
            value={provider}
            onChange={(e) => handleProviderChange(e.target.value as AIProviderType)}
            className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-lg text-sm text-white focus:outline-none focus:border-primary-500"
          >
            {(Object.keys(PROVIDER_LABELS) as AIProviderType[]).map((p) => (
              <option key={p} value={p}>
                {PROVIDER_LABELS[p]}
              </option>
            ))}
          </select>
        </div>

        {/* Ollama Base URL + Scan */}
        {provider === 'ollama' && (
          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs text-gray-400">Ollama Adresi</label>
              <button
                onClick={handleFetchOllama}
                disabled={loadingOllama}
                className="text-xs text-primary-400 hover:text-primary-300 flex items-center gap-1"
              >
                <RefreshCw className={clsx('w-3 h-3', loadingOllama && 'animate-spin')} />
                Yüklü Modelleri Getir
              </button>
            </div>
            <input
              type="text"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="http://localhost:11434"
              className="w-full px-3 py-1.5 bg-gray-800 border border-gray-600 rounded-lg text-sm text-white focus:outline-none focus:border-primary-500"
            />
          </div>
        )}

        {/* Model Selection */}
        <div>
          <label className="block text-xs text-gray-400 mb-1">Model Adı</label>
          <div className="flex gap-2">
            <input
              type="text"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="Örn: qwen2.5vl:7b, gemini-2.5-flash"
              className="flex-1 px-3 py-1.5 bg-gray-800 border border-gray-600 rounded-lg text-sm text-white focus:outline-none focus:border-primary-500"
            />
          </div>
          {/* Quick Presets or Ollama detected models */}
          <div className="flex flex-wrap gap-1.5 mt-2">
            {(provider === 'ollama' && ollamaModels.length > 0
              ? ollamaModels
              : PRESET_MODELS[provider]
            ).map((preset) => (
              <button
                key={preset}
                type="button"
                onClick={() => setModel(preset)}
                className={clsx(
                  'px-2 py-0.5 rounded text-xs border transition-colors',
                  model === preset
                    ? 'bg-primary-600/30 border-primary-500 text-primary-200'
                    : 'bg-gray-800 border-gray-700 text-gray-400 hover:text-white'
                )}
              >
                {preset}
              </button>
            ))}
          </div>
        </div>

        {/* API Key for Cloud Providers */}
        {provider !== 'ollama' && (
          <div>
            <label className="block text-xs text-gray-400 mb-1">
              API Anahtarı{' '}
              {savedConfig?.has_api_key && savedConfig.provider === provider && (
                <span className="text-green-400 ml-1">({savedConfig.api_key_masked} kayıtlı)</span>
              )}
            </label>
            <input
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder={
                savedConfig?.has_api_key && savedConfig.provider === provider
                  ? 'Değiştirmek için yeni anahtar girin...'
                  : 'API anahtarını yapıştırın...'
              }
              className="w-full px-3 py-1.5 bg-gray-800 border border-gray-600 rounded-lg text-sm text-white focus:outline-none focus:border-primary-500"
            />
          </div>
        )}

        {/* Action Buttons: Save + Test */}
        <div className="flex gap-2 pt-1">
          <button
            onClick={handleSave}
            disabled={saving}
            className="flex-1 py-2 px-3 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-700 text-white text-xs font-medium rounded-lg flex items-center justify-center gap-1.5 transition-colors"
          >
            {saving ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Save className="w-3.5 h-3.5" />}
            Kaydet
          </button>
          <button
            onClick={handleTestConnection}
            disabled={testing}
            className="flex-1 py-2 px-3 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 text-white text-xs font-medium rounded-lg flex items-center justify-center gap-1.5 transition-colors"
          >
            {testing ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Eye className="w-3.5 h-3.5" />}
            Bağlantı & Vision Testi
          </button>
        </div>

        {saveMsg && <p className="text-xs text-green-400">{saveMsg}</p>}

        {/* Connection & Vision Verification Box */}
        {testResult && (
          <div
            className={clsx(
              'p-3 rounded-lg border text-xs space-y-1.5',
              testResult.connected && testResult.vision_verified
                ? 'bg-green-950/40 border-green-700/60 text-green-200'
                : testResult.connected
                ? 'bg-yellow-950/40 border-yellow-700/60 text-yellow-200'
                : 'bg-red-950/40 border-red-700/60 text-red-200'
            )}
          >
            <div className="flex items-center justify-between font-medium">
              <span className="flex items-center gap-1.5">
                {testResult.connected ? (
                  <CheckCircle2 className="w-4 h-4 text-green-400" />
                ) : (
                  <XCircle className="w-4 h-4 text-red-400" />
                )}
                {testResult.connected ? 'Bağlantı Başarılı' : 'Bağlantı Başarısız'}
              </span>
              {testResult.latency_ms !== undefined && (
                <span className="text-[11px] opacity-80">{testResult.latency_ms} ms</span>
              )}
            </div>

            <div className="flex items-center gap-1.5">
              {testResult.vision_verified ? (
                <>
                  <Eye className="w-3.5 h-3.5 text-green-400" />
                  <span className="text-green-300 font-medium">Görsel Algılama (Vision): VAR (Doğrulandı)</span>
                </>
              ) : (
                <>
                  <EyeOff className="w-3.5 h-3.5 text-yellow-400" />
                  <span className="text-yellow-300 font-medium">
                    Görsel Algılama (Vision): YOK veya Doğrulanamadı
                  </span>
                </>
              )}
            </div>

            <p className="opacity-90">{testResult.message}</p>
            {testResult.details && <p className="text-[11px] opacity-75 break-words">{testResult.details}</p>}
          </div>
        )}
      </div>

      {/* Section 2: 3D Engines & Cloud 3D APIs */}
      <div className="bg-gray-900/60 border border-gray-700 rounded-lg p-3.5 space-y-3">
        <span className="text-sm font-semibold text-gray-200 flex items-center gap-1.5">
          <Box className="w-4 h-4 text-primary-400" />
          3D Üretim Motorları & Bulut API
        </span>

        {/* Registered engines */}
        <div className="space-y-1.5">
          {engines.length === 0 ? (
            <p className="text-xs text-gray-500">Kayıtlı 3D motor bulunamadı.</p>
          ) : (
            engines.map((eng) => (
              <div
                key={eng.name}
                className="flex items-center justify-between px-2.5 py-1.5 bg-gray-800/80 rounded border border-gray-700/70 text-xs"
              >
                <span className="text-gray-200 font-medium">{eng.display_name}</span>
                <span className="text-[11px] px-1.5 py-0.5 rounded bg-gray-700 text-gray-300">
                  {eng.capabilities.gpu_required ? 'GPU' : 'CPU / API'}
                </span>
              </div>
            ))
          )}
        </div>

        {/* Cloud 3D API Keys */}
        <div className="space-y-2 pt-1 border-t border-gray-700/70">
          <div className="flex items-center gap-1 text-xs text-gray-400">
            <KeyRound className="w-3.5 h-3.5" />
            <span>Bulut 3D API Anahtarları (Opsiyonel)</span>
          </div>
          <input
            type="password"
            value={tripoApiKey}
            onChange={(e) => setTripoApiKey(e.target.value)}
            placeholder={
              savedConfig?.has_tripo_key
                ? `Tripo AI Key kayıtlı (${savedConfig.tripo_api_key_masked})`
                : 'Tripo AI API Key (tsk_...)'
            }
            className="w-full px-3 py-1.5 bg-gray-800 border border-gray-600 rounded-lg text-xs text-white focus:outline-none focus:border-primary-500"
          />
          <input
            type="password"
            value={meshyApiKey}
            onChange={(e) => setMeshyApiKey(e.target.value)}
            placeholder={
              savedConfig?.has_meshy_key
                ? `Meshy AI Key kayıtlı (${savedConfig.meshy_api_key_masked})`
                : 'Meshy AI API Key (msy_...)'
            }
            className="w-full px-3 py-1.5 bg-gray-800 border border-gray-600 rounded-lg text-xs text-white focus:outline-none focus:border-primary-500"
          />
          <button
            onClick={handleSave}
            disabled={saving}
            className="w-full py-1.5 bg-gray-700 hover:bg-gray-600 text-white text-xs rounded-lg transition-colors"
          >
            3D API Anahtarlarını Kaydet
          </button>
        </div>
      </div>

      {/* Section 3: Quick Image & 3D Model Analysis */}
      <div className="bg-gray-900/60 border border-gray-700 rounded-lg p-3.5 space-y-3">
        <span className="text-sm font-semibold text-gray-200 flex items-center gap-1.5">
          <ImageIcon className="w-4 h-4 text-primary-400" />
          Hızlı Desen & 3D Model Analizi
        </span>

        <input
          ref={imgInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) handleAnalyzeImageFile(f);
          }}
        />
        <input
          ref={modelInputRef}
          type="file"
          accept=".glb,.gltf,.obj,.stl,.ply"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) handleAnalyzeModelFile(f);
          }}
        />

        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => imgInputRef.current?.click()}
            disabled={analyzingImg}
            className="py-2 px-2.5 bg-gray-800 hover:bg-gray-700 border border-gray-600 rounded-lg text-xs text-gray-200 flex items-center justify-center gap-1.5"
          >
            {analyzingImg ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ImageIcon className="w-3.5 h-3.5" />}
            Resim Analiz Et
          </button>
          <button
            onClick={() => modelInputRef.current?.click()}
            disabled={analyzingModel}
            className="py-2 px-2.5 bg-gray-800 hover:bg-gray-700 border border-gray-600 rounded-lg text-xs text-gray-200 flex items-center justify-center gap-1.5"
          >
            {analyzingModel ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Box className="w-3.5 h-3.5" />}
            3D Model Analiz Et
          </button>
        </div>

        {analysisError && (
          <div className="p-2.5 bg-red-950/40 border border-red-700/60 rounded text-xs text-red-300 flex items-start gap-1.5">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{analysisError}</span>
          </div>
        )}

        {imgAnalysis && (
          <div className="p-3 bg-gray-800 rounded-lg border border-gray-700 text-xs space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-primary-300">{imgAnalysis.object_category}</span>
              <span className="text-[11px] text-gray-400">Simetri: {imgAnalysis.symmetry}</span>
            </div>
            <p className="text-gray-300">{imgAnalysis.summary}</p>
            {imgAnalysis.surface_patterns.length > 0 && (
              <div>
                <span className="text-gray-400 font-medium">Desenler:</span>
                <div className="flex flex-wrap gap-1 mt-1">
                  {imgAnalysis.surface_patterns.map((pat, i) => (
                    <span key={i} className="px-1.5 py-0.5 bg-gray-700 rounded text-[11px] text-gray-200">
                      {pat}
                    </span>
                  ))}
                </div>
              </div>
            )}
            {imgAnalysis.materials.length > 0 && (
              <div className="space-y-1">
                <span className="text-gray-400 font-medium">Malzemeler & PBR:</span>
                {imgAnalysis.materials.map((m, i) => (
                  <div key={i} className="flex justify-between bg-gray-900/60 px-2 py-1 rounded text-[11px]">
                    <span className="text-gray-200">{m.name}</span>
                    <span className="text-gray-400">
                      R:{m.estimated_roughness} | M:{m.estimated_metallic}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {modelAnalysis && (
          <div className="p-3 bg-gray-800 rounded-lg border border-gray-700 text-xs space-y-2">
            <div className="font-semibold text-primary-300">
              Mesh Raporu ({modelAnalysis.mesh_stats.file_format.toUpperCase()})
            </div>
            <div className="grid grid-cols-2 gap-1 text-[11px] text-gray-300">
              <span>Vertex: {modelAnalysis.mesh_stats.vertices.toLocaleString()}</span>
              <span>Yüz (Face): {modelAnalysis.mesh_stats.faces.toLocaleString()}</span>
              <span>UV Haritası: {modelAnalysis.mesh_stats.has_uvs ? 'Var' : 'Yok'}</span>
              <span>Watertight: {modelAnalysis.mesh_stats.is_watertight ? 'Evet' : 'Hayır'}</span>
            </div>
            {modelAnalysis.improvement_tips.length > 0 && (
              <ul className="list-disc list-inside text-[11px] text-yellow-300 space-y-1">
                {modelAnalysis.improvement_tips.map((tip, i) => (
                  <li key={i}>{tip}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
