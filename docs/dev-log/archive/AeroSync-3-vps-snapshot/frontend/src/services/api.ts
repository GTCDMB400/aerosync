import axios from 'axios';

export interface AthleteProfile {
  id?: number;
  name: string;
  ftp: number;
  weight_kg: number;
  height_cm?: number;
  preferred_sports?: string;
  max_hr?: number;
  resting_hr?: number;
  created_at?: string;
  updated_at?: string;
}

export interface SportBreakdown {
  count: number;
  distance_km: number;
  moving_time_hours: number;
  avg_watts?: number | null;
  peak_watts?: number | null;
}

export interface DigestStats {
  timeframe_days: number;
  total_activities: number;
  total_distance_km: number;
  total_moving_time_hours: number;
  sport_breakdown: Record<string, SportBreakdown>;
}

export interface DigestResponse {
  timeframe_days: number;
  digest: string;
  raw_stats: DigestStats;
}

export interface QueryResponse {
  query: string;
  response: string;
}

const BASE_URL = typeof window !== 'undefined' && window.location.protocol === 'https:' 
  ? '/api' 
  : 'http://45.76.150.49:8000';

export const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchAthleteProfile = async (): Promise<AthleteProfile> => {
  const res = await api.get('/athlete/profile');
  return res.data;
};

export const updateAthleteProfile = async (profileData: AthleteProfile): Promise<{ status: string; profile: AthleteProfile }> => {
  const res = await api.post('/athlete/profile', profileData);
  return res.data;
};

export const fetchAthleteDigest = async (days = 30): Promise<DigestResponse> => {
  const res = await api.get(`/athlete/digest?days=${days}`);
  return res.data;
};

export const sendChatMessage = async (message: string): Promise<QueryResponse> => {
  const res = await api.post('/query', { query: message });
  return res.data;
};
