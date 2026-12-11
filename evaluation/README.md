# Evaluation (SOP section 8 + LLM/RAG rules)

1. Fill `questions.csv` with at least 30 questions (SOP minimum is 20), covering all four categories.
   - `expected_answer`: the correct answer, written from your OWN reading of the source document.
   - `expected_source`: a word that appears in the source name or title (e.g. `NDMA`). Used for retrieval hit@k.
   - `split`: about 10 `dev` (use for tuning prompts, MIN_SCORE, chunk size) and 20 `test` (final result only).
2. Develop on dev:
   `python evaluation/run_eval.py --split dev --system both`
3. Score the generated CSV by hand (columns `correct` 0 / 0.5 / 1 and `supported` 0 / 1). Do this blind to which
   system produced which answer if you can.
4. Final result, ONCE: `python evaluation/run_eval.py --split test --system both --final`
   (SOP-8.2: the test set is used once. The script refuses a second run unless you pass `--force`.)
5. `python evaluation/summarize.py evaluation/results/<scored file>.csv` prints the metrics table.

Report: correctness, source-support rate (RAG only), retrieval hit@k, avg response time, API cost, and at least
10 wrong or unsure examples grouped by cause (SOP-8.6). Keep every results file as evidence.

## Quiz quality (generative AI extra)
`python evaluation/run_quiz_eval.py` generates quizzes for the topics in `quiz_topics.csv` and writes a review sheet.
Score each question 0/1 for: factually_correct, supported_by_source, one_correct_answer, distractors_plausible.
Report the percentages and the questions the validator dropped. Questions never go into the app unreviewed.
