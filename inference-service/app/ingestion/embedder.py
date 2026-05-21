# inference-service/app/ingestion/embedder.py
import os
from typing import List
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()


class Embedder:
    """Wraps sentence-transformers. Loaded once, reused for all requests."""

    def __init__(self):
        model_name = os.getenv(
            "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )
        self.model_name = model_name
        print(f"[embedder] Loading model: {model_name} (first run downloads ~80MB)")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"[embedder] Ready. Embedding dimension: {self.dimension}")

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Embed a list of strings. Returns a list of float lists (one per input)."""
        if not texts:
            return []
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,  # makes cosine similarity well-defined
        )
        return embeddings.tolist()


# Singleton — import this everywhere instead of constructing new Embedder() objects
embedder = Embedder()