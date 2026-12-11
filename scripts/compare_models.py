"""Compare models on the same questions.
    python scripts/compare_models.py slug-1 slug-2 slug-3"""
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config, llm
from src.rag import build_context, load_prompt
from src.retrieval import Retriever

QUESTIONS = [
    "What should I do during an earthquake?",
    "How should I cross a busy road safely?",
    "How do I stop heavy bleeding?",
]

retriever = Retriever()
retriever.search("warm up")
for model in sys.argv[1:]:
    config.LLM_MODEL = model
    print(f"\n=== {model}")
    for q in QUESTIONS:
        hits = retriever.search(q)
        messages = [{"role": "system", "content": load_prompt("system")},
                    {"role": "user", "content": f"Context:\n{build_context(hits)}\n\nQuestion: {q}"}]
        started = time.perf_counter()
        try:
            reply = llm.chat(messages)
        except llm.LLMError as exc:
            print(f"  FAILED: {str(exc)[:120]}")
            continue
        secs = time.perf_counter() - started
        cited = bool(re.search(r"\[\d+\]", reply))
        print(f"  {secs:5.1f} s | {len(reply.split()):3d} words | citations: {cited} | {q}")
        print(f"      {reply[:160].replace(chr(10), ' ')}...")