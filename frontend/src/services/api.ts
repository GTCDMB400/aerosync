const API_BASE_URL = import.meta.env.VITE_API_URL || '';

export interface AthleteProfile {
  id?: number;
  email?: string;
  firstname?: string;
  lastname?: string;
  username?: string;
  profile?: string;
  city?: string;
  state?: string;
  country?: string;
  sex?: string;
  weight?: number;
  [key: string]: any;
}

export interface DigestData {
  count: number;
  distance_km: number;
  moving_time_hours: number;
  avg_watts?: number | null;
  peak_watts?: number | null;
  [key: string]: any;
}

export interface DigestResponse {
  [key: string]: any;
  data?: DigestData;
  summary?: string;
}

export const getAuthToken = (): string | null =>
  localStorage.getItem('aerosync_token');

export const fetchWithAuth = async (
  endpoint: string,
  options: RequestInit = {}
): Promise<any> => {
  const token = getAuthToken();

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string>) || {}),
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    localStorage.removeItem('aerosync_token');
    window.location.href = '/login';
    throw new Error('Unauthorized');
  }

  if (!response.ok) {
    const errorData = await response
      .json()
      .catch(() => ({ detail: 'Request failed' }));

    throw new Error(
      errorData.detail || 'An unexpected error occurred'
    );
  }

  return response.json();
};

export const fetchAthleteProfile = async (): Promise<AthleteProfile> => {
  return fetchWithAuth('/athlete/profile');
};

export const fetchAthleteDigest = async (
  days = 7
): Promise<DigestResponse> => {
  return fetchWithAuth(`/athlete/digest?days=${days}`);
};

export const sendChatMessage = async (
  message: string,
  session_id = 'default'
): Promise<any> => {
  return fetchWithAuth('/query', {
    method: 'POST',
    body: JSON.stringify({
      query: message,
      session_id,
    }),
  });
};

export const updateAthleteProfile = async (
  profile: Partial<AthleteProfile>
): Promise<AthleteProfile> => {
  return fetchWithAuth('/athlete/profile', {
    method: 'POST',
    body: JSON.stringify(profile),
  });
};

export const api = {
  login: async (formData: FormData) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const err = await response
        .json()
        .catch(() => ({ detail: 'Login failed' }));

      throw new Error(err.detail || 'Invalid email or password');
    }

    return response.json();
  },

  register: (email: string, password: string) =>
    fetchWithAuth('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  getProfile: fetchAthleteProfile,

  getAnalyticsSummary: () =>
    fetchWithAuth('/api/analytics/summary'),

  getActivities: (limit = 50, sport?: string) => {
    const query = new URLSearchParams({
      limit: limit.toString(),
    });

    if (sport) {
      query.append('sport', sport);
    }

    return fetchWithAuth(`/api/activities/?${query.toString()}`);
  },

  getStravaStatus: () =>
    fetchWithAuth('/api/strava/status'),

  getStravaConnectUrl: () =>
    fetchWithAuth('/api/strava/connect'),

  syncStrava: () =>
    fetchWithAuth('/api/strava/sync', {
      method: 'POST',
    }),

  queryAI: sendChatMessage,

  fetchAthleteProfile,
  fetchAthleteDigest,
  sendChatMessage,
  updateAthleteProfile,
};
