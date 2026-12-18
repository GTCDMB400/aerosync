import React, { useEffect, useState } from 'react';
import AthleteCard from '../components/AthleteCard';
import TrainingSummary from '../components/TrainingSummary';
import DigestCard from '../components/DigestCard';
import ChatBox from '../components/ChatBox';
import SettingsModal from '../components/SettingsModal';
import { fetchAthleteProfile, fetchAthleteDigest } from '../services/api';
import { Flame, ShieldCheck, Settings } from 'lucide-react';

export default function Dashboard() {
  const [profile, setProfile] = useState(null);
  const [digestData, setDigestData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [p, d] = await Promise.all([fetchAthleteProfile(), fetchAthleteDigest(30)]);
      setProfile(p);
      setDigestData(d);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans antialiased">
      <header className="border-b border-slate-800/84 bg-slate-900/50 backdrop-blur-md sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-orange-600 to-amber-500 flex items-center justify-center text-white shadow-lg shadow-orange-500/20 font-extrabold text-xl">
              <Flame className="w-5 h-5 fill-white" />
            </div>
            <div>
              <h1 className="text-xl font-black tracking-wider text-white">
                AeroSync <span className="text-orange-500">AI</span>
              </h1>
              <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">
                Endurance Performance Intelligence
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <span className="hidden sm:flex items-center space-x-1.5 text-xs text-slate-400 bg-slate-900 px-3 py-1.5 rounded-full border border-slate-800">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              <span>Engine Active</span>
            </span>

            <button
              onClick={() => setIsSettingsOpen(true)}
              className="flex items-center space-x-1.5 text-xs font-semibold bg-slate-800/84 hover:bg-slate-700/84 text-white px-3 py-1.5 rounded-xl border border-slate-700/80 transition shadow-sm"
            >
              <Settings className="w-4 h-4 text-orange-400" />
              <span>Settings</span>
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-1 space-y-8">
            <AthleteCard profile={profile} loading={loading} />
            <TrainingSummary stats={digestData?.raw_stats} loading={loading} />
          </div>
          <div className="lg:col-span-2 space-y-8">
            <DigestCard digest={digestData?.digest} loading={loading} />
            <ChatBox />
          </div>
        </div>
      </main>

      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        profile={profile}
        onSaveSuccess={loadData}
      />
    </div>
  );
}
