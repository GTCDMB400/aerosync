import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('aerosync_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('aerosync_token');
      window.dispatchEvent(new Event('aerosync:unauthorized'));
    }
    return Promise.reject(error);
  }
);

export interface AthleteProfile {
  display_name?: string | null;
  dob?: string | null;
  height?: number | null;
  weight?: number | null;
  primary_sport?: string | null;
  secondary_sports?: string | null;
  ftp?: number | null;
  max_hr?: number | null;
  resting_hr?: number | null;
  training_level?: string | null;
  training_goals?: string | null;
  competition_goals?: string | null;
  units?: string | null;
  timezone?: string | null;
}

export interface Activity {
  id: number;
  strava_activity_id: number;
  name: string;
  type: string;
  start_date: string;
  distance: number;
  moving_time: number;
  total_elevation_gain: number;
  average_speed: number;
  average_heartrate?: number;
  average_watts?: number;
}

export const profileApi = {
  getProfile: async (): Promise<AthleteProfile> => {
    const res = await apiClient.get<AthleteProfile>('/api/athlete/profile');
    return res.data;
  },
  updateProfile: async (data: Partial<AthleteProfile>): Promise<AthleteProfile> => {
    const res = await apiClient.patch<AthleteProfile>('/api/athlete/profile', data);
    return res.data;
  },
};

export const activityApi = {
  getActivities: async (): Promise<Activity[]> => {
    const res = await apiClient.get<Activity[]>('/api/v1/activities');
    return res.data;
  },
};

export const queryApi = {
  sendQuery: async (question: string, sessionId: string) => {
    const res = await apiClient.post('/api/v1/query', {
      question,
      session_id: sessionId,
    });
    return res.data;
  },
};
