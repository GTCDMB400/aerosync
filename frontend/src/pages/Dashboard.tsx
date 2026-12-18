import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';

interface AnalyticsSummary {
  activity_count: number;
  total_distance_km: number;
  total_training_hours: number;
  sport_breakdown: Record<string, number>;
  power_activities: number;
  heart_rate_activities: number;
}

interface Activity {
  id: number;
  name: string;
  type: string;
  distance_km: number;
  moving_time_min: number;
  elevation_gain_m: number;
  avg_watts: number | null;
  avg_hr: number | null;
  start_date: string;
}

export const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [activities, setActivities] = useState<Activity[]>([]);
  const [stravaConnected, setStravaConnected] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedSport, setSelectedSport] = useState<string>('');

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const [summaryData, activitiesData, stravaStatus] = await Promise.all([
        api.getAnalyticsSummary(),
        api.getActivities(50, selectedSport || undefined),
        api.getStravaStatus(),
      ]);
      setSummary(summaryData);
      setActivities(activitiesData);
      setStravaConnected(stravaStatus.connected);
    } catch (err: any) {
      setError(err.message || 'Failed to sync dashboard metrics');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, [selectedSport]);

  const handleStravaSync = async () => {
    try {
      await api.syncStrava();
      await loadDashboardData();
    } catch (err: any) {
      alert(err.message || 'Strava sync failed');
    }
  };

  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-cyan-500 border-t-transparent"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 p-6 bg-slate-950 text-slate-100 min-h-screen">
      {/* User Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Athlete Performance Hub</h1>
          <p className="text-sm text-slate-400">Welcome back, {user?.display_name || user?.email}</p>
        </div>
        <div className="flex items-center space-x-3">
          <span className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold ${
            stravaConnected ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
          }`}>
            {stravaConnected ? 'Strava Connected' : 'Strava Disconnected'}
          </span>
          {stravaConnected && (
            <button
              onClick={handleStravaSync}
              className="rounded-lg bg-slate-800 px-3 py-1 text-xs font-medium hover:bg-slate-700 transition"
            >
              Sync Activities
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="rounded-lg bg-rose-500/10 border border-rose-500/20 p-4 text-sm text-rose-400">
          {error}
        </div>
      )}

      {/* Real Summary Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <p className="text-xs text-slate-400">Total Volume</p>
          <p className="mt-1 text-2xl font-bold">{summary?.total_training_hours ?? 0} hrs</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <p className="text-xs text-slate-400">Total Distance</p>
          <p className="mt-1 text-2xl font-bold">{summary?.total_distance_km ?? 0} km</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <p className="text-xs text-slate-400">Recorded Activities</p>
          <p className="mt-1 text-2xl font-bold">{summary?.activity_count ?? 0}</p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <p className="text-xs text-slate-400">Power Sessions</p>
          <p className="mt-1 text-2xl font-bold">{summary?.power_activities ?? 0}</p>
        </div>
      </div>

      {/* Activity Log Table */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
        <div className="flex items-center justify-between pb-4">
          <h2 className="text-lg font-semibold">Activity Feed</h2>
          <select
            value={selectedSport}
            onChange={(e) => setSelectedSport(e.target.value)}
            className="rounded-lg bg-slate-800 border border-slate-700 px-3 py-1 text-xs text-slate-200 focus:outline-none"
          >
            <option value="">All Sports</option>
            <option value="Ride">Ride</option>
            <option value="VirtualRide">Virtual Ride</option>
            <option value="Run">Run</option>
            <option value="Swim">Swim</option>
          </select>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-300">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-500">
              <tr>
                <th className="py-2">Date</th>
                <th className="py-2">Name</th>
                <th className="py-2">Type</th>
                <th className="py-2">Distance</th>
                <th className="py-2">Duration</th>
                <th className="py-2">Avg Power</th>
                <th className="py-2">Avg HR</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {activities.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-6 text-center text-slate-500">
                    No recorded activities found.
                  </td>
                </tr>
              ) : (
                activities.map((act) => (
                  <tr key={act.id} className="hover:bg-slate-800/30">
                    <td className="py-3 text-xs">{act.start_date}</td>
                    <td className="py-3 font-medium text-slate-100">{act.name}</td>
                    <td className="py-3 text-xs text-slate-400">{act.type}</td>
                    <td className="py-3">{act.distance_km} km</td>
                    <td className="py-3">{act.moving_time_min} min</td>
                    <td className="py-3">{act.avg_watts ? `${act.avg_watts} W` : '-'}</td>
                    <td className="py-3">{act.avg_hr ? `${act.avg_hr} bpm` : '-'}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
