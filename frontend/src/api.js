const BASE = '';

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });

  let body = null;
  const text = await res.text();
  if (text) {
    try { body = JSON.parse(text); } catch { body = text; }
  }

  if (!res.ok) {
    const err = new Error(`HTTP ${res.status} on ${path}`);
    err.status = res.status;
    err.body = body;
    throw err;
  }

  return body;
}

export const api = {
  listRepos:      ()                    => request('/api/repos'),
  getRepo:        (id)                  => request(`/api/repos/${id}`),
  ingestRepo:     ({ repoUrl, branch }) => request('/api/repos', {
    method: 'POST',
    body: JSON.stringify({ repo_url: repoUrl, branch: branch || 'main' }),
  }),
  ask:            ({ repoId, question, topK = 6 }) => request('/api/query', {
    method: 'POST',
    body: JSON.stringify({ repo_id: repoId, question, top_k: topK }),
  }),
  queryHistory:   (page = 0, size = 20) => request(`/api/queries?page=${page}&size=${size}`),
  historyByRepo:  (repoId, page = 0, size = 20) =>
    request(`/api/queries/by-repo/${encodeURIComponent(repoId)}?page=${page}&size=${size}`),
  health:         ()                    => request('/actuator/health'),
};