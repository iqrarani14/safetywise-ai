"""Quiz quality review sheet. Put one topic per line in evaluation/quiz_topics.csv
(columns: category,topic), then:  python evaluation/run_quiz_eval.py
Open the CSV in Excel and score each question 0/1 in the four review columns."""
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.quiz import generate_quiz
from src.retrieval import Retriever

HERE = Path(__file__).resolve().parent


def main():
    topics = pd.read_csv(HERE / "quiz_topics.csv")
    retriever = Retriever()
    rows = []
    for _, t in topics.iterrows():
        res = generate_quiz(t["topic"], retriever, category=t["category"], n=3)
        print(t["category"], t["topic"], res["status"], len(res["questions"]), "dropped", res["dropped"])
        for q in res["questions"]:
            rows.append({"category": t["category"], "topic": t["topic"], "question": q["question"],
                         "options": " || ".join(q["options"]), "correct_option": q["options"][q["answerIndex"]],
                         "explanation": q["explanation"], "source": f"{q['source']['title']} ({q['source']['source']})",
                         "latency_sec": res["latency_sec"],
                         "factually_correct": "", "supported_by_source": "", "one_correct_answer": "",
                         "distractors_plausible": "", "notes": ""})
        if not res["questions"]:
            rows.append({"category": t["category"], "topic": t["topic"], "question": f"[{res['status']}]",
                         "dropped": res["dropped"]})
    out = HERE / "results" / f"quiz_review_{config.PROMPT_VERSION}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
    print("saved:", out)


if __name__ == "__main__":
    main()
