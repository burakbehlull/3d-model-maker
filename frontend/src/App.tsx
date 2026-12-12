import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Sidebar } from './components/Sidebar';
import { ModelViewer } from './components/ModelViewer';
import { JobPanel } from './components/JobPanel';
import { HardwarePanel } from './components/HardwarePanel';
import { SettingsPanel } from './components/SettingsPanel';
import { UploadPanel } from './components/UploadPanel';
import { useIsTauri } from './hooks/useIsTauri';
import { jobsApi } from './lib/api';
import type { ExportFormat } from './types';

function App() {
  const [activePanel, setActivePanel] = useState<'upload' | 'jobs' | 'hardware' | 'settings'>('upload');
  const [currentModelUrl, setCurrentModelUrl] = useState<string | undefined>(undefined);
  const isTauri = useIsTauri();
  const queryClient = useQueryClient();

  // Create job from images
  const createJobMutation = useMutation({
    mutationFn: jobsApi.createFromImages,
    onSuccess: (job) => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
      setActivePanel('jobs');
      // TODO: Poll for job completion and load model
      console.log('Job created:', job.id);
    },
  });

  const handleExport = async (format: ExportFormat) => {
    // TODO: Get current job ID
    console.log('Export as:', format);
  };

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
              <span className="text-gray-400">Backend:</span>
              <span className="ml-2 inline-flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></span>
                <span className="text-green-400">Connected</span>
              </span>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 flex overflow-hidden">
          {/* 3D Viewport */}
          <div className="flex-1 relative">
            <ModelViewer modelUrl={currentModelUrl} onExport={handleExport} />
          </div>

          {/* Right Panel */}
          <div className="w-96 bg-gray-800 border-l border-gray-700 overflow-hidden">
            {activePanel === 'upload' && (
              <UploadPanel 
                onGenerate={createJobMutation.mutate} 
                isGenerating={createJobMutation.isPending}
              />
            )}
            {activePanel === 'jobs' && <JobPanel />}
            {activePanel === 'hardware' && <HardwarePanel />}
            {activePanel === 'settings' && <SettingsPanel />}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
