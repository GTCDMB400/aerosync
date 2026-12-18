import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { activityApi, Activity } from '../services/api';

export const Dashboard: React.FC = () => {
  const { profile, user } = useAuth();
  const [activities, setActivities] = useState<Activity[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchActivities = async () => {
      try {
        const data = await activityApi.getActivities();
        setActivities(data);
      } catch (err) {
        console.error('Failed to load activities', err);
      } finally {
        setLoading(false);
      }
    };

    if (user) {
      fetchActivities();
    }
  }, [user]);

  const wPerKg =
    profile?.ftp && profile?.weight && profile.weight > 0
      ? (profile.ftp / profile.weight).toFixed(2)
      : 'N/A';

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
        Welcome back, {profile?.display_name || user?.email || 'Athlete'}
      </h1>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="p-6 bg-white dark:bg-gray-800 rounded-lg shadow">
          <h2 className="text-sm font-medium text-gray-500 dark:text-gray-400">FTP</h2>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{profile?.ftp ? `${profile.ftp} W` : 'N/A'}</p>
        </div>

        <div className="p-6 bg-white dark:bg-gray-800 rounded-lg shadow">
          <h2 className="text-sm font-medium text-gray-500 dark:text-gray-400">Weight</h2>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{profile?.weight ? `${profile.weight} kg` : 'N/A'}</p>
        </div>

        <div className="p-6 bg-white dark:bg-gray-800 rounded-lg shadow">
          <h2 className="text-sm font-medium text-gray-500 dark:text-gray-400">Power / Weight</h2>
          <p className="text-2xl font-bold text-indigo-600 dark:text-indigo-400">{wPerKg} {wPerKg !== 'N/A' ? 'W/kg' : ''}</p>
        </div>

        <div className="p-6 bg-white dark:bg-gray-800 rounded-lg shadow">
          <h2 className="text-sm font-medium text-gray-500 dark:text-gray-400">Max HR</h2>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{profile?.max_hr ? `${profile.max_hr} bpm` : 'N/A'}</p>
        </div>
      </div>

      {/* Recent Activities */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">Recent Activities</h2>
        {loading ? (
          <p className="text-gray-500 dark:text-gray-400">Loading activities...</p>
        ) : activities.length === 0 ? (
          <p className="text-gray-500 dark:text-gray-400">No activities found.</p>
        ) : (
          <div className="divide-y divide-gray-200 dark:divide-gray-700">
            {activities.map((act) => (
              <div key={act.id} className="py-4 flex justify-between items-center">
                <div>
                  <p className="font-semibold text-gray-900 dark:text-white">{act.name}</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400">{act.type} • {new Date(act.start_date).toLocaleDateString()}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{(act.distance / 1000).toFixed(2)} km</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">{Math.floor(act.moving_time / 60)} mins</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
