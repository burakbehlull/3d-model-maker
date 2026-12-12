import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  Trash2, 
  XCircle, 
  Download, 
  Clock, 
  CheckCircle, 
  AlertCircle,
  Loader,
  Eye,
  ImageIcon,
  Layers,
  Palette,
  FileOutput,
} from 'lucide-react';
import clsx from 'clsx';
import { jobsApi } from '@/lib/api';
import type { Job, JobStatus, ExportFormat } from '@/types';

export function JobPanel() {
  const queryClient = useQueryClient();

  // Fetch jobs
  const { data: jobs = [], isLoading } = useQuery({
    queryKey: ['jobs'],
    queryFn: jobsApi.list,
    refetchInterval: 2000, // Poll every 2 seconds
  });

  // Cancel job mutation
  const cancelJobMutation = useMutation({
    mutationFn: jobsApi.cancel,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
    },
  });

  // Delete job mutation
  const deleteJobMutation = useMutation({
    mutationFn: jobsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
    },
  });

  // Export job mutation
  const exportJobMutation = useMutation({
    mutationFn: ({ jobId, format }: { jobId: string; format: ExportFormat }) =>
      jobsApi.downloadExport(jobId, format),
  });

  const activeJobs = jobs.filter(
    (job) => job.status === 'queued' || 
             job.status === 'preprocessing' || 
             job.status === 'generating_mesh' ||
             job.status === 'texturing' ||
             job.status === 'exporting'
  );
  
  const completedJobs = jobs.filter(
    (job) => job.status === 'completed' || 
             job.status === 'failed' || 
             job.status === 'cancelled'
  );

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <h2 className="text-lg font-semibold">Job Queue</h2>
        <p className="text-xs text-gray-400 mt-1">
          {activeJobs.length} active • {completedJobs.length} completed
        </p>
      </div>

      {/* Jobs List */}
      <div className="flex-1 overflow-y-auto scrollbar-thin">
        {isLoading ? (
          <div className="text-center text-gray-400 py-8">
            <Loader className="w-6 h-6 animate-spin mx-auto mb-2" />
            Loading jobs...
          </div>
        ) : jobs.length === 0 ? (
          <div className="text-center text-gray-400 py-8 px-4">
            <Clock className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p className="text-sm">No jobs yet.</p>
            <p className="text-xs text-gray-500 mt-1">
              Create a 3D model from the Upload panel
            </p>
          </div>
        ) : (
          <div className="p-4 space-y-3">
            {/* Active Jobs */}
            {activeJobs.length > 0 && (
              <div className="mb-6">
                <h3 className="text-xs font-semibold text-gray-400 uppercase mb-2">
                  Active
                </h3>
                {activeJobs.map((job) => (
                  <JobCard
                    key={job.id}
                    job={job}
                    onCancel={() => cancelJobMutation.mutate(job.id)}
                    onDelete={() => deleteJobMutation.mutate(job.id)}
                    onExport={(format) => exportJobMutation.mutate({ jobId: job.id, format })}
                  />
                ))}
              </div>
            )}

            {/* Completed Jobs */}
            {completedJobs.length > 0 && (
              <div>
                <h3 className="text-xs font-semibold text-gray-400 uppercase mb-2">
                  Completed
                </h3>
                {completedJobs.map((job) => (
                  <JobCard
                    key={job.id}
                    job={job}
                    onCancel={() => cancelJobMutation.mutate(job.id)}
                    onDelete={() => deleteJobMutation.mutate(job.id)}
                    onExport={(format) => exportJobMutation.mutate({ jobId: job.id, format })}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

interface JobCardProps {
  job: Job;
  onCancel: () => void;
  onDelete: () => void;
  onExport: (format: ExportFormat) => void;
}

function JobCard({ job, onCancel, onDelete, onExport }: JobCardProps) {
  const statusConfig = {
    queued: { 
      icon: Clock, 
      color: 'text-gray-400', 
      bg: 'bg-gray-800/50',
      label: 'Queued'
    },
    preprocessing: { 
      icon: ImageIcon, 
      color: 'text-blue-400', 
      bg: 'bg-blue-900/20',
      label: 'Preprocessing'
    },
    generating_mesh: { 
      icon: Layers, 
      color: 'text-purple-400', 
      bg: 'bg-purple-900/20',
      label: 'Generating Mesh'
    },
    texturing: { 
      icon: Palette, 
      color: 'text-pink-400', 
      bg: 'bg-pink-900/20',
      label: 'Texturing'
    },
    exporting: { 
      icon: FileOutput, 
      color: 'text-yellow-400', 
      bg: 'bg-yellow-900/20',
      label: 'Exporting'
    },
    completed: { 
      icon: CheckCircle, 
      color: 'text-green-400', 
      bg: 'bg-green-900/20',
      label: 'Completed'
    },
    failed: { 
      icon: AlertCircle, 
      color: 'text-red-400', 
      bg: 'bg-red-900/20',
      label: 'Failed'
    },
    cancelled: { 
      icon: XCircle, 
      color: 'text-gray-400', 
      bg: 'bg-gray-800/50',
      label: 'Cancelled'
    },
  };

  const config = statusConfig[job.status as JobStatus];
  const StatusIcon = config.icon;
  const isActive = ['queued', 'preprocessing', 'generating_mesh', 'texturing', 'exporting'].includes(job.status);

  return (
    <div className={clsx('rounded-lg p-3 border border-gray-700 mb-3', config.bg)}>
      {/* Header */}
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          <StatusIcon className={clsx('w-4 h-4', config.color, isActive && 'animate-pulse')} />
          <span className="text-xs font-medium">{config.label}</span>
        </div>
        
        <div className="flex gap-1">
          {isActive && (
            <button
              onClick={onCancel}
              className="p-1 hover:bg-gray-700 rounded transition-colors"
              title="Cancel"
            >
              <XCircle className="w-4 h-4 text-gray-400" />
            </button>
          )}
          {!isActive && (
            <button
              onClick={onDelete}
              className="p-1 hover:bg-gray-700 rounded transition-colors"
              title="Delete"
            >
              <Trash2 className="w-4 h-4 text-gray-400" />
            </button>
          )}
        </div>
      </div>

      {/* Progress */}
      {isActive && (
        <div className="mb-2">
          <div className="w-full bg-gray-700 rounded-full h-1.5 overflow-hidden">
            <div
              className={clsx(
                'h-full transition-all duration-300',
                config.color.replace('text-', 'bg-')
              )}
              style={{ width: `${job.progress * 100}%` }}
            />
          </div>
          {job.message && (
            <p className="text-xs text-gray-400 mt-1">{job.message}</p>
          )}
        </div>
      )}

      {/* Result */}
      {job.status === 'completed' && job.result && (
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-400">
              {job.result.format.toUpperCase()} • {(job.result.file_size / 1024).toFixed(1)} KB
            </span>
            <span className="text-gray-500">
              {job.result.generation_time.toFixed(1)}s
            </span>
          </div>
          <div className="flex gap-1">
            {(['glb', 'stl', 'obj'] as ExportFormat[]).map((format) => (
              <button
                key={format}
                onClick={() => onExport(format)}
                className="flex-1 flex items-center justify-center gap-1 px-2 py-1.5 bg-gray-700 hover:bg-gray-600 rounded text-xs transition-colors"
              >
                <Download className="w-3 h-3" />
                .{format}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Error */}
      {job.status === 'failed' && job.error && (
        <p className="text-xs text-red-400 bg-red-900/10 p-2 rounded">{job.error}</p>
      )}

      {/* Metadata */}
      <div className="mt-2 pt-2 border-t border-gray-700/50 text-xs text-gray-500 flex items-center justify-between">
        <span>ID: {job.id.slice(0, 8)}</span>
        <span>{new Date(job.created_at).toLocaleTimeString()}</span>
      </div>
    </div>
  );
}
