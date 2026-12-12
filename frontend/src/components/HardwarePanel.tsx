import { useQuery } from '@tanstack/react-query';
import { Cpu, HardDrive, Zap, Activity } from 'lucide-react';
import { hardwareApi } from '@/lib/api';

export function HardwarePanel() {
  const { data: hardwareInfo, isLoading } = useQuery({
    queryKey: ['hardware-info'],
    queryFn: hardwareApi.getInfo,
    refetchInterval: 5000, // Update every 5 seconds
  });

  const { data: profileSettings } = useQuery({
    queryKey: ['hardware-profile'],
    queryFn: hardwareApi.getProfile,
  });

  if (isLoading) {
    return (
      <div className="p-4 text-center text-gray-400">
        Loading hardware info...
      </div>
    );
  }

  if (!hardwareInfo) {
    return (
      <div className="p-4 text-center text-gray-400">
        Failed to load hardware info
      </div>
    );
  }

  const formatBytes = (bytes: number) => {
    const gb = bytes / (1024 ** 3);
    return `${gb.toFixed(2)} GB`;
  };

  const profileColors = {
    low_vram: 'text-yellow-400',
    balanced: 'text-blue-400',
    high_detail: 'text-green-400',
  };

  return (
    <div className="flex flex-col h-full overflow-y-auto scrollbar-thin p-4">
      <h2 className="text-lg font-semibold mb-4">Hardware Info</h2>

      {/* Profile Badge */}
      <div className="mb-6 p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-gray-400">Current Profile</span>
          <Zap className="w-4 h-4 text-primary-500" />
        </div>
        <div className={`text-2xl font-bold ${profileColors[hardwareInfo.recommended_profile]}`}>
          {hardwareInfo.recommended_profile.replace('_', ' ').toUpperCase()}
        </div>
        {profileSettings && (
          <div className="mt-2 text-xs text-gray-400 space-y-1">
            <div>Max Resolution: {profileSettings.max_resolution}px</div>
            <div>Concurrent Jobs: {profileSettings.max_concurrent_jobs}</div>
            <div>Texture Quality: {profileSettings.texture_quality}</div>
          </div>
        )}
      </div>

      {/* CPU Info */}
      <div className="mb-4 p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center gap-2 mb-3">
          <Cpu className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold">CPU</h3>
        </div>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-400">Cores</span>
            <span className="font-medium">{hardwareInfo.cpu_count}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Max Frequency</span>
            <span className="font-medium">{hardwareInfo.cpu_freq_max.toFixed(0)} MHz</span>
          </div>
        </div>
      </div>

      {/* Memory Info */}
      <div className="mb-4 p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center gap-2 mb-3">
          <HardDrive className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold">System Memory</h3>
        </div>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-400">Total</span>
            <span className="font-medium">{formatBytes(hardwareInfo.total_memory)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Available</span>
            <span className="font-medium">{formatBytes(hardwareInfo.available_memory)}</span>
          </div>
          <div className="mt-2">
            <div className="w-full bg-gray-600 rounded-full h-2">
              <div
                className="bg-primary-500 h-full rounded-full transition-all"
                style={{
                  width: `${((hardwareInfo.total_memory - hardwareInfo.available_memory) / hardwareInfo.total_memory) * 100}%`
                }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* GPU Info */}
      <div className="mb-4 p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center gap-2 mb-3">
          <Activity className="w-5 h-5 text-primary-500" />
          <h3 className="font-semibold">GPU</h3>
        </div>
        
        {hardwareInfo.gpus.length === 0 ? (
          <div className="text-sm text-gray-400">No GPU detected (CPU mode)</div>
        ) : (
          <div className="space-y-3">
            {hardwareInfo.gpus.map((gpu, index) => (
              <div key={index} className="space-y-2 text-sm">
                <div className="font-medium text-gray-200">{gpu.name}</div>
                <div className="flex justify-between">
                  <span className="text-gray-400">VRAM Total</span>
                  <span className="font-medium">{formatBytes(gpu.memory_total)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">VRAM Used</span>
                  <span className="font-medium">{formatBytes(gpu.memory_used)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">VRAM Free</span>
                  <span className="font-medium">{formatBytes(gpu.memory_free)}</span>
                </div>
                {gpu.driver_version && (
                  <div className="flex justify-between">
                    <span className="text-gray-400">Driver</span>
                    <span className="font-medium text-xs">{gpu.driver_version}</span>
                  </div>
                )}
                <div className="mt-2">
                  <div className="w-full bg-gray-600 rounded-full h-2">
                    <div
                      className="bg-green-500 h-full rounded-full transition-all"
                      style={{
                        width: `${(gpu.memory_used / gpu.memory_total) * 100}%`
                      }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* GPU Capability Status */}
      <div className="p-4 bg-gray-700 rounded-lg">
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-400">GPU Acceleration</span>
          <span className={`text-sm font-medium ${hardwareInfo.can_use_gpu ? 'text-green-400' : 'text-gray-400'}`}>
            {hardwareInfo.can_use_gpu ? 'Enabled' : 'Disabled'}
          </span>
        </div>
      </div>
    </div>
  );
}
