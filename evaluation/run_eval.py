"""Run the baseline and/or RAG on the question set and save answers for manual scoring."""
import argparse
import random
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.baseline import answer_plain
from src.rag import answer
from src.retrieval import Retriever

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
LOCK = RESULTS / ".test_run_done"


def hit_at_k(expected_source, retrieved):
    if not isinstance(expected_source, str) or not expected_source.strip():
        return ""
    key = expected_source.lower()
    return int(any(key in f"{r['source']} {r['title']}".lower() for r in retrieved))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], required=True)
    parser.add_argument("--system", choices=["rag", "baseline", "both"], default="both")
    parser.add_argument("--final", action="store_true", help="required for the test split")
    parser.add_argument("--force", action="store_true", help="allow a second test run (note it in the report)")
    args = parser.parse_args()

    if args.split == "test":
        if not args.final:
            sys.exit("Test split needs --final. It must be used once, for the final result (SOP-8.2).")
        if LOCK.exists() and not args.force:
            sys.exit("Test split already run once. Use --force only if you must, and report it honestly.")

    random.seed(config.SEED)
    questions = pd.read_csv(HERE / "questions.csv")
    questions = questions[questions["split"] == args.split]
    if questions.empty:
        sys.exit(f"No '{args.split}' questions in questions.csv")

    systems = ["rag", "baseline"] if args.system == "both" else [args.system]
    retriever = Retriever() if "rag" in systems else None
    if retriever:
        answer("warm up", retriever, category="fire")  # first call is slow, keep it out of the timings
    stamp = time.strftime("%Y%m%d_%H%M%S")

    all_ok = True
    for system in systems:
        rows = []
        for _, q in questions.iterrows():
            res = (answer(q["question"], retriever, category=q["category"]) if system == "rag"
                   else answer_plain(q["question"]))
            rows.append({
                "id": q["id"], "category": q["category"], "question": q["question"],
                "expected_answer": q["expected_answer"], "system": system,
                "answer": res["answer"], "status": res["status"],
                "sources": " | ".join(f"{s['title']} ({s['source']})" for s in res["sources"]),
                "retrieved": " | ".join(f"{s['title']} ({s['source']}, {s['score']})" for s in res["retrieved"]),
                "hit_at_k": hit_at_k(q.get("expected_source"), res["retrieved"]) if system == "rag" else "",
                "latency_sec": res["latency_sec"], "prompt_version": res["prompt_version"],
                "correct": "", "supported": "", "notes": "", "error": res.get("error", ""),
            })
            time.sleep(4)   # stay under the free per-minute limit
            print(f"[{system}] {q['id']} {res['status']} {res['latency_sec']}s", res.get("error", "")[:120])
            if len(rows) >= 3 and all(r["status"] == "error" for r in rows[-3:]):
                sys.exit("Stopping: 3 API errors in a row. Fix the API (python scripts/check_llm.py) and run again. "
                         "The test lock was NOT written.")
        all_ok = all_ok and all(r["status"] != "error" for r in rows)
        out = RESULTS / f"{system}_{args.split}_{config.PROMPT_VERSION}_{stamp}.csv"
        pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
        print("saved:", out)

    if args.split == "test":
        if all_ok:
            LOCK.write_text(stamp)
        else:
            print("WARNING: some answers have status 'error'. Test lock NOT written. Check the 'error' column.")


if __name__ == "__main__":
    main()