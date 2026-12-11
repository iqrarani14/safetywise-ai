"""Metrics from a scored results CSV:  python evaluation/summarize.py <file.csv>"""
import sys

import pandas as pd


def main(path):
    df = pd.read_csv(path)
    for col in ["correct", "supported", "hit_at_k", "latency_sec"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    system = df["system"].iloc[0]
    print(f"System: {system}   Questions: {len(df)}   Prompt: {df['prompt_version'].iloc[0]}")
    print(f"Answer correctness : {df['correct'].mean() * 100:.1f}%  (target 80%)")
    if system == "rag":
        print(f"Source-support rate: {df['supported'].mean() * 100:.1f}%  (target 85%)")
        print(f"Retrieval relevance: {df['hit_at_k'].mean() * 100:.1f}%  (target 80%)")
    print(f"Avg response time  : {df['latency_sec'].mean():.2f} s  (target <= 10 s)")
    print(f"Unsure / error     : {(df['status'] != 'ok').sum()} of {len(df)}")
    print("\nCorrectness by category:")
    print((df.groupby('category')['correct'].mean() * 100).round(1).to_string())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python evaluation/summarize.py <scored_results.csv>")
    main(sys.argv[1])
