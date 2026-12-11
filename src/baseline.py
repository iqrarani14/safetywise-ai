"""Baseline for the evaluation (SOP-8.3): the same LLM, but WITHOUT retrieval."""
import time

from . import config, llm
from .rag import load_prompt


def answer_plain(question: str, llm_chat=llm.chat) -> dict:
    started = time.perf_counter()
    result = {"question": question, "status": "ok", "answer": "", "sources": [], "retrieved": [],
              "prompt_version": config.PROMPT_VERSION}
    try:
        messages = [{"role": "system", "content": load_prompt("baseline")},
                    {"role": "user", "content": question}]
        result["answer"] = llm_chat(messages)
    except llm.LLMError as exc:
        result.update(status="error", answer="", error=str(exc))
    result["latency_sec"] = round(time.perf_counter() - started, 2)
    return result
