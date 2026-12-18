import React from 'react';
import { User, Zap, Weight, ArrowUpRight } from 'lucide-react';

export default function AthleteCard({ profile }) {
  if (!profile) return null;
  const wKg = (profile.ftp / profile.weight_kg).toFixed(2);

  return (
    <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-slate-950 border border-slate-800 rounded-xl p-6 shadow-xl">
      <div className="flex items-center justify-between pb-4 border-b border-slate-800">
        <div className="flex items-center space-x-3">
          <div className="w-12 h-12 rounded-full bg-orange-500/10 border border-orange-500/30 flex items-center justify-center text-orange-500">
            <User className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">{profile.name}</h2>
            <p className="text-xs text-slate-400 capitalize">{profile.preferred_sports || 'Endurance Athlete'}</p>
          </div>
        </div>
        <span className="px-3 py-1 bg-orange-500/10 border border-orange-500/30 text-orange-400 text-xs font-semibold rounded-full flex items-center space-x-1">
          <span>PRO ATHLETE</span>
          <ArrowUpRight className="w-3 h-3" />
        </span>
      </div>

      <div className="grid grid-cols-3 gap-4 mt-4">
        <div className="bg-slate-950/50 p-3 rounded-lg border border-slate-800/60">
          <div className="flex items-center space-x-1 text-slate-400 text-xs mb-1">
            <Zap className="w-3.5 h-3.5 text-orange-500" />
            <span>Threshold FTP</span>
          </div>
          <span className="text-lg font-bold text-white">{profile.ftp} W</span>
        </div>

        <div className="bg-slate-950/50 p-3 rounded-lg border border-slate-800/60">
          <div className="flex items-center space-x-1 text-slate-400 text-xs mb-1">
            <Weight className="w-3.5 h-3.5 text-blue-500" />
            <span>Weight</span>
          </div>
          <span className="text-lg font-bold text-white">{profile.weight_kg} kg</span>
        </div>

        <div className="bg-slate-950/50 p-3 rounded-lg border border-slate-800/60">
          <div className="flex items-center space-x-1 text-slate-400 text-xs mb-1">
            <Zap className="w-3.5 h-3.5 text-emerald-500" />
            <span>Power / Weight</span>
          </div>
          <span className="text-lg font-bold text-emerald-400">{wKg} W/kg</span>
        </div>
      </div>
    </div>
  );
}
