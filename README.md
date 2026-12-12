---
title: SafetyWise API
emoji: 🛡️
sdk: docker
app_port: 7860
---

# SafetyWise: AI Safety Assistant (CS-451 Final Project, Track B)

AI-powered public-safety learning assistant. It answers safety questions by first **retrieving** passages from
verified documents (Transformer embeddings + FAISS) and then **generating** an answer with an LLM that must cite
those passages (RAG). It is compared with a plain LLM baseline. The same backend serves a Streamlit demo
and the SafetyWise Android app (separate Mobile Application Development project, reused UI only).

**Team:** Um e Habiba (4674-FOC/BSSE/F23), Iqra Rani (4719-FOC/BSSE/F23), Javeria Waheed (4647-FOC/BSSE/F23)
(three members approved by the instructor)
**Categories (same as the app):** fire, earthquake, road, home
**Demo link:** [https://safetywise-ai-bbsmwnkh4jtbt5ltozffwp.streamlit.app]   **Demo video:** TODO

## What it does
- **Ask**: answers with cited sources (RAG) and a plain-LLM comparison switch
- **Scenario helper**: explains why a scenario choice is safe or unsafe
- **Quiz maker**: generative AI writes draft multiple-choice questions from the sources (human review required)

## Techniques
1. Transformer sentence embeddings (semantic retrieval, Week 13)
2. Retrieval-Augmented Generation with an LLM (Week 14)

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # then fill OPENROUTER_API_KEY and LLM_MODEL (never commit .env)
python scripts/check_llm.py       # tests the API connection