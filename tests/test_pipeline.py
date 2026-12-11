"""Offline tests (no model download, no API key). Run: pytest"""
from src import llm
from src.baseline import answer_plain
from src.chunking import chunk_documents, chunk_text
from src.embeddings import HashingEmbedder
from src.index import build_index
from src.ingest import load_documents, parse_front_matter
from src.rag import answer
from src.retrieval import Retriever

FIRE = """---
title: Kitchen fires
category: fire
source: Test Source
url: http://example.org/fire
---
If cooking oil catches fire, turn off the heat and cover the pan with a lid. Never pour water on burning oil."""
QUAKE = """---
title: Earthquake basics
category: earthquake
source: Test NDMA
---
During an earthquake drop, cover and hold on under a sturdy table. Stay away from windows."""


def make_retriever(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "fire.md").write_text(FIRE, encoding="utf-8")
    (raw / "quake.md").write_text(QUAKE, encoding="utf-8")
    chunks = chunk_documents(load_documents(raw))
    emb = HashingEmbedder()
    build_index(chunks, emb, tmp_path / "idx")
    return Retriever(emb, tmp_path / "idx")


def test_front_matter():
    meta, body = parse_front_matter(FIRE)
    assert meta["category"] == "fire" and meta["url"] == "http://example.org/fire"
    assert body.startswith("If cooking oil")


def test_chunk_overlap():
    words = " ".join(str(i) for i in range(100))
    chunks = chunk_text(words, size=40, overlap=10)
    assert chunks[0].split()[-10:] == chunks[1].split()[:10]
    assert len(chunk_text("", 40, 10)) == 0


def test_retrieval_finds_right_document(tmp_path):
    r = make_retriever(tmp_path)
    assert r.search("oil fire in the pan")[0]["category"] == "fire"
    assert r.search("shaking ground what to do")[0]["category"] == "earthquake"
    assert all(h["category"] == "earthquake" for h in r.search("what to do", category="earthquake"))


def test_rag_cites_and_maps_sources(tmp_path):
    r = make_retriever(tmp_path)
    res = answer("oil fire in the pan", r, llm_chat=lambda m: "Cover the pan with a lid [1].", min_score=0.0)
    assert res["status"] == "ok" and res["sources"][0]["title"] == "Kitchen fires"


def test_rag_unsure_when_nothing_relevant(tmp_path):
    r = make_retriever(tmp_path)
    res = answer("quantum chromodynamics lattice", r, llm_chat=lambda m: "x", min_score=0.5)
    assert res["status"] == "unsure"


def test_llm_failure_is_handled(tmp_path):
    r = make_retriever(tmp_path)

    def broken(_):
        raise llm.LLMError("quota")

    assert answer("oil fire in the pan", r, llm_chat=broken, min_score=0.0)["status"] == "error"
    assert answer_plain("hello", llm_chat=broken)["status"] == "error"


def test_openrouter_headers_only_when_set():
    from src.config import llm_headers
    assert llm_headers({}) == {}
    env = {"LLM_APP_TITLE": "SafetyWise", "OPENROUTER_WORKSPACE_ID": "ws_123", "LLM_HTTP_REFERER": ""}
    assert llm_headers(env) == {"X-Title": "SafetyWise", "OpenRouter-Workspace-ID": "ws_123"}
