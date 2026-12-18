import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { apiClient, profileApi, AthleteProfile } from '../services/api';

interface User {
  id: number;
  email: string;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  profile: AthleteProfile | null;
  loading: boolean;
  login: (token: string, user: User) => void;
  logout: () => void;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('aerosync_token'));
  const [profile, setProfile] = useState<AthleteProfile | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const logout = () => {
    localStorage.removeItem('aerosync_token');
    setUser(null);
    setToken(null);
    setProfile(null);
  };

  const login = (newToken: string, newUser: User) => {
    localStorage.setItem('aerosync_token', newToken);
    setToken(newToken);
    setUser(newUser);
  };

  const refreshProfile = async () => {
    try {
      const data = await profileApi.getProfile();
      setProfile(data);
    } catch (err) {
      console.error('Failed to fetch athlete profile', err);
    }
  };

  useEffect(() => {
    const handleUnauthorized = () => {
      logout();
    };

    window.addEventListener('aerosync:unauthorized', handleUnauthorized);
    return () => window.removeEventListener('aerosync:unauthorized', handleUnauthorized);
  }, []);

  useEffect(() => {
    const initAuth = async () => {
      if (token) {
        try {
          const res = await apiClient.get<User>('/api/auth/me');
          setUser(res.data);
          await refreshProfile();
        } catch (err) {
          // Failure handled via interceptor or calling component
        }
      }
      setLoading(false);
    };

    initAuth();
  }, [token]);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        profile,
        loading,
        login,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
