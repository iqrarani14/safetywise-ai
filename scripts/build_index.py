"""Build the vector index:  python scripts/build_index.py [--with-app-lessons]"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.chunking import chunk_documents
from src.embeddings import Embedder
from src.index import build_index
from src.ingest import load_app_lessons, load_documents


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-app-lessons", action="store_true",
                        help="also index data/app_lessons/*.json (use once lessons are final)")
    args = parser.parse_args()

    docs = load_documents()
    if args.with_app_lessons:
        docs += load_app_lessons()
    if not docs:
        sys.exit("No documents found. Put .md/.txt files with a header in data/raw/ (see data/README.md).")
    chunks = chunk_documents(docs)
    meta = build_index(chunks, Embedder())
    print(f"Documents: {len(docs)}  Chunks: {len(chunks)}")
    print("Chunks per category:", dict(Counter(c["category"] for c in chunks)))
    print("Index built:", meta)


if __name__ == "__main__":
    main()
