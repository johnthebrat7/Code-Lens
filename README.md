# RAG Codebase Q&A Assistant

> Paste any GitHub repository URL, and ask plain-English questions about the code. Get grounded answers with **clickable `file:line` citations** that link straight to the exact lines on GitHub — and an LLM that says *"I don't know"* instead of hallucinating when the answer isn't in the code.

A full-stack, three-service Retrieval-Augmented Generation system built end-to-end: a Python inference service that indexes codebases, a Spring Boot API layer with persistence, and a React chat UI — all containerized and runnable with a single `docker compose up`.

---

## Demo

Video Link - https://drive.google.com/file/d/1_UTHnA4W6tSs1d5k2d3gy-aR07rUZ8NX/view?usp=sharing

<img width="521" height="474" alt="image" src="https://github.com/user-attachments/assets/5ca19944-1c30-4d65-9543-c90c334b2bcd" />
<img width="419" height="364" alt="image" src="https://github.com/user-attachments/assets/ecd6436a-447c-472c-b472-6171d5430dda" />


---

## Why it's interesting

Most "chat with your code" demos hallucinate confidently. This one is built around **grounding**: every answer is generated only from code chunks actually retrieved from the repository, each answer cites the specific files and line ranges it drew from, and if the retrieved context doesn't contain the answer, the model is instructed to say so rather than guess. The source citations are clickable and deep-link to the exact line range on GitHub.

---

## Architecture

Three microservices communicating over REST, with PostgreSQL for metadata and ChromaDB for vector storage.

```
┌─────────────────┐         ┌──────────────────┐         ┌────────────────────┐
│  React Frontend │ ──────► │  Spring Boot API │ ──────► │  Python Inference  │
│  Vite + nginx   │ ◄────── │   (Java 17)      │ ◄────── │  Service (FastAPI) │
└─────────────────┘         └──────────────────┘         └────────────────────┘
                                     │                            │
                                     ▼                            ▼
                              ┌────────────┐              ┌──────────────┐
                              │ PostgreSQL │              │   ChromaDB   │
                              │ (metadata, │              │  (vectors,   │
                              │  history)  │              │  per-repo)   │
                              └────────────┘              └──────────────┘
                                                                 │
                                                                 ▼
                                                          ┌──────────────────┐
                                                          │ OpenRouter API   │
                                                          │ (LLM generation) │
                                                          └──────────────────┘
```

**Query flow:** React sends the question to Spring Boot → Spring forwards to the Python service → the question is embedded and the top-K most similar code chunks are retrieved from ChromaDB → a grounded prompt (retrieved code + question) is sent to the LLM → the answer plus source references flow back through the stack → React renders the answer with clickable source cards. Spring Boot persists every query and its sources to Postgres for history.

---

## Key features

- **Grounded answers, no hallucination** — the LLM is constrained to the retrieved code context and instructed to admit when it can't answer.
- **Clickable `file:line` citations** — every source card deep-links to the exact line range on GitHub.
- **Multi-language parsing** — tree-sitter chunks 12+ languages (Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, C#) by function/class boundaries, with a fallback for docs.
- **Local embeddings** — `all-MiniLM-L6-v2` runs locally (384-dim vectors), no embedding API costs.
- **Per-repo vector collections** — each ingested repo gets its own ChromaDB collection; re-ingesting replaces it cleanly.
- **Query history** — every question, answer, source set, and latency persisted to PostgreSQL.
- **One-command deployment** — `docker compose up` brings up the entire stack.

---

## Tech stack

| Layer            | Technology                                                          |
|------------------|---------------------------------------------------------------------|
| Frontend         | React 19, Vite, Tailwind CSS v4, react-markdown                     |
| API / Backend    | Spring Boot 4 (Java 17), Spring Data JPA, WebClient, Jackson        |
| Inference        | Python 3.12, FastAPI, uvicorn                                       |
| LLM              | OpenRouter (`minimax/minimax-m2.5`), via the OpenAI-compatible SDK  |
| Embeddings       | sentence-transformers (`all-MiniLM-L6-v2`)                          |
| Vector store     | ChromaDB (persistent, cosine similarity)                            |
| Code parsing     | tree-sitter + tree-sitter-language-pack                             |
| Database         | PostgreSQL 16                                                       |
| Orchestration    | Docker + Docker Compose                                             |

---

## Quickstart (Docker)

**Prerequisites:** Docker Desktop, and an [OpenRouter](https://openrouter.ai) API key (free tier works).

```bash
# 1. Clone
git clone <your-repo-url>
cd rag-codebase-qa

# 2. Set your API key
cp .env.example .env
# then edit .env and paste your OPENROUTER_API_KEY

# 3. Launch everything
docker compose up --build
```

Open **http://localhost:5173**.

1. Paste a GitHub URL (e.g. `https://github.com/pallets/click`) and click **Ingest**. First ingest takes 30–60s (clone + parse + embed).
2. Once it appears in the repo list, ask a question like *"How does this parse command-line arguments?"*
3. Read the grounded answer and click the source cards to jump to GitHub.

To stop:

```bash
docker compose down       # stop, keep data
docker compose down -v     # stop and wipe volumes (clean slate)
```

---

## Local development (without Docker)

Run each service in its own terminal.

**1. PostgreSQL** (via Docker, even for local dev):

```bash
docker run -d --name ragqa-postgres \
  -e POSTGRES_USER=ragqa -e POSTGRES_PASSWORD=ragqa -e POSTGRES_DB=ragqa \
  -p 5434:5432 postgres:16
```

**2. Python inference service:**

```bash
cd inference-service
python -m venv venv
source venv/bin/activate          # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# create .env with OPENROUTER_API_KEY (see inference-service section below)
uvicorn app.main:app --port 8000
```

**3. Spring Boot backend:**

```bash
cd backend
mvn spring-boot:run
```

**4. React frontend:**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. In dev mode, Vite proxies `/api` to the backend on port 8080.

---

## API reference

The Spring Boot backend exposes these endpoints (default port 8080):

| Method | Endpoint                          | Description                          |
|--------|-----------------------------------|--------------------------------------|
| POST   | `/api/repos`                      | Ingest a repository                  |
| GET    | `/api/repos`                      | List all ingested repos              |
| GET    | `/api/repos/{id}`                 | Get a repo by database ID            |
| GET    | `/api/repos/by-repo-id/{repoId}`  | Get a repo by its `owner__name` ID   |
| POST   | `/api/query`                      | Ask a question about a repo          |
| GET    | `/api/queries`                    | Paginated query history              |
| GET    | `/api/queries/by-repo/{repoId}`   | Query history for one repo           |
| GET    | `/actuator/health`                | Health check                         |

**Example — ingest:**

```bash
curl -X POST http://localhost:8080/api/repos \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/pallets/click", "branch": "main"}'
```

**Example — query:**

```bash
curl -X POST http://localhost:8080/api/query \
  -H "Content-Type: application/json" \
  -d '{"repo_id": "pallets__click", "question": "How are commands defined?", "top_k": 6}'
```

---

## How the RAG pipeline works

1. **Ingest** — the repo is shallow-cloned with GitPython. Each source file is parsed with tree-sitter into function/class/method-level chunks (docs fall back to whole-file chunks). Files in `node_modules`, `venv`, `target`, etc. are skipped.
2. **Embed** — each chunk is embedded into a 384-dimensional vector using `all-MiniLM-L6-v2`, batched for throughput.
3. **Store** — vectors and metadata (file path, line range, language, chunk type) are written to a per-repo ChromaDB collection using cosine similarity.
4. **Retrieve** — at query time, the question is embedded and the top-K most similar chunks are pulled from ChromaDB.
5. **Generate** — a prompt is assembled with the retrieved code (each block headed by `file:line`) plus strict grounding instructions, and sent to the LLM via OpenRouter.
6. **Cite** — the answer and structured source references (file, lines, relevance score, snippet) are returned, persisted, and rendered as clickable cards.

---

## Project structure

```
rag-codebase-qa/
├── docker-compose.yml          # Orchestrates all 4 services
├── .env.example                # Template for secrets
│
├── inference-service/          # Python FastAPI — the RAG engine
│   └── app/
│       ├── ingestion/          # github_cloner, code_parser, embedder
│       ├── retrieval/          # vector_store, query_engine
│       ├── llm/                # OpenRouter client
│       └── models/             # Pydantic schemas
│
├── backend/                    # Spring Boot — REST API + persistence
│   └── src/main/java/com/ragqa/backend/
│       ├── controller/         # REST endpoints
│       ├── service/            # Business logic
│       ├── client/             # WebClient wrapper for inference service
│       ├── entity/ repository/ # JPA persistence
│       ├── dto/                # Request/response records
│       └── exception/          # Global error handling
│
└── frontend/                   # React + Vite + Tailwind
    └── src/
        ├── components/         # ChatPanel, MessageBubble, SourceCard, RepoList...
        └── api.js              # Backend API client
```

---

## Configuration

The inference service reads from `inference-service/.env`:

```env
OPENROUTER_API_KEY=your-key-here
LLM_MODEL=minimax/minimax-m2.5:free
CHROMA_DB_PATH=./chroma_db
CLONED_REPOS_PATH=./cloned_repos
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

The backend reads from environment variables (with sensible local defaults in `application.properties`): `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `INFERENCE_SERVICE_URL`. In Docker, these are set by `docker-compose.yml`.

---

## Possible extensions

- **Hybrid retrieval** — combine BM25 keyword search with vector similarity for better recall on exact identifiers.
- **Streaming responses** — stream LLM tokens to the UI via SSE instead of waiting for the full answer.
- **Incremental re-indexing** — a GitHub webhook to re-ingest on push.
- **Multi-user** — authentication and per-user repo isolation.
- **Larger embedding models** — swap to a code-specific embedding model for better retrieval quality.

---

## License

MIT — feel free to use this as a learning reference or starting point.
