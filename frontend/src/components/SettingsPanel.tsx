import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  Settings, 
  Save, 
  RotateCcw, 
  Zap, 
  Cpu, 
  AlertCircle,
  Power,
  RefreshCw,
  FolderOpen,
  ExternalLink,
  CheckCircle,
  XCircle,
} from 'lucide-react';
import clsx from 'clsx';
import { hardwareApi } from '@/lib/api';
import { useTauriCommands } from '@/hooks/useTauriCommands';
import type { HardwareProfile } from '@/types';

interface SettingsData {
  hardware_profile: HardwareProfile | 'auto';
  force_cpu: boolean;
  low_vram_threshold: number;
  balanced_vram_threshold: number;
  high_vram_threshold: number;
  max_concurrent_jobs: number;
}

export function SettingsPanel() {
  const queryClient = useQueryClient();
  const tauri = useTauriCommands();
  
  const { data: hardwareInfo } = useQuery({
    queryKey: ['hardware-info'],
    queryFn: hardwareApi.getInfo,
  });

  const { data: currentProfile } = useQuery({
    queryKey: ['hardware-profile'],
    queryFn: hardwareApi.getProfile,
  });

  // Local state for form
  const [settings, setSettings] = useState<SettingsData>({
    hardware_profile: 'auto',
    force_cpu: false,
    low_vram_threshold: 4,
    balanced_vram_threshold: 8,
    high_vram_threshold: 12,
    max_concurrent_jobs: 2,
  });

  const [hasChanges, setHasChanges] = useState(false);

  // Load current settings (simulated - in real app, would fetch from backend)
  useEffect(() => {
    // In a real implementation, fetch from backend API
    const savedSettings = localStorage.getItem('app-settings');
    if (savedSettings) {
      setSettings(JSON.parse(savedSettings));
    }
  }, []);

  const handleSettingChange = (key: keyof SettingsData, value: any) => {
    setSettings(prev => ({ ...prev, [key]: value }));
    setHasChanges(true);
  };

  const handleSave = () => {
    // Save to localStorage (in real app, would save to backend)
    localStorage.setItem('app-settings', JSON.stringify(settings));
    setHasChanges(false);
    
    // Show notification
    alert('Ayarlar kaydedildi! Değişikliklerin etkili olması için backend\'i yeniden başlatın.');
  };

  const handleReset = () => {
    const defaults: SettingsData = {
      hardware_profile: 'auto',
      force_cpu: false,
      low_vram_threshold: 4,
      balanced_vram_threshold: 8,
      high_vram_threshold: 12,
      max_concurrent_jobs: 2,
    };
    setSettings(defaults);
    setHasChanges(true);
  };

  const totalVRAM = hardwareInfo?.gpus.reduce((sum, gpu) => sum + gpu.memory_total, 0) || 0;
  const totalVRAMGB = totalVRAM / (1024 ** 3);

  return (
    <div className="flex flex-col h-full overflow-y-auto scrollbar-thin">
      {/* Header */}
      <div className="p-4 border-b border-gray-700 sticky top-0 bg-gray-800 z-10">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2">
            <Settings className="w-5 h-5 text-primary-500" />
            <h2 className="text-lg font-semibold">Ayarlar</h2>
          </div>
          
          {hasChanges && (
            <div className="flex gap-2">
              <button
                onClick={handleReset}
                className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 rounded transition-colors flex items-center gap-1"
              >
                <RotateCcw className="w-3 h-3" />
                Sıfırla
              </button>
              <button
                onClick={handleSave}
                className="px-3 py-1 text-sm bg-primary-600 hover:bg-primary-700 rounded transition-colors flex items-center gap-1"
              >
                <Save className="w-3 h-3" />
                Kaydet
              </button>
            </div>
          )}
        </div>
        
        {hasChanges && (
          <div className="flex items-center gap-2 text-xs text-yellow-400 mt-2">
            <AlertCircle className="w-3 h-3" />
            <span>Kaydedilmemiş değişiklikler var</span>
          </div>
        )}
      </div>

      <div className="p-4 space-y-6">
        {/* Tauri Desktop Controls */}
        {tauri.isTauri && (
          <div className="space-y-3">
            <h3 className="font-semibold flex items-center gap-2">
              <Power className="w-4 h-4 text-primary-500" />
              Backend Service (Desktop)
            </h3>

            {/* Backend Status */}
            <div className="p-4 bg-gray-700 rounded-lg">
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium">Service Status</span>
                <div className="flex items-center gap-2">
                  {tauri.backendStatus?.healthy ? (
                    <>
                      <CheckCircle className="w-4 h-4 text-green-400" />
                      <span className="text-sm text-green-400">Running</span>
                    </>
                  ) : tauri.backendStatus?.running ? (
                    <>
                      <AlertCircle className="w-4 h-4 text-yellow-400" />
                      <span className="text-sm text-yellow-400">Starting...</span>
                    </>
                  ) : (
                    <>
                      <XCircle className="w-4 h-4 text-gray-400" />
                      <span className="text-sm text-gray-400">Stopped</span>
                    </>
                  )}
                </div>
              </div>

              {tauri.backendStatus?.url && (
                <div className="text-xs text-gray-400 mb-3">
                  URL: <code className="bg-gray-800 px-2 py-1 rounded">{tauri.backendStatus.url}</code>
                </div>
              )}

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => tauri.startBackend()}
                  disabled={tauri.backendStatus?.running}
                  className="flex items-center justify-center gap-2 px-3 py-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg text-sm transition-colors"
                >
                  <Power className="w-4 h-4" />
                  Start
                </button>
                <button
                  onClick={() => tauri.stopBackend()}
                  disabled={!tauri.backendStatus?.running}
                  className="flex items-center justify-center gap-2 px-3 py-2 bg-red-600 hover:bg-red-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg text-sm transition-colors"
                >
                  <Power className="w-4 h-4" />
                  Stop
                </button>
                <button
                  onClick={() => tauri.restartBackend()}
                  disabled={!tauri.backendStatus?.running}
                  className="flex items-center justify-center gap-2 px-3 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg text-sm transition-colors col-span-2"
                >
                  <RefreshCw className="w-4 h-4" />
                  Restart
                </button>
              </div>
            </div>

            {/* Desktop Actions */}
            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => tauri.openOutputFolder()}
                className="flex items-center justify-center gap-2 px-3 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg text-sm transition-colors"
              >
                <FolderOpen className="w-4 h-4" />
                Output Folder
              </button>
              <button
                onClick={() => tauri.openInBrowser()}
                className="flex items-center justify-center gap-2 px-3 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg text-sm transition-colors"
              >
                <ExternalLink className="w-4 h-4" />
                Open in Browser
              </button>
            </div>

            <div className="h-px bg-gray-700" />
          </div>
        )}

        {/* Current Hardware Status */}
        <div className="p-4 bg-gray-700 rounded-lg">
          <h3 className="font-semibold mb-3 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-primary-500" />
            Mevcut Donanım
          </h3>
          
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-400">CPU Çekirdek</span>
              <span className="font-medium">{hardwareInfo?.cpu_count || 'N/A'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Toplam RAM</span>
              <span className="font-medium">
                {hardwareInfo ? (hardwareInfo.total_memory / (1024 ** 3)).toFixed(2) + ' GB' : 'N/A'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Toplam VRAM</span>
              <span className="font-medium">
                {totalVRAMGB > 0 ? totalVRAMGB.toFixed(2) + ' GB' : 'GPU Yok'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Tespit Edilen Profil</span>
              <span className={clsx(
                'font-medium px-2 py-0.5 rounded text-xs',
                hardwareInfo?.recommended_profile === 'low_vram' && 'bg-yellow-900/30 text-yellow-400',
                hardwareInfo?.recommended_profile === 'balanced' && 'bg-blue-900/30 text-blue-400',
                hardwareInfo?.recommended_profile === 'high_detail' && 'bg-green-900/30 text-green-400',
              )}>
                {hardwareInfo?.recommended_profile.replace('_', ' ').toUpperCase() || 'N/A'}
              </span>
            </div>
          </div>
        </div>

        {/* Hardware Profile Setting */}
        <div className="space-y-3">
          <label className="block">
            <span className="text-sm font-medium flex items-center gap-2 mb-2">
              <Zap className="w-4 h-4 text-primary-500" />
              Donanım Profili
            </span>
            <select
              value={settings.hardware_profile}
              onChange={(e) => handleSettingChange('hardware_profile', e.target.value)}
              className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="auto">Otomatik (Önerilen)</option>
              <option value="low_vram">Düşük VRAM (&lt; 4GB)</option>
              <option value="balanced">Dengeli (4-12GB)</option>
              <option value="high_detail">Yüksek Detay (&gt; 12GB)</option>
            </select>
            <p className="text-xs text-gray-400 mt-1">
              Otomatik mod GPU'nuzu tespit eder ve optimal ayarları seçer
            </p>
          </label>

          {/* Force CPU */}
          <label className="flex items-center justify-between p-3 bg-gray-700 rounded-lg cursor-pointer">
            <div>
              <span className="text-sm font-medium">CPU Modunu Zorla</span>
              <p className="text-xs text-gray-400 mt-1">GPU yerine sadece CPU kullan</p>
            </div>
            <input
              type="checkbox"
              checked={settings.force_cpu}
              onChange={(e) => handleSettingChange('force_cpu', e.target.checked)}
              className="w-5 h-5 rounded bg-gray-600 border-gray-500 text-primary-600 focus:ring-primary-500"
            />
          </label>
        </div>

        {/* VRAM Thresholds */}
        <div className="space-y-4">
          <h3 className="font-semibold text-sm">VRAM Eşikleri (GB)</h3>
          
          <label className="block">
            <div className="flex justify-between mb-2">
              <span className="text-sm text-gray-400">Düşük VRAM</span>
              <span className="text-sm font-medium">&lt; {settings.low_vram_threshold} GB</span>
            </div>
            <input
              type="range"
              min="1"
              max="8"
              step="1"
              value={settings.low_vram_threshold}
              onChange={(e) => handleSettingChange('low_vram_threshold', parseInt(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-yellow-500"
            />
          </label>

          <label className="block">
            <div className="flex justify-between mb-2">
              <span className="text-sm text-gray-400">Dengeli VRAM</span>
              <span className="text-sm font-medium">{settings.low_vram_threshold}-{settings.balanced_vram_threshold} GB</span>
            </div>
            <input
              type="range"
              min="4"
              max="16"
              step="1"
              value={settings.balanced_vram_threshold}
              onChange={(e) => handleSettingChange('balanced_vram_threshold', parseInt(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
            />
          </label>

          <label className="block">
            <div className="flex justify-between mb-2">
              <span className="text-sm text-gray-400">Yüksek Detay VRAM</span>
              <span className="text-sm font-medium">&gt; {settings.high_vram_threshold} GB</span>
            </div>
            <input
              type="range"
              min="8"
              max="24"
              step="1"
              value={settings.high_vram_threshold}
              onChange={(e) => handleSettingChange('high_vram_threshold', parseInt(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-green-500"
            />
          </label>
        </div>

        {/* Performance Settings */}
        <div className="space-y-3">
          <h3 className="font-semibold text-sm">Performans Ayarları</h3>
          
          <label className="block">
            <div className="flex justify-between mb-2">
              <span className="text-sm text-gray-400">Maksimum Eşzamanlı İş</span>
              <span className="text-sm font-medium">{settings.max_concurrent_jobs}</span>
            </div>
            <input
              type="range"
              min="1"
              max="8"
              step="1"
              value={settings.max_concurrent_jobs}
              onChange={(e) => handleSettingChange('max_concurrent_jobs', parseInt(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-primary-500"
            />
            <p className="text-xs text-gray-400 mt-1">
              Aynı anda kaç model üretileceği
            </p>
          </label>
        </div>

        {/* Profile Preview */}
        {currentProfile && (
          <div className="p-4 bg-gray-700 rounded-lg border border-gray-600">
            <h3 className="font-semibold text-sm mb-3">Aktif Profil Ayarları</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">Maksimum Çözünürlük</span>
                <span className="font-medium">{currentProfile.max_resolution}px</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Doku Kalitesi</span>
                <span className="font-medium capitalize">{currentProfile.texture_quality}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">GPU Kullanımı</span>
                <span className={clsx(
                  'font-medium',
                  currentProfile.use_gpu ? 'text-green-400' : 'text-gray-400'
                )}>
                  {currentProfile.use_gpu ? 'Aktif' : 'Devre Dışı'}
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Info Box */}
        <div className="p-3 bg-blue-900/20 border border-blue-700/50 rounded-lg">
          <div className="flex gap-2">
            <AlertCircle className="w-4 h-4 text-blue-400 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-blue-300">
              <p className="font-medium mb-1">Not:</p>
              <p>Ayarları değiştirdikten sonra backend servisini yeniden başlatmanız gerekir. 
              Masaüstü uygulamada sistem tepsisinden "Stop Backend" ve ardından "Start Backend" tıklayın.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
