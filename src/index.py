"""Build and load the FAISS index (exact cosine search; the corpus is small)."""
import json
import time
from pathlib import Path

import faiss

from .config import INDEX_DIR


def build_index(chunks, embedder, index_dir: Path = INDEX_DIR):
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    vectors = embedder.encode([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(index_dir / "chunks.faiss"))
    lines = [json.dumps(c, ensure_ascii=False) for c in chunks]
    (index_dir / "chunks.jsonl").write_text("\n".join(lines), encoding="utf-8")
    meta = {"embed_model": embedder.name, "n_chunks": len(chunks),
            "dim": int(vectors.shape[1]), "built_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (index_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def load_index(index_dir: Path = INDEX_DIR):
    index_dir = Path(index_dir)
    if not (index_dir / "chunks.faiss").exists():
        raise FileNotFoundError("Index not found. Run: python scripts/build_index.py")
    index = faiss.read_index(str(index_dir / "chunks.faiss"))
    chunks = [json.loads(line) for line in
              (index_dir / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if line]
    meta = json.loads((index_dir / "meta.json").read_text(encoding="utf-8"))
    return index, chunks, meta
