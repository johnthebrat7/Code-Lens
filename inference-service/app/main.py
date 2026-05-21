# inference-service/app/main.py
from fastapi import FastAPI, HTTPException
from app.models.schemas import (
    IngestRequest, IngestResponse,
    QueryRequest, QueryResponse,
    HealthResponse,
)
from app.llm.llm_client import llm_client
from app.ingestion.github_cloner import clone_repo
from app.ingestion.code_parser import parse_repository
from app.retrieval.vector_store import vector_store
from app.retrieval.query_engine import answer_question

app = FastAPI(
    title="RAG Codebase QA - Inference Service",
    version="0.4.0",
)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        llm_connected=llm_client.ping(),
    )


@app.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest):
    # 1. Clone
    try:
        repo_id, local_path = clone_repo(req.repo_url, req.branch or "main")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Clone failed: {e}")

    # 2. Parse
    try:
        chunks, files_processed = parse_repository(local_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parse failed: {e}")

    print(f"\n[ingest] repo_id={repo_id}  files={files_processed}  chunks={len(chunks)}")
    for c in chunks[:3]:
        preview = c.code[:120].replace("\n", " ")
        print(f"  - {c.file_path}:{c.start_line}-{c.end_line} [{c.chunk_type}] {preview}...")

    # 3. Embed + persist (re-ingest replaces)
    try:
        if vector_store.collection_exists(repo_id):
            vector_store.delete_collection(repo_id)
        embedded_count = vector_store.add_chunks(repo_id, chunks)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding/storage failed: {e}")

    return IngestResponse(
        repo_id=repo_id,
        files_processed=files_processed,
        chunks_created=embedded_count,
        status="parsed and embedded",
    )


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    try:
        return answer_question(req.repo_id, req.question, req.top_k)
    except ValueError as e:
        # Repo not ingested
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        # LLM failure
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")