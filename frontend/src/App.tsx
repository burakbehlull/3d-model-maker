import { useState, useEffect } from 'react';
import { useMutation, useQueryClient, useQuery } from '@tanstack/react-query';
import { Sidebar } from './components/Sidebar';
import { ModelViewer } from './components/ModelViewer';
import { JobPanel } from './components/JobPanel';
import { HardwarePanel } from './components/HardwarePanel';
import { SettingsPanel } from './components/SettingsPanel';
import { UploadPanel } from './components/UploadPanel';
import { ModelsPanel } from './components/ModelsPanel';
import { useIsTauri } from './hooks/useIsTauri';
import { jobsApi } from './lib/api';
import type { ExportFormat, Job } from './types';

function App() {
  const [activePanel, setActivePanel] = useState<'upload' | 'jobs' | 'models' | 'hardware' | 'settings'>('upload');
  const [currentModelUrl, setCurrentModelUrl] = useState<string | undefined>(undefined);
  const [currentJobId, setCurrentJobId] = useState<string | undefined>(undefined);
  const isTauri = useIsTauri();
  const queryClient = useQueryClient();

  // Fetch jobs to monitor completion
  const { data: jobs = [] } = useQuery({
    queryKey: ['jobs'],
    queryFn: jobsApi.list,
    refetchInterval: 2000,
  });

  // Auto-load completed model
  useEffect(() => {
    if (!Array.isArray(jobs) || jobs.length === 0) return;

    // Find most recent completed job
    const completedJob = jobs.find((job: Job) => 
      job.status === 'completed' && job.result?.output_file
    );

    if (completedJob && completedJob.result?.output_file) {
      // Build model URL from backend
      const modelUrl = `http://127.0.0.1:8000/${completedJob.result.output_file.replace(/\\/g, '/')}`;
      setCurrentModelUrl(modelUrl);
      setCurrentJobId(completedJob.id);
      console.log('Loading model:', modelUrl);
    }
  }, [jobs]);

  // Create job from images
  const createJobMutation = useMutation({
    mutationFn: jobsApi.createFromImages,
    onSuccess: (job) => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
      setActivePanel('jobs');
      console.log('Job created:', job.id);
    },
  });

  const handleExport = async (format: ExportFormat) => {
    if (!currentJobId) {
      console.error('No job selected for export');
      return;
    }
    
    try {
      await jobsApi.downloadExport(currentJobId, format);
      console.log('Exported as:', format);
    } catch (error) {
      console.error('Export failed:', error);
    }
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
            {activePanel === 'models' && <ModelsPanel />}
            {activePanel === 'hardware' && <HardwarePanel />}
            {activePanel === 'settings' && <SettingsPanel />}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
