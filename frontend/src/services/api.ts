/**
 * Thin browser client for root main.py (NOT backend/api/* routers).
 *
 * Contract: GET /health, POST /auth/login, GET|POST /athlete/profile,
 * GET /athlete/digest, POST /query.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || '';

export interface AthleteProfile {
  name: string;
  ftp: number;
  weight_kg: number;
  height_cm: number;
  preferred_sports: string;
}

export interface SportBreakdown {
  count: number;
  distance_km: number;
  moving_time_hours: number;
  avg_watts?: number | null;
  peak_watts?: number | null;
}

export interface DigestRawStats {
  timeframe_days: number;
  total_activities: number;
  total_distance_km: number;
  total_moving_time_hours: number;
  sport_breakdown: Record<string, SportBreakdown>;
}

export interface DigestResponse {
  timeframe_days: number;
  digest: string;
  raw_stats: DigestRawStats;
}

export interface QueryResponse {
  query: string;
  response: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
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
    const current = getAuthToken();
    // Clear when this request's token is still active, or when storage is already
    // empty (cross-tab logout left React state stale). Skip only when a *newer*
    // token replaced the one this request used (late 401 after re-login).
    const requestTokenStillActive = Boolean(token && current === token);
    const storageAlreadyCleared = !current;
    if (requestTokenStillActive || storageAlreadyCleared) {
      if (current) {
        localStorage.removeItem('aerosync_token');
        localStorage.removeItem('aerosync_user');
      }
      window.dispatchEvent(new Event('aerosync:unauthorized'));
    }
    throw new Error('Unauthorized');
  }

  if (!response.ok) {
    const errorData = await response
      .json()
      .catch(() => ({ detail: 'Request failed' }));

    const detail =
      typeof errorData.detail === 'string'
        ? errorData.detail
        : 'An unexpected error occurred';

    throw new Error(detail);
  }

  return response.json();
};

/** Public — no auth. */
export const fetchHealth = async (): Promise<{ status: string }> => {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  return response.json();
};

/** Exchange single-athlete password for a JWT. */
export const loginAthlete = async (password: string): Promise<LoginResponse> => {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password }),
  });

  if (!response.ok) {
    const err = await response
      .json()
      .catch(() => ({ detail: 'Login failed' }));
    throw new Error(
      typeof err.detail === 'string' ? err.detail : 'Login failed'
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
  message: string
): Promise<QueryResponse> => {
  return fetchWithAuth('/query', {
    method: 'POST',
    body: JSON.stringify({ query: message }),
  });
};

export const updateAthleteProfile = async (
  profile: AthleteProfile
): Promise<{ status: string; profile: AthleteProfile }> => {
  return fetchWithAuth('/athlete/profile', {
    method: 'POST',
    body: JSON.stringify(profile),
  });
};

/** Convenience bag matching thin-contract helpers only. */
export const api = {
  loginAthlete,
  fetchHealth,
  getProfile: fetchAthleteProfile,
  fetchAthleteProfile,
  fetchAthleteDigest,
  sendChatMessage,
  updateAthleteProfile,
  /** Alias used by legacy AICoach — returns QueryResponse (`response`, not `answer`). */
  queryAI: sendChatMessage,
};
