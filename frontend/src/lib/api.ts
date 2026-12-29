import axios from 'axios';
import type {
  Job,
  JobParameters,
  HardwareInfo,
  ProfileSettings,
  ImageTo3DParams,
  ExportFormat,
  AIProviderConfig,
  AIConfigResponse,
  ConnectionTestResult,
  ImageAnalysisResult,
  ModelAnalysisResult,
} from '@/types';

// Auto-detect API base URL
const getApiBaseUrl = () => {
  // Check if running in Tauri v1/v2 or Tauri dev server (port 1420)
  // @ts-ignore
  if (window.__TAURI__ || window.__TAURI_INTERNALS__ || window.location.port === '1420' || window.location.protocol === 'tauri:') {
    return 'http://127.0.0.1:8000';
  }
  
  // In web mode, use relative path (proxied by Vite)
  return '';
};

const api = axios.create({
  baseURL: getApiBaseUrl(),
  headers: {
    'Content-Type': 'application/json',
  },
});

// Jobs API
export const jobsApi = {
  list: async (): Promise<Job[]> => {
    const response = await api.get('/api/v1/jobs');
    return response.data;
  },

  get: async (id: string): Promise<Job> => {
    const response = await api.get(`/api/v1/jobs/${id}`);
    return response.data;
  },

  create: async (parameters: JobParameters): Promise<Job> => {
    const response = await api.post('/api/v1/jobs', parameters);
    return response.data;
  },

  createFromImages: async (params: ImageTo3DParams): Promise<Job> => {
    const formData = new FormData();
    
    // Add images
    params.images.forEach((image, index) => {
      formData.append('images', image);
    });
    
    // Add engine (required by backend)
    formData.append('engine', params.engine || 'mock');
    
    // Add parameters
    if (params.hardware_profile) {
      formData.append('hardware_profile', params.hardware_profile);
    }
    if (params.texture_resolution) {
      formData.append('texture_resolution', params.texture_resolution.toString());
    }
    if (params.with_background_removal !== undefined) {
      formData.append('with_background_removal', params.with_background_removal.toString());
    }
    if (params.quality_preset) {
      formData.append('quality_preset', params.quality_preset);
    }
    if ((params as any).ai_analysis) {
      formData.append('ai_analysis', JSON.stringify((params as any).ai_analysis));
    }
    
    const response = await api.post('/api/v1/jobs/image-to-3d', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  cancel: async (id: string): Promise<void> => {
    await api.post(`/api/v1/jobs/${id}/cancel`);
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/jobs/${id}`);
  },

  export: async (id: string, format: ExportFormat): Promise<Blob> => {
    const response = await api.get(`/api/v1/jobs/${id}/export`, {
      params: { format },
      responseType: 'blob',
    });
    return response.data;
  },

  downloadExport: async (id: string, format: ExportFormat, filename?: string): Promise<void> => {
    const blob = await jobsApi.export(id, format);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename || `model_${id}.${format}`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  },
};

// Hardware API
export const hardwareApi = {
  getInfo: async (): Promise<HardwareInfo> => {
    const response = await api.get('/api/v1/hardware/info');
    return response.data;
  },

  getProfile: async (): Promise<ProfileSettings> => {
    const response = await api.get('/api/v1/hardware/profile');
    return response.data;
  },
};

// Engines API
export const enginesApi = {
  list: async () => {
    const response = await api.get('/api/v1/engines');
    return response.data;
  },

  get: async (name: string) => {
    const response = await api.get(`/api/v1/engines/${name}`);
    return response.data;
  },
};

// AI Analyzer & Model Management API
export const aiApi = {
  getConfig: async (): Promise<AIConfigResponse> => {
    const response = await api.get('/api/v1/ai/config');
    return response.data;
  },

  saveConfig: async (config: AIProviderConfig): Promise<AIConfigResponse> => {
    const response = await api.post('/api/v1/ai/config', config);
    return response.data;
  },

  listOllamaModels: async (baseUrl?: string): Promise<{ connected: boolean; models: string[]; error?: string }> => {
    const response = await api.get('/api/v1/ai/ollama-models', {
      params: baseUrl ? { base_url: baseUrl } : undefined,
    });
    return response.data;
  },

  testConnection: async (payload: {
    provider: string;
    model: string;
    api_key?: string;
    base_url?: string;
    use_saved_key?: boolean;
  }): Promise<ConnectionTestResult> => {
    const response = await api.post('/api/v1/ai/test-connection', payload);
    return response.data;
  },

  analyzeImage: async (image: File): Promise<ImageAnalysisResult> => {
    const formData = new FormData();
    formData.append('image', image);
    const response = await api.post('/api/v1/ai/analyze-image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  analyzeModel: async (model: File, previewImage?: File): Promise<ModelAnalysisResult> => {
    const formData = new FormData();
    formData.append('model', model);
    if (previewImage) {
      formData.append('preview_image', previewImage);
    }
    const response = await api.post('/api/v1/ai/analyze-model', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },
};

export default api;
