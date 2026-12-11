"""Split documents into overlapping word windows. Simple on purpose: chunk size and
overlap are things you can experiment with and report (see notebooks/)."""
from .config import CHUNK_OVERLAP, CHUNK_WORDS


def chunk_text(text: str, size: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP):
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    if not words:
        return []
    if len(words) <= size:
        return [" ".join(words)]
    chunks, step = [], size - overlap
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks


def chunk_documents(docs, size: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP):
    out = []
    for doc in docs:
        for i, piece in enumerate(chunk_text(doc["text"], size, overlap)):
            out.append({
                "chunk_id": f"{doc['doc_id']}#{i}", "doc_id": doc["doc_id"],
                "title": doc["title"], "category": doc["category"],
                "source": doc["source"], "url": doc["url"],
                "chunk_index": i, "text": piece,
            })
    return out
