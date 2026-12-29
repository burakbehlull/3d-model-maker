// Job types
export type JobStatus = 
  | 'queued' 
  | 'preprocessing' 
  | 'generating_mesh' 
  | 'texturing' 
  | 'exporting' 
  | 'completed' 
  | 'failed' 
  | 'cancelled';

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

// View modes for 3D preview
export type ViewMode = 'pbr' | 'wireframe' | 'matcap';

// Export formats
export type ExportFormat = 'glb' | 'stl' | 'obj' | 'ply' | '3mf';

// AI Model & Analysis types
export type AIProviderType = 'ollama' | 'gemini' | 'openai' | 'claude';

export interface AIProviderConfig {
  provider: AIProviderType;
  model: string;
  api_key?: string;
  base_url?: string;
  tripo_api_key?: string;
  meshy_api_key?: string;
}

export interface AIConfigResponse {
  provider: AIProviderType;
  model: string;
  base_url?: string;
  has_api_key: boolean;
  api_key_masked?: string;
  has_tripo_key: boolean;
  tripo_api_key_masked?: string;
  has_meshy_key: boolean;
  meshy_api_key_masked?: string;
}

export interface ConnectionTestResult {
  connected: boolean;
  provider: AIProviderType;
  model: string;
  supports_vision: boolean;
  vision_verified: boolean;
  latency_ms?: number;
  message: string;
  details?: string;
}

export interface MaterialSpec {
  name: string;
  surface_type: string;
  estimated_roughness: number;
  estimated_metallic: number;
  notes?: string;
}

export interface ImageAnalysisResult {
  object_category: string;
  summary: string;
  symmetry: string;
  materials: MaterialSpec[];
  surface_patterns: string[];
  quality_warnings: string[];
  recommended_3d_settings: Record<string, any>;
  provider: string;
  model: string;
  raw_response?: string;
}

export interface MeshStats {
  vertices: number;
  faces: number;
  is_watertight: boolean;
  has_uvs: boolean;
  has_vertex_colors: boolean;
  has_materials: boolean;
  bounding_box: number[];
  file_format: string;
}

export interface ModelAnalysisResult {
  mesh_stats: MeshStats;
  ai_review?: ImageAnalysisResult;
  improvement_tips: string[];
}

// Upload types
export interface ImageUpload {
  file: File;
  preview: string;
  id: string;
}

// Job creation params for image-to-3D
export interface ImageTo3DParams {
  images: File[];
  engine?: string; // 3D generation engine (default: 'mock')
  hardware_profile?: HardwareProfile;
  texture_resolution?: number;
  with_background_removal?: boolean;
  quality_preset?: 'fast' | 'balanced' | 'quality';
}
