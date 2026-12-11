"""Create DRAFT quiz questions as a JSON file you review by hand, then paste into the app's content.
    python scripts/generate_quiz_file.py --category fire --topic "kitchen oil fire" --n 5
Output: data/generated_quizzes/<category>_<topic>.json  (every question has "reviewed": false)"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import config
from src.quiz import generate_quiz
from src.rag import load_prompt  # noqa: F401  (fails early if prompts are missing)
from src.retrieval import Retriever
from src.ingest import slugify


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--category", choices=config.CATEGORIES, required=True)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--n", type=int, default=5)
    args = parser.parse_args()

    res = generate_quiz(args.topic, Retriever(), category=args.category, n=args.n)
    print(f"status={res['status']} questions={len(res['questions'])} dropped={res['dropped']} "
          f"time={res['latency_sec']}s")
    if not res["questions"]:
        sys.exit(res.get("message", "nothing generated"))
    out_dir = ROOT / "data" / "generated_quizzes"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"{args.category}_{slugify(args.topic)}.json"
    out.write_text(json.dumps(res["questions"], indent=2, ensure_ascii=False), encoding="utf-8")
    print("saved:", out, "\nREVIEW every question against its source before using it in the app.")


if __name__ == "__main__":
    main()
