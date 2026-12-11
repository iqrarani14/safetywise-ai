"""Demo interface (graded deployment):  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from src import config
from src.baseline import answer_plain
from src.explain import explain_scenario
from src.quiz import generate_quiz
from src.rag import answer
from src.retrieval import Retriever

st.set_page_config(page_title="SafetyWise Assistant", page_icon="🛡️")


@st.cache_resource
def get_retriever():
    retriever = Retriever()
    retriever.embedder.encode(["warm up"])
    return Retriever()

get_retriever() 
def show_sources(sources):
    if sources:
        st.subheader("Sources")
        for s in sources:
            with st.expander(f"{s['title']} - {s['source']} (score {s['score']})"):
                st.write(s["snippet"] + "...")
                if s["url"]:
                    st.caption(s["url"])


st.title("SafetyWise Assistant")
st.warning(config.DISCLAIMER)

with st.sidebar:
    st.header("Options")
    category = st.selectbox("Topic", ["all"] + config.CATEGORIES)
    cat = None if category == "all" else category
    st.caption(f"Prompt version: {config.PROMPT_VERSION}")

tab_ask, tab_scenario, tab_quiz = st.tabs(["Ask", "Scenario helper", "Quiz maker"])

with tab_ask:
    compare = st.checkbox("Compare with plain LLM (no retrieval)")
    question = st.text_input("Ask a safety question", max_chars=500)
    if st.button("Ask") and question.strip():
        with st.spinner("Searching sources..."):
            res = answer(question.strip(), get_retriever(), category=cat)
        if res["emergency"]:
            st.error(config.EMERGENCY_NOTICE)
        if res["status"] == "error":
            st.error(res["answer"])
        elif res["status"] == "unsure":
            st.info(res["answer"])
        else:
            st.markdown(res["answer"])
            show_sources(res["sources"])
        st.caption(f"Response time: {res['latency_sec']} s")
        if compare:
            st.divider()
            st.subheader("Plain LLM (no retrieval, no sources)")
            base = answer_plain(question.strip())
            st.write(base["answer"] or "Not available.")
            st.caption(f"Response time: {base['latency_sec']} s")

with tab_scenario:
    situation = st.text_area("Situation", "A pan of cooking oil catches fire while you are cooking.", max_chars=500)
    chosen = st.text_input("What did the learner choose?", "Pour water on the pan", max_chars=300)
    if st.button("Explain") and situation.strip() and chosen.strip():
        with st.spinner("Thinking..."):
            res = explain_scenario(situation.strip(), chosen.strip(), get_retriever(), category=cat)
        (st.info if res["status"] == "unsure" else st.error if res["status"] == "error" else st.markdown)(res["answer"])
        show_sources(res["sources"])

with tab_quiz:
    topic = st.text_input("Quiz topic", "kitchen oil fire", max_chars=200)
    n = st.slider("Number of questions", 1, 10, 3)
    if st.button("Generate quiz") and topic.strip():
        with st.spinner("Writing questions from the sources..."):
            st.session_state["quiz"] = generate_quiz(topic.strip(), get_retriever(), category=cat, n=n)
    quiz = st.session_state.get("quiz")
    if quiz:
        if quiz["status"] != "ok":
            st.info(quiz.get("message", "No quiz available."))
        else:
            st.caption("AI-generated draft questions. Review them against the sources before using them.")
            for i, q in enumerate(quiz["questions"]):
                choice = st.radio(f"{i + 1}. {q['question']}", q["options"], index=None, key=f"q{i}")
                if choice is not None:
                    if q["options"].index(choice) == q["answerIndex"]:
                        st.success(f"Correct. {q['explanation']}")
                    else:
                        st.error(f"Not quite. {q['explanation']}")
                    st.caption(f"Source: {q['source']['title']} ({q['source']['source']})")
