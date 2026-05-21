import { useEffect, useRef, useState } from 'react';
import { api } from '../api';
import MessageBubble from './MessageBubble';

const SUGGESTED_QUESTIONS = [
  "What's the entry point of this codebase?",
  "How is this project structured?",
  "What are the main components and how do they connect?",
  "Where are the tests, and what do they cover?",
];

export default function ChatPanel({ activeRepo }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // Reset chat when active repo changes
  useEffect(() => {
    setMessages([]);
    setInput('');
  }, [activeRepo?.id]);

  // Auto-scroll on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Global Cmd/Ctrl+K to focus the textarea
  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        textareaRef.current?.focus();
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, []);

  if (!activeRepo) {
    return (
      <section className="rounded-xl border border-slate-200 bg-white p-5 min-h-[280px] flex items-center justify-center">
        <div className="text-sm text-slate-400">
          Select a repository above to start asking questions.
        </div>
      </section>
    );
  }

  const handleSubmit = async (e) => {
    e?.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    const userId = Date.now();
    const placeholderId = userId + 1;
    setMessages((m) => [
      ...m,
      { id: userId, role: 'user', content: trimmed },
      { id: placeholderId, role: 'assistant', isLoading: true },
    ]);
    setInput('');
    setLoading(true);

    try {
      const response = await api.ask({ repoId: activeRepo.repo_id, question: trimmed });
      setMessages((m) => m.map((msg) =>
        msg.id === placeholderId
          ? { id: placeholderId, role: 'assistant', content: response.answer,
              sources: response.sources, latencyMs: response.latency_ms }
          : msg
      ));
    } catch (err) {
      setMessages((m) => m.map((msg) =>
        msg.id === placeholderId
          ? { id: placeholderId, role: 'assistant', error: err }
          : msg
      ));
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSubmit(); }
  };

  const handleSuggestionClick = (question) => {
    setInput(question);
    textareaRef.current?.focus();
  };

  return (
    <section className="rounded-xl border border-slate-200 bg-white overflow-hidden flex flex-col">
      <div className="border-b border-slate-200 px-5 py-3 flex items-center justify-between">
        <div className="text-sm font-semibold text-slate-500 uppercase tracking-wider">
          Ask <span className="font-mono text-slate-800 normal-case">{activeRepo.repo_id}</span>
        </div>
        {messages.length > 0 && (
          <button type="button" onClick={() => setMessages([])}
            className="text-xs text-slate-500 hover:text-slate-800">
            Clear
          </button>
        )}
      </div>

      <div className="flex-1 p-5 space-y-4 min-h-[400px] max-h-[600px] overflow-y-auto bg-slate-50">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center gap-4">
            <div className="text-sm text-slate-400 italic">
              Ask anything about this codebase, or try one of these:
            </div>
            <div className="flex flex-wrap gap-2 justify-center max-w-md">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => handleSuggestionClick(q)}
                  className="px-3 py-1.5 rounded-full border border-slate-200 bg-white text-xs text-slate-700 hover:border-slate-400 hover:bg-slate-50 transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} activeRepo={activeRepo} />
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="border-t border-slate-200 p-3 bg-white">
        <div className="flex gap-2">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question…  (Enter to send, Shift+Enter for newline, Ctrl/⌘+K to focus)"
            rows={2}
            disabled={loading}
            className="flex-1 px-3 py-2 border border-slate-300 rounded-md text-sm resize-none focus:outline-none focus:ring-2 focus:ring-slate-400 disabled:bg-slate-50"
          />
          <button type="submit" disabled={loading || !input.trim()}
            className="px-4 bg-slate-900 text-white rounded-md text-sm font-medium hover:bg-slate-700 disabled:bg-slate-400 disabled:cursor-not-allowed">
            {loading ? '…' : 'Send'}
          </button>
        </div>
      </form>
    </section>
  );
}