import { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { AthleteSummary } from './components/AthleteSummary';
import { ChatInterface } from './components/ChatInterface';
import SettingsModal from './components/SettingsModal';
import { LoginForm } from './components/LoginForm';
import { useAuth } from './context/AuthContext';
import { fetchAthleteProfile, fetchAthleteDigest } from './services/api';
import type { AthleteProfile, DigestResponse } from './services/api';

export function App() {
  const { isAuthenticated, isLoading: authLoading } = useAuth();
  const [activeTab, setActiveTab] = useState<'dashboard' | 'chat'>('dashboard');
  const [profile, setProfile] = useState<AthleteProfile | null>(null);
  const [digest, setDigest] = useState<DigestResponse | null>(null);
  const [timeframe, setTimeframe] = useState<number>(7);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isSettingsOpen, setIsSettingsOpen] = useState<boolean>(false);

  const loadData = async (days: number) => {
    setIsLoading(true);
    try {
      const [profData, digestData] = await Promise.all([
        fetchAthleteProfile(),
        fetchAthleteDigest(days),
      ]);
      setProfile(profData);
      setDigest(digestData);
    } catch (err) {
      console.error('Failed to load dashboard data', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (!isAuthenticated) {
      setProfile(null);
      setDigest(null);
      return;
    }
    loadData(timeframe);
  }, [timeframe, isAuthenticated]);

  if (authLoading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-400 text-sm">
        Loading…
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginForm />;
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar
        profile={profile}
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onOpenSettings={() => setIsSettingsOpen(true)}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto p-6">
        {activeTab === 'dashboard' ? (
          <AthleteSummary
            profile={profile}
            digest={digest}
            timeframe={timeframe}
            setTimeframe={setTimeframe}
            isLoading={isLoading}
            onRefresh={() => loadData(timeframe)}
          />
        ) : (
          <ChatInterface />
        )}
      </main>

      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        profile={profile}
        onSaveSuccess={() => loadData(timeframe)}
      />
    </div>
  );
}

export default App;
