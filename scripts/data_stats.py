"""Data summary:  python scripts/data_stats.py"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.chunking import chunk_documents
from src.ingest import load_documents

docs = load_documents()
chunks = chunk_documents(docs)
by_cat = defaultdict(lambda: [0, 0, 0])
for d in docs:
    by_cat[d["category"]][0] += 1
    by_cat[d["category"]][1] += len(d["text"].split())
for c in chunks:
    by_cat[c["category"]][2] += 1

print(f"{'category':12s}{'docs':>6s}{'words':>10s}{'chunks':>8s}")
for cat, (n, w, k) in sorted(by_cat.items()):
    print(f"{cat:12s}{n:6d}{w:10d}{k:8d}")
print("\nPer document:")
for d in docs:
    print(f"{d['category']:11s}{len(d['text'].split()):8d}  {d['title']}  ({d['source']})")