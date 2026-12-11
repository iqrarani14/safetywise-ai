"""Quick connection test:  python scripts/check_llm.py
Prints the model's reply and how long it took. Costs a fraction of a cent."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config, llm

print("Base URL :", config.LLM_BASE_URL or "(default OpenAI)")
print("Model    :", config.LLM_MODEL or "(NOT SET)")
print("Key set  :", bool(config.LLM_API_KEY))
started = time.perf_counter()
try:
    reply = llm.chat([{"role": "user", "content": "Reply with exactly: SafetyWise OK"}], max_tokens=200)
except llm.LLMError as exc:
    sys.exit(f"FAILED: {exc}")
print(f"Reply    : {reply}\nTime     : {time.perf_counter() - started:.1f} s")
