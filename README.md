# SafetyWise: AI Safety Assistant (CS-451 Final Project, Track B)

SafetyWise is a public-safety learning assistant for students and young adults in Pakistan. A user asks a safety
question in English (fire, earthquake, road safety or home safety / first aid). The system first **retrieves** the
most relevant passages from a small set of official safety documents (Transformer sentence embeddings + FAISS), then
asks a large language model to **answer only from those passages and cite them** (Retrieval-Augmented Generation, RAG).
If the documents do not contain the answer, the system says it is unsure instead of guessing. The same backend serves
a Streamlit demo and the SafetyWise Android app (a separate Mobile Application Development project; only the UI idea
is reused here).

| | |
|---|---|
| **Track** | Track B: Product Development |
| **Course** | CS-451 Artificial Intelligence, BSSE 7th semester, Batch F23, IIUI (Dr. Ahmad Mustafa) |
| **Team** | Um e Habiba (4674-FOC/BSSE/F23), Iqra Rani (4719-FOC/BSSE/F23), Javeria Waheed (4647-FOC/BSSE/F23) |
| **Team lead** | Um e Habiba |
| **Live demo (Streamlit)** | https://safetywise-ai-bbsmwnkh4jtbt5ltozffwp.streamlit.app |
| **Demo video** | [[VIDEO LINK]] |
| **Categories (same as the Android app)** | `fire`, `earthquake`, `road`, `home` |

> **Notice.** SafetyWise gives learning guidance and can make mistakes. Its answers must not be used for medical,
> legal or financial decisions and are not a substitute for professional or emergency help. In an emergency call
> **Rescue 1122**.

---

## 1. What the app does

- **Ask:** answers a safety question with numbered source citations ([1], [2]) and shows the source passages.
  A switch lets you compare with a plain LLM answer (no retrieval, no sources).
- **Emergency wording:** if the question sounds like something happening right now, the app first tells the user to
  call Rescue 1122.
- **Unsure behaviour:** if no document passage is similar enough (score below 0.30), the model is not called and the app
  replies that it could not find reliable information and points to Rescue 1122 or NDMA.
- **Scenario helper:** explains why a learner's choice in a scenario is safe or unsafe, using the same sources.
- **Quiz maker:** drafts multiple-choice questions from the sources (drafts need human review).
- **Language:** English only (see Limitations).

## 2. Techniques used (course weeks)

1. **Transformer sentence embeddings** for semantic retrieval (Week 13): `sentence-transformers/all-MiniLM-L6-v2`
   (384 dimensions) and a FAISS index.
2. **Retrieval-Augmented Generation with an LLM** (Week 14): top-4 passages are inserted into a versioned prompt;
   the LLM (`deepseek/deepseek-v4-flash` through OpenRouter, temperature 0) must cite them.

The **baseline** is the same LLM and settings with no retrieval (plain prompt).

## 3. Setup

Requires Python 3.10 or newer and an OpenRouter API key.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Mac/Linux: cp .env.example .env
```

Open `.env` and fill at least:

```
OPENROUTER_API_KEY=your_key_here
LLM_MODEL=deepseek/deepseek-v4-flash
LLM_REASONING_EFFORT=none
LLM_MAX_TOKENS=600
PROMPT_VERSION=v2
```

**Never commit `.env`** (it is in `.gitignore`). Test the connection:

```bash
python scripts/check_llm.py
```

The embedding model is downloaded automatically from Hugging Face on the first run. The search index is already
included in `index/`. To rebuild it after changing a document:

```bash
python scripts/build_index.py
```

## 4. How to run

```bash
# Streamlit demo (what the live link runs)
streamlit run app/streamlit_app.py

# REST API (used by the Android app): http://localhost:8000/docs
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

API endpoints: `GET /health`, `POST /chat`, `POST /quiz`, `POST /explain`. Example:

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" \
  -d "{\"message\": \"How do I use a fire extinguisher?\", \"category\": \"fire\"}"
```

On Streamlit Community Cloud, put `OPENROUTER_API_KEY` and `LLM_MODEL` in the app's **Secrets**, never in the code.

## 5. Data (knowledge base)

Seven public documents, split into 180-word chunks with a 40-word overlap (147 chunks in total). Sources and licences
are listed in [`data/README.md`](data/README.md).

| Category | Documents | Chunks |
|---|---|---|
| fire | NDMA Urban Fire Safety Guidelines; USFA Choosing and Using Fire Extinguishers | 12 |
| earthquake | NDMA Earthquake Guidelines 2026 | 38 |
| road | NHMP Road Safety Syllabus | 61 |
| home | ICRC First Aid Booklet; WHO Burns fact sheet; SNGPL/SSGC winter gas safety article | 36 |

The USFA document is a US publication; its emergency number (911) was replaced by Rescue 1122 and this is stated in
its header. No personal data is collected or stored.

## 6. Evaluation

**Design.** Questions were written from the project documents and split before any tuning: a **dev** set
(14 questions, used to tune prompts and settings) and a **test** set (25 questions, run **once** on 2026-12-11 with the
frozen configuration; the run is locked by `evaluation/results/.test_run_done`). Each question has a reference answer.
The same model, settings and questions were used for the RAG system and for the baseline.

**Scoring guide** (done by the team, by hand, against the reference answer and the source documents):

| Metric | How it is scored |
|---|---|
| Correctness | 1 = all key points correct; 0.5 = partly correct or a key point missing/one wrong detail; 0 = wrong, or "unsure" on an answerable question. For deliberately out-of-scope questions, "unsure" counts as 1. |
| Source support (RAG only) | 1 = every claim is in the cited source passage; 0 = at least one claim is not supported. |
| Retrieval relevance | 1 if the correct document is among the 4 retrieved passages. |
| Response time | Seconds per question, measured by the evaluation script. |

**Results** (model `deepseek/deepseek-v4-flash`, prompts `system_v2` / `baseline_v2`):

| | RAG (test, 25 q) | Baseline (test, 25 q) | RAG (dev, 14 q) | Baseline (dev, 14 q) |
|---|---|---|---|---|
| Correctness | **100%** | 74.0% | 85.7% | 82.1% |
| Source support | 100% | n/a (no sources) | 100% | n/a |
| Retrieval relevance | 100% | n/a | 100% | n/a |
| Average response time | 1.5 s | 2.0 s | 2.2 s | 3.9 s |
| "Unsure" answers | 1 of 25 (intended out-of-scope question) | 0 | 2 of 14 | 0 |

Baseline correctness on the test set by category: earthquake 78.6%, fire 57.1%, home 70.0%, road 91.7% (RAG: 100% in
every category).



**How to read these numbers.** The test questions were written from the same documents the system retrieves from, so
they are easier than questions from real users, and 25 questions is a small sample. The two dev questions that RAG
failed were Roman Urdu questions, which the English-only retrieval cannot handle. The error analysis is in the report.

To repeat the evaluation:

```bash
python evaluation/run_eval.py --split dev --system both     # writes CSV files to evaluation/results/
python evaluation/summarize.py evaluation/results/<file>.csv
```

Prompt versions and what changed are logged in [`prompts/CHANGELOG.md`](prompts/CHANGELOG.md).

## 7. Model summary

- **Intended use:** learning about everyday safety (fire, earthquake, road, home/first aid) for students and young
  adults in Pakistan. It is not for diagnosis, treatment decisions or emergencies.
- **Training data:** no model was trained. Retrieval uses a pretrained embedding model over the seven documents above;
  answers are generated by a pretrained LLM that is instructed to use only the retrieved passages.
- **Metrics:** correctness, source support, retrieval relevance and response time (Section 6).
- **Known limits:** see below.

## 8. Limitations and responsible use

- **English only.** The embedding model is English-only. Roman Urdu or Urdu questions often return "unsure" (2 of 4
  Roman Urdu dev questions). Multilingual embeddings are future work.
- **Small knowledge base.** Seven documents; some categories rest on one or two sources. Anything outside them gets
  "unsure". Two sources are not Pakistani (USFA, WHO) and one (gas safety) is a public article, not an official
  SNGPL/SSGC document.
- **The LLM can still make mistakes.** Example from the dev set: for a petrol-fire question the model mixed in a
  cooking-oil instruction from another passage. Always read the cited sources.
- **Not medical advice.** First-aid answers summarise the ICRC and WHO documents only.
- **Evaluation limits.** 25 test questions, written from the same documents, scored by the team by hand.
- The system depends on an external LLM API; if it is unavailable the app shows an error message instead of an answer.

## 9. Repository structure

```
app/            streamlit_app.py (demo), api.py (FastAPI used by the Android app)
src/            config, ingest, chunking, embeddings, index, retrieval, rag, llm, baseline, explain, quiz
scripts/        build_index.py, check_llm.py, data_stats.py, pdf_to_text.py, clean_text.py, ...
data/           raw/ (cleaned documents with source headers), raw_pdf/, README.md (sources and licences)
index/          FAISS index and chunk file (built by scripts/build_index.py)
prompts/        versioned prompts and CHANGELOG.md
evaluation/     questions.csv, run_eval.py, summarize.py, results/
reports/        final report, slides, user guide
tests/          basic pipeline tests
```

## 10. AI-use statement

**This is a draft. Each member must read it and correct anything that is not true before submitting.**

- **Tool:** Claude (Anthropic), used in chat conversations. The deployed system also uses an LLM
  (`deepseek/deepseek-v4-flash` via OpenRouter) as a component; that is part of the product, not a development aid.
- **Used for:** drafting the first version of the project code (retrieval pipeline, API, Streamlit app and evaluation
  scripts); explaining and debugging error messages (rate limits, empty answers from a reasoning model, missing prompt
  files); drafting the evaluation questions and reference answers from our documents; suggesting scores for the dev
  runs; preparing the USFA document as a clean Markdown file; and guidance on deployment and on writing this README.
- **What we did with the output:** we ran and tested the code, changed settings and prompts ourselves, checked every
  reference answer and every score against the source documents, and made the decisions on model, data and
  evaluation. We can explain every part of the code and results.

## 11. References and licences

Document sources and licences: [`data/README.md`](data/README.md). Libraries: sentence-transformers, FAISS,
FastAPI, Streamlit, OpenAI Python SDK (used for OpenRouter). Full IEEE references are in the final report.