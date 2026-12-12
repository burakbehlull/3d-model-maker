import { useCallback, useEffect, useState } from 'react';
import { invoke } from '@tauri-apps/api/core';
import { open as openDialog } from '@tauri-apps/plugin-dialog';
import { open as openUrl } from '@tauri-apps/plugin-shell';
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

export function useTauriCommands() {
  const isTauri = useIsTauri();
  const [backendStatus, setBackendStatus] = useState<BackendStatus | null>(null);

  // Check backend status periodically
  useEffect(() => {
    if (!isTauri) return;

    const checkStatus = async () => {
      try {
        const status = await invoke<BackendStatus>('check_backend_status');
        setBackendStatus(status);
      } catch (error) {
        console.error('Failed to check backend status:', error);
      }
    };

    checkStatus();
    const interval = setInterval(checkStatus, 5000); // Check every 5 seconds

    return () => clearInterval(interval);
  }, [isTauri]);

  const startBackend = useCallback(async () => {
    if (!isTauri) return;

    try {
      const result = await invoke<string>('start_backend');
      console.log('Backend started:', result);
      
      // Refresh status
      const status = await invoke<BackendStatus>('check_backend_status');
      setBackendStatus(status);
      
      return result;
    } catch (error) {
      console.error('Failed to start backend:', error);
      throw error;
    }
  }, [isTauri]);

  const stopBackend = useCallback(async () => {
    if (!isTauri) return;

    try {
      const result = await invoke<string>('stop_backend');
      console.log('Backend stopped:', result);
      
      // Refresh status
      const status = await invoke<BackendStatus>('check_backend_status');
      setBackendStatus(status);
      
      return result;
    } catch (error) {
      console.error('Failed to stop backend:', error);
      throw error;
    }
  }, [isTauri]);

  const restartBackend = useCallback(async () => {
    if (!isTauri) return;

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
    if (!isTauri) return null;

    try {
      return await invoke<HardwareInfo>('get_hardware_info');
    } catch (error) {
      console.error('Failed to get hardware info:', error);
      throw error;
    }
  }, [isTauri]);

  const openOutputFolder = useCallback(async () => {
    if (!isTauri) return;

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

  const openInBrowser = useCallback(async (url: string = 'http://localhost:8000') => {
    if (!isTauri) {
      window.open(url, '_blank');
      return;
    }

    try {
      await openUrl(url);
    } catch (error) {
      console.error('Failed to open in browser:', error);
      throw error;
    }
  }, [isTauri]);

  const openFileInExplorer = useCallback(async (path: string) => {
    if (!isTauri) return;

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
