import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Sparkles, RefreshCw } from 'lucide-react';

export default function DigestCard({ digest, loading, onRefresh }) {
  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-6 shadow-xl">
      <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
        <div className="flex items-center space-x-2 text-orange-500 font-bold">
          <Sparkles className="w-5 h-5" />
          <span className="text-lg text-white">AI Training Digest</span>
        </div>
        <button
          onClick={onRefresh}
          disabled={loading}
          className="p-2 text-slate-400 hover:text-white bg-slate-800/80 hover:bg-slate-800 rounded-lg transition"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <div className="prose prose-invert max-w-none text-slate-300 text-sm leading-relaxed">
        {digest ? (
          <ReactMarkdown>{digest}</ReactMarkdown>
        ) : (
          <p className="text-slate-500 italic">No digest generated yet. Click refresh to query training telemetry.</p>
        )}
      </div>
    </div>
  );
}
