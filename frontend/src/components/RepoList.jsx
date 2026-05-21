export default function RepoList({ repos, selectedId, onSelect }) {
  if (repos.length === 0) {
    return (
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">
          Indexed repositories
        </div>
        <div className="text-sm text-slate-400">
          No repositories indexed yet. Add one above to get started.
        </div>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">
        Indexed repositories ({repos.length})
      </div>

      <ul className="space-y-1">
        {repos.map((repo) => {
          const isSelected = selectedId === repo.id;
          return (
            <li key={repo.id}>
              <button
                type="button"
                onClick={() => onSelect(repo)}
                className={`w-full text-left px-3 py-2 rounded-lg border transition ${
                  isSelected
                    ? 'border-slate-300 bg-slate-50'
                    : 'border-transparent hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center gap-2">
                  <span
                    className={`w-2 h-2 rounded-full ${
                      isSelected ? 'bg-emerald-500' : 'bg-slate-300'
                    }`}
                  />
                  <span className="font-mono text-sm font-medium text-slate-800">
                    {repo.repo_id}
                  </span>
                </div>
                <div className="ml-4 text-xs text-slate-500 mt-1">
                  {repo.files_processed} files · {repo.chunks_created} chunks · {repo.status}
                </div>
              </button>
            </li>
          );
        })}
      </ul>
    </section>
  );
}