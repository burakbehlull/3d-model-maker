import { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { ViewportCanvas } from './components/ViewportCanvas';
import { JobPanel } from './components/JobPanel';
import { HardwarePanel } from './components/HardwarePanel';
import { SettingsPanel } from './components/SettingsPanel';
import { useIsTauri } from './hooks/useIsTauri';

function App() {
  const [activePanel, setActivePanel] = useState<'jobs' | 'hardware' | 'settings' | null>('jobs');
  const isTauri = useIsTauri();

  return (
    <div className="flex h-screen bg-gray-900 text-gray-100">
      {/* Sidebar */}
      <Sidebar activePanel={activePanel} onPanelChange={setActivePanel} />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-gray-800 border-b border-gray-700 px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Universal 3D Studio</h1>
            <p className="text-sm text-gray-400">
              {isTauri ? 'Desktop Application' : 'Web Dashboard'}
            </p>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="text-sm">
              <span className="text-gray-400">Status:</span>
              <span className="ml-2 inline-flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></span>
                <span className="text-green-400">Ready</span>
              </span>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 flex overflow-hidden">
          {/* 3D Viewport */}
          <div className="flex-1 relative">
            <ViewportCanvas />
          </div>

          {/* Right Panel */}
          {activePanel && (
            <div className="w-96 bg-gray-800 border-l border-gray-700 overflow-hidden">
              {activePanel === 'jobs' && <JobPanel />}
              {activePanel === 'hardware' && <HardwarePanel />}
              {activePanel === 'settings' && <SettingsPanel />}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
