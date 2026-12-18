import React from 'react';
import { Activity, Bot, LayoutDashboard, Zap, Settings } from 'lucide-react';
import type { AthleteProfile } from '../services/api';

interface NavbarProps {
  profile: AthleteProfile | null;
  activeTab: 'dashboard' | 'chat';
  setActiveTab: (tab: 'dashboard' | 'chat') => void;
  onOpenSettings: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ profile, activeTab, setActiveTab, onOpenSettings }) => {
  return (
    <header className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950/80 backdrop-blur-md px-6 py-4">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        
        {/* Brand Logo */}
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-tr from-orange-600 to-amber-500 rounded-xl shadow-lg shadow-orange-500/20">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
              AeroSync
            </h1>
            <p className="text-xs text-slate-400">Athletic Performance & Intelligence</p>
          </div>
        </div>

        {/* Tab Switcher */}
        <div className="flex items-center space-x-2 bg-slate-900/90 p-1.5 rounded-xl border border-slate-800">
          <button
            onClick={() => setActiveTab('dashboard')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              activeTab === 'dashboard'
                ? 'bg-orange-600 text-white shadow-md'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            <LayoutDashboard className="w-4 h-4" />
            <span>Dashboard</span>
          </button>
          <button
            onClick={() => setActiveTab('chat')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              activeTab === 'chat'
                ? 'bg-orange-600 text-white shadow-md'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            <Bot className="w-4 h-4" />
            <span>AI Coach</span>
          </button>
        </div>

        {/* Profile Stats Badge & Settings Trigger */}
        <div className="flex items-center space-x-3">
          {profile ? (
            <div className="hidden sm:flex items-center space-x-4 bg-slate-900/80 border border-slate-800 px-4 py-2 rounded-xl text-sm">
              <span className="font-semibold text-slate-200">{profile.name}</span>
              <span className="text-slate-600">|</span>
              <div className="flex items-center space-x-1 text-orange-400 font-medium">
                <Zap className="w-4 h-4" />
                <span>{profile.ftp} W FTP</span>
              </div>
            </div>
          ) : (
            <div className="h-9 w-32 bg-slate-800/50 animate-pulse rounded-xl" />
          )}

          <button
            onClick={onOpenSettings}
            className="p-2 bg-slate-900/80 hover:bg-slate-800 border border-slate-800 rounded-xl text-slate-400 hover:text-white transition"
            title="Profile Settings"
          >
            <Settings className="w-5 h-5" />
          </button>
        </div>

      </div>
    </header>
  );
};
