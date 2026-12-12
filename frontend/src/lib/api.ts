import axios from 'axios';
import type { Job, JobParameters, HardwareInfo, ProfileSettings } from '@/types';

// Auto-detect API base URL
const getApiBaseUrl = () => {
  // Check if running in Tauri
  // @ts-ignore
  if (window.__TAURI__) {
    return 'http://localhost:8000';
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

  cancel: async (id: string): Promise<void> => {
    await api.post(`/api/v1/jobs/${id}/cancel`);
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/jobs/${id}`);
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

export default api;
