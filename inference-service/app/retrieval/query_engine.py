# inference-service/app/retrieval/query_engine.py
from typing import List
from app.retrieval.vector_store import vector_store
from app.llm.llm_client import llm_client
from app.models.schemas import QueryResponse, SourceReference


# Cap each chunk's code in the prompt so one giant class can't eat the budget.
# MiniMax M2.5 free has 197K context, so this is conservative on purpose.
MAX_CHUNK_CHARS_IN_PROMPT = 2500

# What we return to the frontend per source (the full chunk is in vector store).
SNIPPET_CHARS = 400


SYSTEM_INSTRUCTIONS = """You are a codebase assistant. Answer the user's question using ONLY the code snippets provided below as context. Each snippet is labeled with its file path and line range.

Rules:
- Ground every claim in the provided code. Do not invent function names, file paths, or behavior that isn't in the snippets.
- When you reference specific code, cite the file and line range inline like this: (see `path/to/file.py:42-58`).
- If the provided context does not contain enough information to answer the question, say so plainly — do not guess.
- Be concise. Prefer 2-6 sentences plus citations over long essays.
- If multiple snippets are relevant, synthesize across them rather than listing each one separately."""


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [truncated, {len(text) - limit} more chars]"


def _build_prompt(question: str, retrieved: List[dict]) -> str:
    blocks = []
    for i, item in enumerate(retrieved, start=1):
        chunk = item["chunk"]
        code = _truncate(chunk.code, MAX_CHUNK_CHARS_IN_PROMPT)
        header = (
            f"[Source {i}] {chunk.file_path}:{chunk.start_line}-{chunk.end_line} "
            f"({chunk.chunk_type}, {chunk.language})"
        )
        blocks.append(f"{header}\n```{chunk.language}\n{code}\n```")

    context_section = "\n\n".join(blocks) if blocks else "(no relevant code found)"

    return f"""{SYSTEM_INSTRUCTIONS}

=== RETRIEVED CODE CONTEXT ===
{context_section}

=== USER QUESTION ===
{question}

=== YOUR ANSWER ===
"""


def answer_question(repo_id: str, question: str, top_k: int = 6) -> QueryResponse:
    # 1. Confirm the repo has actually been ingested
    if not vector_store.collection_exists(repo_id):
        raise ValueError(
            f"Repo '{repo_id}' has not been ingested. Call POST /ingest first."
        )

    # 2. Retrieve top-K most relevant chunks
    retrieved = vector_store.query(repo_id, question, top_k=top_k)

    if not retrieved:
        return QueryResponse(
            answer=(
                "No relevant code was found in this repository for that question. "
                "The repo may be small, or the question may be unrelated to its contents."
            ),
            sources=[],
        )

    # 3. Build the grounded prompt and call the LLM
    prompt = _build_prompt(question, retrieved)
    try:
        raw_answer = llm_client.generate(prompt) or ""
    except Exception as e:
        raise RuntimeError(f"LLM call failed: {e}")

    answer_text = raw_answer.strip() or "(LLM returned an empty response)"

    # 4. Pack source references for the response
    sources = [
        SourceReference(
            file_path=item["chunk"].file_path,
            start_line=item["chunk"].start_line,
            end_line=item["chunk"].end_line,
            relevance_score=round(item["score"], 4),
            snippet=_truncate(item["chunk"].code, SNIPPET_CHARS),
        )
        for item in retrieved
    ]

    print(
        f"[query] repo={repo_id} top_k={top_k} retrieved={len(retrieved)} "
        f"top_score={sources[0].relevance_score if sources else 'n/a'}"
    )

    return QueryResponse(answer=answer_text, sources=sources)