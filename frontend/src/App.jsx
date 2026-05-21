import { useEffect, useState } from 'react';
import { api } from './api';
import RepoIngestForm from './components/RepoIngestForm';
import RepoList from './components/RepoList';
import ChatPanel from './components/ChatPanel';
import ErrorBoundary from './components/ErrorBoundary';

function App() {
  const [repos, setRepos] = useState([]);
  const [activeRepo, setActiveRepo] = useState(null);
  const [loadError, setLoadError] = useState(null);

  const refreshRepos = async () => {
    try {
      const data = await api.listRepos();
      setRepos(data);
      setActiveRepo((curr) => {
        if (curr && data.find((r) => r.id === curr.id)) return curr;
        return data[0] ?? null;
      });
    } catch (e) {
      setLoadError(e);
    }
  };

  useEffect(() => { refreshRepos(); }, []);

  const handleIngested = async (newRepo) => {
    await refreshRepos();
    setActiveRepo(newRepo);
  };

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-slate-50 text-slate-900">
        <header className="border-b border-slate-200 bg-white">
          <div className="max-w-4xl mx-auto px-8 py-5">
            <h1 className="text-2xl font-bold tracking-tight">RAG Codebase Q&amp;A</h1>
            <p className="text-sm text-slate-500 mt-1">
              Ask plain-English questions about any GitHub repository.
            </p>
          </div>
        </header>

        <main className="max-w-4xl mx-auto px-8 py-6 space-y-5">
          {loadError && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-800">
              <div className="font-semibold text-sm">Failed to load repos</div>
              <div className="text-xs mt-1">{loadError.message}</div>
            </div>
          )}

          <RepoIngestForm onIngested={handleIngested} />
          <RepoList repos={repos} selectedId={activeRepo?.id} onSelect={setActiveRepo} />
          <ChatPanel activeRepo={activeRepo} />
        </main>
      </div>
    </ErrorBoundary>
  );
}

export default App;