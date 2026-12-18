/**
 * Orphaned Day-style dashboard (Strava /analytics routers).
 * Active thin browser entry is App.tsx + services/api.ts against root main.py.
 * This file remains only so older imports do not break; it is not the contract UI.
 */
import React from 'react';

export const Dashboard: React.FC = () => {
  return (
    <div className="p-6 text-slate-300 bg-slate-950 min-h-screen">
      <h1 className="text-xl font-semibold text-white">Dashboard (legacy)</h1>
      <p className="mt-2 text-sm text-slate-400">
        Use the thin App dashboard (profile / digest / query) instead of this page.
      </p>
    </div>
  );
};

export default Dashboard;
