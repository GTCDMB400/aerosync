import React from 'react';
import { Bike, Waves, Flame, Clock, Navigation, Sparkles, RefreshCw } from 'lucide-react';
import type { AthleteProfile, DigestResponse } from '../services/api';

interface SportBreakdown {
  count: number;
  distance_km: number;
  moving_time_hours: number;
  avg_watts: number | null;
  peak_watts: number | null;
}

interface AthleteSummaryProps {
  profile: AthleteProfile | null;
  digest: DigestResponse | null;
  timeframe: number;
  setTimeframe: (days: number) => void;
  isLoading: boolean;
  onRefresh: () => void;
}

export const AthleteSummary: React.FC<AthleteSummaryProps> = ({
  profile,
  digest,
  timeframe,
  setTimeframe,
  isLoading,
  onRefresh,
}) => {
  const stats = digest?.raw_stats;

  return (
    <div className="space-y-6">
      
      {/* Timeframe Controls */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-900/60 p-4 rounded-2xl border border-slate-800">
        <div>
          <h2 className="text-lg font-semibold text-white">Training Overview</h2>
          <p className="text-sm text-slate-400">Aggregated physiological & performance telemetry</p>
        </div>
        
        <div className="flex items-center space-x-3">
          <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800">
            {[7, 14, 30].map((days) => (
              <button
                key={days}
                onClick={() => setTimeframe(days)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  timeframe === days
                    ? 'bg-slate-800 text-orange-400 border border-orange-500/30'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {days} Days
              </button>
            ))}
          </div>
          <button
            onClick={onRefresh}
            disabled={isLoading}
            className="p-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors disabled:opacity-50"
            title="Refresh Data"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin text-orange-400' : ''}`} />
          </button>
        </div>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Total Volume</span>
            <Clock className="w-5 h-5 text-orange-500" />
          </div>
          <div className="text-2xl font-bold text-white">
            {stats ? `${stats.total_moving_time_hours.toFixed(1)} hrs` : '---'}
          </div>
          <span className="text-xs text-slate-500">Moving duration</span>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Distance</span>
            <Navigation className="w-5 h-5 text-amber-500" />
          </div>
          <div className="text-2xl font-bold text-white">
            {stats ? `${stats.total_distance_km.toFixed(1)} km` : '---'}
          </div>
          <span className="text-xs text-slate-500">Total ground covered</span>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Threshold Power</span>
            <Flame className="w-5 h-5 text-red-500" />
          </div>
          <div className="text-2xl font-bold text-white">
            {profile ? `${profile.ftp} W` : '---'}
          </div>
          <span className="text-xs text-slate-500">Functional Threshold Power</span>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-2xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">W/kg Metric</span>
            <Sparkles className="w-5 h-5 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white">
            {profile && profile.weight_kg ? `${(profile.ftp / profile.weight_kg).toFixed(2)} W/kg` : '---'}
          </div>
          <span className="text-xs text-slate-500">Power-to-weight ratio</span>
        </div>
      </div>

      {/* Sport Breakdown Grid */}
      {stats?.sport_breakdown && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Object.entries(stats.sport_breakdown as Record<string, SportBreakdown>).map(([sport, data]) => {
            const isCycling = sport.toLowerCase().includes('ride') || sport.toLowerCase().includes('cycling');
            const Icon = isCycling ? Bike : Waves;

            return (
              <div key={sport} className="bg-slate-900/60 border border-slate-800/80 p-5 rounded-2xl space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="p-2.5 bg-slate-800 rounded-xl text-orange-400">
                      <Icon className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-white capitalize">{sport}</h3>
                      <p className="text-xs text-slate-400">{data.count} Sessions</p>
                    </div>
                  </div>
                  <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-slate-800 text-slate-300">
                    {data.distance_km.toFixed(1)} km
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-800/50 text-center">
                  <div>
                    <p className="text-xs text-slate-500">Duration</p>
                    <p className="text-sm font-semibold text-slate-200">{data.moving_time_hours.toFixed(1)}h</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Avg Power</p>
                    <p className="text-sm font-semibold text-slate-200">{data.avg_watts ? `${Math.round(data.avg_watts)}W` : 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Peak Power</p>
                    <p className="text-sm font-semibold text-slate-200">{data.peak_watts ? `${Math.round(data.peak_watts)}W` : 'N/A'}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* AI Digest Box */}
      <div className="bg-slate-900/90 border border-orange-500/30 p-6 rounded-2xl relative overflow-hidden shadow-xl shadow-orange-950/10">
        <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-orange-500 via-amber-500 to-orange-600" />
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-orange-500/10 border border-orange-500/20 rounded-xl text-orange-400">
            <Sparkles className="w-5 h-5" />
          </div>
          <h3 className="text-lg font-semibold text-white">AI Training Digest</h3>
        </div>

        {isLoading ? (
          <div className="space-y-3 py-4 animate-pulse">
            <div className="h-4 bg-slate-800 rounded w-3/4"></div>
            <div className="h-4 bg-slate-800 rounded w-5/6"></div>
            <div className="h-4 bg-slate-800 rounded w-2/3"></div>
          </div>
        ) : digest?.digest ? (
          <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-line bg-slate-950/50 p-4 rounded-xl border border-slate-800">
            {digest.digest}
          </div>
        ) : (
          <p className="text-slate-500 text-sm italic">No digest generated yet. Click refresh to query training telemetry.</p>
        )}
      </div>

    </div>
  );
};
