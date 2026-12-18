import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Activity, Clock, Navigation } from 'lucide-react';

const COLORS = ['#f97316', '#06b6d4', '#10b981', '#8b5cf6', '#64748b'];

export default function TrainingSummary({ stats, profile }) {
  if (!stats) return null;

  const sportData = Object.entries(stats.sport_breakdown || {}).map(([sport, data]) => ({
    name: sport,
    value: data.moving_time_hours,
    distance: data.distance_km,
  }));

  const userFtp = profile?.ftp || 0;
  // Calculate peak power from breakdown if available
  const cyclingStats = stats.sport_breakdown?.virtual_ride || stats.sport_breakdown?.ride || {};
  const peakRecorded = cyclingStats.peak_watts ? Math.round(cyclingStats.peak_watts) : 0;
  const powerGap = userFtp && peakRecorded ? Math.max(0, userFtp - peakRecorded) : 0;

  return (
    <div className="space-y-6">
      {/* Top Volume Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs font-semibold uppercase mb-2">
            <span>Total Duration</span>
            <Clock className="w-4 h-4 text-orange-500" />
          </div>
          <div className="text-3xl font-extrabold text-white">{stats.total_moving_time_hours} hrs</div>
          <p className="text-xs text-slate-400 mt-1">Aggregated across past {stats.timeframe_days} days</p>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs font-semibold uppercase mb-2">
            <span>Total Distance</span>
            <Navigation className="w-4 h-4 text-cyan-500" />
          </div>
          <div className="text-3xl font-extrabold text-white">{stats.total_distance_km} km</div>
          <p className="text-xs text-slate-400 mt-1">Total ground covered</p>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs font-semibold uppercase mb-2">
            <span>FTP Power Gap</span>
            <Activity className="w-4 h-4 text-emerald-500" />
          </div>
          <div className="flex items-baseline space-x-2">
            <span className="text-3xl font-extrabold text-white">{peakRecorded > 0 ? `${peakRecorded} W` : 'N/A'}</span>
            {powerGap > 0 && <span className="text-xs text-red-400 font-semibold">({powerGap}W under FTP)</span>}
          </div>
          <p className="text-xs text-slate-400 mt-1">Target FTP: {userFtp ? `${userFtp} W` : 'Not Set'}</p>
        </div>
      </div>

      {/* Visual Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Sport Time Breakdown */}
        <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4 uppercase tracking-wider">Sport Volume (Hours)</h3>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sportData}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
                <YAxis stroke="#64748b" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
                <Bar dataKey="value" fill="#f97316" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Sport Distribution Donut */}
        <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4 uppercase tracking-wider">Time Distribution</h3>
          <div className="h-48 flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={sportData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={40} outerRadius={70} paddingAngle={5}>
                  {sportData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#fff' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
