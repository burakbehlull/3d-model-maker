import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Play, Trash2, XCircle, Download, Clock, CheckCircle, AlertCircle } from 'lucide-react';
import clsx from 'clsx';
import { jobsApi } from '@/lib/api';
import type { Job, JobStatus } from '@/types';

export function JobPanel() {
  const [promptInput, setPromptInput] = useState('');
  const queryClient = useQueryClient();

  // Fetch jobs
  const { data: jobs = [], isLoading } = useQuery({
    queryKey: ['jobs'],
    queryFn: jobsApi.list,
    refetchInterval: 2000, // Poll every 2 seconds
  });

  // Create job mutation
  const createJobMutation = useMutation({
    mutationFn: jobsApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
      setPromptInput('');
    },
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

  const handleCreateJob = () => {
    if (!promptInput.trim()) return;

    createJobMutation.mutate({
      engine: 'mock',
      output_format: 'glb',
      prompt: promptInput,
      resolution: 1024,
      with_texture: true,
    });
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <h2 className="text-lg font-semibold mb-4">Jobs</h2>

        {/* Create Job Form */}
        <div className="space-y-3">
          <textarea
            value={promptInput}
            onChange={(e) => setPromptInput(e.target.value)}
            placeholder="Describe your 3D model... (e.g., 'A red sports car')"
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-lg text-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary-500"
            rows={3}
          />
          
          <button
            onClick={handleCreateJob}
            disabled={!promptInput.trim() || createJobMutation.isPending}
            className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg transition-colors"
          >
            <Play className="w-4 h-4" />
            {createJobMutation.isPending ? 'Creating...' : 'Generate'}
          </button>
        </div>
      </div>

      {/* Jobs List */}
      <div className="flex-1 overflow-y-auto scrollbar-thin p-4 space-y-3">
        {isLoading ? (
          <div className="text-center text-gray-400 py-8">Loading jobs...</div>
        ) : jobs.length === 0 ? (
          <div className="text-center text-gray-400 py-8">
            No jobs yet. Create one above!
          </div>
        ) : (
          jobs.map((job) => (
            <JobCard
              key={job.id}
              job={job}
              onCancel={() => cancelJobMutation.mutate(job.id)}
              onDelete={() => deleteJobMutation.mutate(job.id)}
            />
          ))
        )}
      </div>
    </div>
  );
}

interface JobCardProps {
  job: Job;
  onCancel: () => void;
  onDelete: () => void;
}

function JobCard({ job, onCancel, onDelete }: JobCardProps) {
  const statusConfig = {
    pending: { icon: Clock, color: 'text-gray-400', bg: 'bg-gray-700' },
    running: { icon: Play, color: 'text-blue-400', bg: 'bg-blue-900/30' },
    completed: { icon: CheckCircle, color: 'text-green-400', bg: 'bg-green-900/30' },
    failed: { icon: AlertCircle, color: 'text-red-400', bg: 'bg-red-900/30' },
    cancelled: { icon: XCircle, color: 'text-gray-400', bg: 'bg-gray-700' },
  };

  const config = statusConfig[job.status as JobStatus];
  const StatusIcon = config.icon;

  return (
    <div className={clsx('rounded-lg p-3 border border-gray-700', config.bg)}>
      {/* Header */}
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          <StatusIcon className={clsx('w-4 h-4', config.color)} />
          <span className="text-xs font-medium uppercase">{job.status}</span>
        </div>
        
        <div className="flex gap-1">
          {job.status === 'running' && (
            <button
              onClick={onCancel}
              className="p-1 hover:bg-gray-700 rounded transition-colors"
              title="Cancel"
            >
              <XCircle className="w-4 h-4 text-gray-400" />
            </button>
          )}
          {(job.status === 'completed' || job.status === 'failed' || job.status === 'cancelled') && (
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

      {/* Prompt */}
      {job.parameters.prompt && (
        <p className="text-sm text-gray-300 mb-2 line-clamp-2">
          {job.parameters.prompt}
        </p>
      )}

      {/* Progress */}
      {job.status === 'running' && (
        <div className="mb-2">
          <div className="w-full bg-gray-700 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-primary-500 h-full transition-all duration-300"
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
        <div className="flex items-center justify-between text-xs">
          <span className="text-gray-400">
            {job.result.format.toUpperCase()} • {(job.result.file_size / 1024).toFixed(1)} KB
          </span>
          <button className="flex items-center gap-1 text-primary-400 hover:text-primary-300">
            <Download className="w-3 h-3" />
            Download
          </button>
        </div>
      )}

      {/* Error */}
      {job.status === 'failed' && job.error && (
        <p className="text-xs text-red-400">{job.error}</p>
      )}

      {/* Metadata */}
      <div className="mt-2 pt-2 border-t border-gray-700 text-xs text-gray-500">
        Engine: {job.parameters.engine} • Created: {new Date(job.created_at).toLocaleTimeString()}
      </div>
    </div>
  );
}
