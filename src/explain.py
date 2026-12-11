"""Generative AI explanation for the app's interactive scenarios."""
from . import llm
from .rag import answer


def explain_scenario(situation: str, chosen_option: str, retriever, category: str = None,
                     llm_chat=llm.chat) -> dict:
    question = (f"Situation: {situation}\nThe learner chose: {chosen_option}\n"
                "Is this a safe choice? Explain why or why not and what to do instead.")
    return answer(question, retriever, category=category, llm_chat=llm_chat, prompt_name="scenario")
