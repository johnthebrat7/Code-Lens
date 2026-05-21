# inference-service/app/retrieval/vector_store.py
import os
import re
from typing import List
import chromadb
from dotenv import load_dotenv

from app.ingestion.embedder import embedder
from app.ingestion.code_parser import CodeChunk

load_dotenv()


def _collection_name(repo_id: str) -> str:
    """ChromaDB collection names must be 3-63 chars, [a-zA-Z0-9._-],
    start/end with alphanumeric. Prefix + sanitize keeps us safe."""
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", repo_id)
    return f"repo_{sanitized}"[:63]


class VectorStore:
    def __init__(self):
        db_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.client = chromadb.PersistentClient(path=db_path)
        print(f"[vector_store] ChromaDB persistent client at: {db_path}")

    def collection_exists(self, repo_id: str) -> bool:
        name = _collection_name(repo_id)
        try:
            self.client.get_collection(name=name)
            return True
        except Exception:
            return False

    def delete_collection(self, repo_id: str) -> None:
        name = _collection_name(repo_id)
        try:
            self.client.delete_collection(name=name)
            print(f"[vector_store] Deleted existing collection: {name}")
        except Exception:
            # Already absent — fine
            pass

    def add_chunks(
        self, repo_id: str, chunks: List[CodeChunk], batch_size: int = 64
    ) -> int:
        """Embed and persist chunks. Returns number added."""
        if not chunks:
            return 0

        name = _collection_name(repo_id)
        collection = self.client.get_or_create_collection(
            name=name,
            metadata={"repo_id": repo_id, "hnsw:space": "cosine"},
        )

        total_added = 0
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            texts = [c.code for c in batch]
            ids = [f"{repo_id}__chunk_{start + j}" for j in range(len(batch))]
            metadatas = [
                {
                    "file_path": c.file_path,
                    "start_line": c.start_line,
                    "end_line": c.end_line,
                    "chunk_type": c.chunk_type,
                    "language": c.language,
                }
                for c in batch
            ]
            embeddings = embedder.embed_batch(texts)
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )
            total_added += len(batch)

        print(f"[vector_store] Added {total_added} chunks to {name}")
        return total_added

    def query(
        self, repo_id: str, question_text: str, top_k: int = 6
    ) -> List[dict]:
        """Return [{chunk: CodeChunk, score: float}] ordered by relevance (high score = more relevant)."""
        name = _collection_name(repo_id)
        try:
            collection = self.client.get_collection(name=name)
        except Exception:
            return []

        question_embedding = embedder.embed_batch([question_text])[0]
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k,
        )

        output = []
        if not results.get("ids") or not results["ids"][0]:
            return output

        for i, _doc_id in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i]
            doc = results["documents"][0][i]
            distance = results["distances"][0][i]
            # cosine space: distance = 1 - cosine_similarity, so similarity = 1 - distance
            score = 1.0 - distance
            chunk = CodeChunk(
                file_path=meta["file_path"],
                start_line=meta["start_line"],
                end_line=meta["end_line"],
                language=meta["language"],
                code=doc,
                chunk_type=meta["chunk_type"],
            )
            output.append({"chunk": chunk, "score": score})

        return output


# Singleton
vector_store = VectorStore()