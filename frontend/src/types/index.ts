// Job types
export type JobStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface JobParameters {
  engine: string;
  output_format: string;
  prompt?: string;
  negative_prompt?: string;
  guidance_scale?: number;
  num_inference_steps?: number;
  input_file?: string;
  reference_image?: string;
  resolution?: number;
  with_texture?: boolean;
  extra_params?: Record<string, any>;
}

export interface JobResult {
  output_file: string;
  format: string;
  file_size: number;
  generation_time: number;
  metadata?: Record<string, any>;
}

export interface Job {
  id: string;
  status: JobStatus;
  parameters: JobParameters;
  result?: JobResult;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  progress: number;
  message?: string;
  error?: string;
}

// Hardware types
export type HardwareProfile = 'low_vram' | 'balanced' | 'high_detail';

export interface GPUInfo {
  name: string;
  memory_total: number;
  memory_used: number;
  memory_free: number;
  uuid?: string;
  driver_version?: string;
}

export interface HardwareInfo {
  cpu_count: number;
  cpu_freq_max: number;
  total_memory: number;
  available_memory: number;
  gpus: GPUInfo[];
  recommended_profile: HardwareProfile;
  can_use_gpu: boolean;
}

export interface ProfileSettings {
  profile: HardwareProfile;
  max_resolution: number;
  max_concurrent_jobs: number;
  use_gpu: boolean;
  batch_size: number;
  texture_quality: string;
}

// Engine types
export interface EngineCapabilities {
  supported_formats: string[];
  max_resolution: number;
  supports_texture: boolean;
  supports_prompt: boolean;
  supports_image_input: boolean;
  gpu_required: boolean;
}

export interface EngineInfo {
  name: string;
  display_name: string;
  capabilities: EngineCapabilities;
}
