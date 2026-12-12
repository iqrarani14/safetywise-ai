"""Retrieval-Augmented Generation: retrieve passages, then let the LLM answer from them."""
import re
import time

from . import config, llm
from .config import PROMPTS_DIR

EMERGENCY_WORDS = ["fire right now", "on fire", "burning", "bleeding", "not breathing", "unconscious",
                   "trapped", "gas leak", "smell gas", "smells like gas", "gas smell", "electric shock",
                   "choking", "earthquake now", "help me",
                   "abhi aag", "aag lag", "madad", "gas ki smell", "gas leak ho"]


def load_prompt(name: str, version: str = config.PROMPT_VERSION) -> str:
    path = PROMPTS_DIR / f"{name}_{version}.txt"
    if not path.exists():          # e.g. baseline/quiz only have v1
        path = PROMPTS_DIR / f"{name}_v1.txt"
    return path.read_text(encoding="utf-8").strip()


def is_emergency(question: str) -> bool:
    q = question.lower()
    return any(word in q for word in EMERGENCY_WORDS)


def build_context(hits) -> str:
    blocks = [f"[{i}] ({h['title']} - {h['source']})\n{h['text']}" for i, h in enumerate(hits, 1)]
    return "\n\n".join(blocks)


def _source_view(hit):
    return {"title": hit["title"], "source": hit["source"], "url": hit["url"],
            "category": hit["category"], "score": round(hit["score"], 3),
            "snippet": hit["text"][:240]}


def answer(question: str, retriever, category: str = None, k: int = config.TOP_K,
           min_score: float = config.MIN_SCORE, llm_chat=llm.chat,
           prompt_name: str = "system") -> dict:
    """Returns a dict the UI and API can both use.
    status: 'ok' | 'unsure' (nothing relevant found, LLM not called) | 'error' (LLM failed)."""
    started = time.perf_counter()
    result = {"question": question, "status": "ok", "answer": "", "sources": [], "retrieved": [],
              "emergency": is_emergency(question), "prompt_version": config.PROMPT_VERSION}

    hits = retriever.search(question, k=k, category=category)
    result["retrieved"] = [_source_view(h) for h in hits]

    if not hits or hits[0]["score"] < min_score:
        result.update(status="unsure", answer=config.UNSURE_MESSAGE)
    else:
        messages = [
            {"role": "system", "content": load_prompt(prompt_name)},
            {"role": "user", "content": f"Context:\n{build_context(hits)}\n\nQuestion: {question}"},
        ]
        try:
            text = llm_chat(messages)
            cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= len(hits)})
            shown = [hits[i - 1] for i in cited] if cited else hits
            result.update(answer=text, sources=[_source_view(h) for h in shown], cited=bool(cited))
        except llm.LLMError as exc:
            result.update(status="error", answer="The assistant is not available right now. "
                          "Please try again later.", error=str(exc))
    result["latency_sec"] = round(time.perf_counter() - started, 2)
    return result
