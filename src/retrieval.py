"""Semantic retrieval: embed the question, find the closest chunks."""
from .config import INDEX_DIR, TOP_K
from .embeddings import Embedder
from .index import load_index


class Retriever:
    def __init__(self, embedder=None, index_dir=INDEX_DIR):
        self.embedder = embedder or Embedder()
        self.index, self.chunks, self.meta = load_index(index_dir)
        if self.meta["embed_model"] != self.embedder.name:
            raise ValueError(f"Index was built with '{self.meta['embed_model']}' but the "
                             f"current model is '{self.embedder.name}'. Rebuild the index.")

    def search(self, query: str, k: int = TOP_K, category: str = None):
        query_vec = self.embedder.encode([query])
        n = len(self.chunks) if category else min(k, len(self.chunks))
        scores, ids = self.index.search(query_vec, n)
        hits = []
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue
            chunk = self.chunks[idx]
            if category and chunk["category"] != category:
                continue
            hits.append({**chunk, "score": float(score)})
            if len(hits) == k:
                break
        return hits
