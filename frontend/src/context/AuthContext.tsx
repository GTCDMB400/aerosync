import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from 'react';

interface AuthUser {
  id?: number;
  email?: string;
  firstname?: string;
  lastname?: string;
  username?: string;
  [key: string]: any;
}

interface AuthContextType {
  token: string | null;
  user: AuthUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (token: string, user?: AuthUser) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() =>
    localStorage.getItem('aerosync_token')
  );

  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const storedToken = localStorage.getItem('aerosync_token');

    if (storedToken) {
      setToken(storedToken);

      try {
        const storedUser = localStorage.getItem('aerosync_user');

        if (storedUser) {
          setUser(JSON.parse(storedUser));
        }
      } catch {
        localStorage.removeItem('aerosync_user');
      }
    }

    setIsLoading(false);
  }, []);

  useEffect(() => {
    const onUnauthorized = () => {
      setToken(null);
      setUser(null);
    };
    window.addEventListener('aerosync:unauthorized', onUnauthorized);
    return () =>
      window.removeEventListener('aerosync:unauthorized', onUnauthorized);
  }, []);

  const login = (newToken: string, newUser?: AuthUser) => {
    localStorage.setItem('aerosync_token', newToken);
    setToken(newToken);

    if (newUser) {
      localStorage.setItem('aerosync_user', JSON.stringify(newUser));
      setUser(newUser);
    }
  };

  const logout = () => {
    localStorage.removeItem('aerosync_token');
    localStorage.removeItem('aerosync_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        user,
        isAuthenticated: !!token,
        isLoading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider');
  }

  return context;
}
