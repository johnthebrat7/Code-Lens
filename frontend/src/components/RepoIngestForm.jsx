import { useState } from 'react';
import { api } from '../api';

export default function RepoIngestForm({ onIngested }) {
  const [repoUrl, setRepoUrl] = useState('');
  const [branch, setBranch] = useState('main');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!repoUrl.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const repo = await api.ingestRepo({
        repoUrl: repoUrl.trim(),
        branch: branch.trim() || 'main',
      });
      setRepoUrl('');
      onIngested?.(repo);
    } catch (e) {
      setError(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">
        Ingest a repository
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="flex gap-2">
          <input
            type="text"
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
            placeholder="https://github.com/owner/repo"
            disabled={loading}
            className="flex-1 px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-slate-400 disabled:bg-slate-50"
          />
          <button
            type="submit"
            disabled={loading || !repoUrl.trim()}
            className="px-4 py-2 bg-slate-900 text-white rounded-md text-sm font-medium hover:bg-slate-700 disabled:bg-slate-400 disabled:cursor-not-allowed"
          >
            {loading ? 'Indexing…' : 'Ingest'}
          </button>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-500">
          <label htmlFor="branch">branch:</label>
          <input
            id="branch"
            type="text"
            value={branch}
            onChange={(e) => setBranch(e.target.value)}
            disabled={loading}
            className="px-2 py-1 border border-slate-200 rounded text-xs w-32 font-mono"
          />
        </div>

        {loading && (
          <div className="text-xs text-slate-500 italic">
            Cloning, parsing, and embedding — this can take a few minutes for larger repos.
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800">
            <div className="font-semibold">Ingest failed</div>
            <div className="text-xs mt-1">{error.message}</div>
            {error.body && (
              <pre className="text-xs mt-2 overflow-auto max-h-40">
                {JSON.stringify(error.body, null, 2)}
              </pre>
            )}
          </div>
        )}
      </form>
    </section>
  );
}