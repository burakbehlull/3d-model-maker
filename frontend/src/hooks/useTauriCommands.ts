import { useCallback, useEffect, useState } from 'react';
import { useIsTauri } from './useIsTauri';

interface BackendStatus {
  running: boolean;
  url: string;
  healthy: boolean;
}

interface HardwareInfo {
  total_memory: number;
  available_memory: number;
  cpu_count: number;
  gpu_info: Array<{
    name: string;
    vram: number;
  }>;
  recommended_profile: string;
}

// Conditional Tauri imports - only load in Tauri context
let invoke: any;
let openDialog: any;
let openUrl: any;

if (typeof window !== 'undefined' && (window as any).__TAURI__) {
  import('@tauri-apps/api/core').then(module => {
    invoke = module.invoke;
  }).catch(() => {
    console.warn('Tauri core not available');
  });
  
  import('@tauri-apps/plugin-dialog').then(module => {
    openDialog = module.open;
  }).catch(() => {
    console.warn('Tauri dialog plugin not available');
  });
  
  import('@tauri-apps/plugin-shell').then(module => {
    openUrl = module.open;
  }).catch(() => {
    console.warn('Tauri shell plugin not available');
  });
}

export function useTauriCommands() {
  const isTauri = useIsTauri();
  const [backendStatus, setBackendStatus] = useState<BackendStatus | null>(null);

  // Check backend status periodically
  useEffect(() => {
    if (!isTauri || !invoke) return;

    const checkStatus = async () => {
      try {
        const status = await invoke<BackendStatus>('check_backend_status');
        setBackendStatus(status);
      } catch (error) {
        console.error('Failed to check backend status:', error);
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 5000);

    return () => clearInterval(interval);
  }, [isTauri]);

  const startBackend = useCallback(async () => {
    if (!isTauri || !invoke) return;

    try {
      const result = await invoke<string>('start_backend');
      console.log('Backend started:', result);
      
      const status = await invoke<BackendStatus>('check_backend_status');
      setBackendStatus(status);
      
      return result;
    } catch (error) {
      console.error('Failed to start backend:', error);
      throw error;
    }
  }, [isTauri]);

  const stopBackend = useCallback(async () => {
    if (!isTauri || !invoke) return;

    try {
      const result = await invoke<string>('stop_backend');
      console.log('Backend stopped:', result);
      
      const status = await invoke<BackendStatus>('check_backend_status');
      setBackendStatus(status);
      
      return result;
    } catch (error) {
      console.error('Failed to stop backend:', error);
      throw error;
    }
  }, [isTauri]);

  const restartBackend = useCallback(async () => {
    if (!isTauri || !invoke) return;

    try {
      await stopBackend();
      await new Promise((resolve) => setTimeout(resolve, 1000));
      await startBackend();
    } catch (error) {
      console.error('Failed to restart backend:', error);
      throw error;
    }
  }, [isTauri, startBackend, stopBackend]);

  const getHardwareInfo = useCallback(async () => {
    if (!isTauri || !invoke) return null;

    try {
      return await invoke<HardwareInfo>('get_hardware_info');
    } catch (error) {
      console.error('Failed to get hardware info:', error);
      throw error;
    }
  }, [isTauri]);

  const openOutputFolder = useCallback(async () => {
    if (!isTauri || !invoke || !openDialog) return;

    try {
      const folder = await openDialog({
        directory: true,
        multiple: false,
        title: 'Select Output Folder',
      });

      if (folder) {
        await invoke('open_file_in_explorer', { path: folder });
      }
    } catch (error) {
      console.error('Failed to open output folder:', error);
      throw error;
    }
  }, [isTauri]);

  const openInBrowser = useCallback(async (url: string = 'http://127.0.0.1:8000') => {
    if (!isTauri) {
      window.open(url, '_blank');
      return;
    }

    if (!openUrl) return;

    try {
      await openUrl(url);
    } catch (error) {
      console.error('Failed to open in browser:', error);
      throw error;
    }
  }, [isTauri]);

  const openFileInExplorer = useCallback(async (path: string) => {
    if (!isTauri || !invoke) return;

    try {
      await invoke('open_file_in_explorer', { path });
    } catch (error) {
      console.error('Failed to open file in explorer:', error);
      throw error;
    }
  }, [isTauri]);

  return {
    isTauri,
    backendStatus,
    startBackend,
    stopBackend,
    restartBackend,
    getHardwareInfo,
    openOutputFolder,
    openInBrowser,
    openFileInExplorer,
  };
}
