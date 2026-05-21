export default function SourceCard({ source, repoUrl, branch }) {
  const githubUrl = makeGithubUrl(source, repoUrl, branch);
  const lineRange =
    source.start_line === source.end_line
      ? `${source.start_line}`
      : `${source.start_line}–${source.end_line}`;
  const score =
    typeof source.relevance_score === 'number'
      ? source.relevance_score.toFixed(2)
      : '–';

  // Replace the return block with this version (no anchor tag):
  return (
    <div
      role="link"
      tabIndex={0}
      onClick={() => window.open(githubUrl, '_blank', 'noopener,noreferrer')}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          window.open(githubUrl, '_blank', 'noopener,noreferrer');
        }
      }}
      className="block rounded-lg border border-slate-200 bg-slate-50 p-3 hover:border-slate-400 hover:bg-white transition cursor-pointer"
    >
      <div className="flex items-center justify-between gap-2">
        <div className="font-mono text-xs font-medium text-slate-800 truncate">
          {source.file_path}:{lineRange}
        </div>
        <div className="shrink-0 text-[10px] uppercase tracking-wider text-slate-500">
          relevance {score}
        </div>
      </div>
      <pre className="mt-2 text-xs text-slate-700 font-mono whitespace-pre-wrap overflow-auto max-h-40">
        {source.snippet}
      </pre>
    </div>
  );
}

function makeGithubUrl(source, repoUrl, branch) {
  if (!repoUrl) return '#';
  const base = repoUrl.replace(/\.git$/, '').replace(/\/$/, '');
  const ref = branch || 'main';
  const fragment =
    source.start_line === source.end_line
      ? `#L${source.start_line}`
      : `#L${source.start_line}-L${source.end_line}`;
  return `${base}/blob/${ref}/${source.file_path}${fragment}`;
}