import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { api } from '../services/api';

interface Message {
  sender: 'user' | 'ai';
  text: string;
}

export const AICoach: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    { sender: 'ai', text: 'Hello! I am your AeroSync performance intelligence agent. How can I assist your training today?' }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setMessages((prev) => [...prev, { sender: 'user', text: userMessage }]);
    setIsLoading(true);

    try {
      const response = await api.queryAI(userMessage);
      setMessages((prev) => [...prev, { sender: 'ai', text: response.response }]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { sender: 'ai', text: `Error: ${err.message || 'Failed to fetch response from Gemini agent.'}` }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-[600px] flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-slate-100">
      <div className="border-b border-slate-800 pb-3">
        <h3 className="font-semibold">AI Intelligence Coach</h3>
        <p className="text-xs text-slate-400">Contextual training evaluation powered by database analytics</p>
      </div>

      <div className="flex-1 overflow-y-auto space-y-4 py-4 pr-2">
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-3 text-sm ${
                msg.sender === 'user'
                  ? 'bg-cyan-600 text-white'
                  : 'bg-slate-800 text-slate-200 border border-slate-700'
              }`}
            >
              {msg.sender === 'ai' ? (
                <div className="prose prose-invert prose-sm max-w-none">
                  <ReactMarkdown>{msg.text}</ReactMarkdown>
                </div>
              ) : (
                msg.text
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="rounded-lg bg-slate-800 p-3 text-xs text-slate-400 border border-slate-700">
              Evaluating performance data...
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSend} className="flex gap-2 border-t border-slate-800 pt-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about your volume, power, or sports breakdown..."
          className="flex-1 rounded-lg bg-slate-800 border border-slate-700 px-4 py-2 text-sm text-slate-100 focus:outline-none focus:border-cyan-500"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium hover:bg-cyan-500 transition disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
};
