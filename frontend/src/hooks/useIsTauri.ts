import { useState, useEffect } from 'react';

/**
 * Hook to detect if running inside Tauri desktop app
 */
export function useIsTauri(): boolean {
  const [isTauri, setIsTauri] = useState(false);

  useEffect(() => {
    // Check if window.__TAURI__ exists (Tauri v2)
    const checkTauri = async () => {
      try {
        // @ts-ignore - Tauri global might not be typed
        if (window.__TAURI__) {
          setIsTauri(true);
        }
      } catch {
        setIsTauri(false);
      }
    };

    checkTauri();
  }, []);

  return isTauri;
}
