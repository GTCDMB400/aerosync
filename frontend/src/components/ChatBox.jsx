import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import { sendChatMessage } from '../services/api';

export default function ChatBox() {
  const [messages, setMessages] = useState([
    {
      sender: 'agent',
      text: 'Hello! I am your AeroSync AI Performance Coach. Ask me anything about your power curve, training load, zones, or recovery.',
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (e) => {
    e?.preventDefault();
    if (!input.trim() || loading) return;

    const userMsg = input;
    setInput('');
    setMessages((prev) => [...prev, { sender: 'user', text: userMsg }]);
    setLoading(true);

    try {
      const res = await sendChatMessage(userMsg);
      setMessages((prev) => [...prev, { sender: 'agent', text: res.response }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { sender: 'agent', text: 'Sorry, I encountered an issue connecting to the performance intelligence agent.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const quickPrompts = [
    'How has my cycling performance improved?',
    'What should I focus on this week?',
    'Am I recovering enough based on my load?',
    'Analyze my peak power output.',
  ];

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-6 flex flex-col h-[520px]">
      <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
        <div className="flex items-center space-x-2">
          <Bot className="w-5 h-5 text-orange-500" />
          <span className="font-bold text-white">AI Performance Coach</span>
        </div>
        <span className="text-xs text-emerald-400 bg-emerald-500/10 px-2.5 py-1 rounded-full border border-emerald-500/20 font-medium">
          Agent Active
        </span>
      </div>

      <div className="flex-1 overflow-y-auto space-y-4 pr-2 mb-4 scrollbar-thin scrollbar-thumb-slate-800">
        {messages.map((m, idx) => (
          <div key={idx} className={`flex items-start space-x-3 ${m.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
            <div className={`p-2 rounded-lg ${m.sender === 'user' ? 'bg-orange-500 text-white' : 'bg-slate-800 text-orange-400'}`}>
              {m.sender === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
            </div>
            <div className={`p-4 rounded-xl text-sm max-w-[80%] ${m.sender === 'user' ? 'bg-orange-600 text-white' : 'bg-slate-950/80 border border-slate-800 text-slate-200'}`}>
              <ReactMarkdown>{m.text}</ReactMarkdown>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center space-x-2 text-slate-400 text-sm">
            <Loader2 className="w-4 h-4 animate-spin text-orange-500" />
            <span>Analyzing athletic telemetry...</span>
          </div>
        )}
      </div>

      {/* Quick Suggestions */}
      <div className="flex space-x-2 overflow-x-auto pb-3 mb-2">
        {quickPrompts.map((p, i) => (
          <button
            key={i}
            onClick={() => setInput(p)}
            className="text-xs bg-slate-800/60 hover:bg-slate-800 text-slate-300 px-3 py-1.5 rounded-lg border border-slate-700/50 whitespace-nowrap transition"
          >
            {p}
          </button>
        ))}
      </div>

      <form onSubmit={handleSend} className="flex space-x-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask your AI coach about your training, power zones, or recovery..."
          className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-4 py-2.5 text-sm text-white focus:outline-none focus:border-orange-500 transition"
        />
        <button
          type="submit"
          disabled={loading}
          className="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2.5 rounded-lg transition flex items-center justify-center"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
