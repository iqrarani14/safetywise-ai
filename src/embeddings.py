"""Transformer sentence embeddings (course technique: Transformers)."""
import re
import zlib

import numpy as np

from .config import EMBED_MODEL


class Embedder:
    """Wraps a pre-trained sentence-transformers model. Vectors are L2-normalised,
    so inner product == cosine similarity."""

    def __init__(self, model_name: str = EMBED_MODEL):
        self.name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.name)
        return self._model

    def encode(self, texts):
        vecs = self._load().encode(list(texts), normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vecs, dtype="float32")


class HashingEmbedder:
    """Tiny bag-of-words stand-in used ONLY by the unit tests (no model download).
    Do not use it for the project results."""

    def __init__(self, dim: int = 384):
        self.name = f"hashing-{dim}"
        self.dim = dim

    def encode(self, texts):
        texts = list(texts)
        out = np.zeros((len(texts), self.dim), dtype="float32")
        for row, text in enumerate(texts):
            for token in re.findall(r"[a-z0-9]+", text.lower()):
                out[row, zlib.crc32(token.encode()) % self.dim] += 1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return out / norms
