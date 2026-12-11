import json

from src import llm
from src.explain import explain_scenario
from src.quiz import _extract_json, generate_quiz
from tests.test_pipeline import make_retriever

GOOD = {"question": "What do you do first when cooking oil catches fire?",
        "options": ["Cover the pan with a lid", "Pour water", "Carry it outside", "Fan the flames"],
        "answerIndex": 0, "explanation": "A lid cuts off the oxygen.", "source": 1}
BAD_DUP = {**GOOD, "options": ["a", "a", "b", "c"]}
BAD_SRC = {**GOOD, "source": 99}


def test_extract_json_handles_fences():
    assert _extract_json("```json\n[{\"a\": 1}]\n```") == [{"a": 1}]


def test_quiz_keeps_valid_drops_invalid_and_keeps_answer_correct(tmp_path):
    r = make_retriever(tmp_path)
    fake = lambda m: json.dumps([GOOD, BAD_DUP, BAD_SRC])
    res = generate_quiz("oil fire in the pan", r, n=5, llm_chat=fake, min_score=0.0)
    assert res["status"] == "ok" and len(res["questions"]) == 1 and res["dropped"] == 2
    q = res["questions"][0]
    assert q["options"][q["answerIndex"]] == "Cover the pan with a lid"
    assert q["reviewed"] is False and q["source"]["title"]


def test_quiz_retries_once_on_bad_json(tmp_path):
    r = make_retriever(tmp_path)
    replies = iter(["sorry here you go", json.dumps([GOOD])])
    res = generate_quiz("oil fire in the pan", r, llm_chat=lambda m: next(replies), min_score=0.0)
    assert len(res["questions"]) == 1


def test_quiz_unsure_and_error(tmp_path):
    r = make_retriever(tmp_path)
    assert generate_quiz("quantum chromodynamics lattice", r, llm_chat=lambda m: "[]", min_score=0.5)["status"] == "unsure"

    def broken(_):
        raise llm.LLMError("quota")

    assert generate_quiz("oil fire in the pan", r, llm_chat=broken, min_score=0.0)["status"] == "error"


def test_explain_scenario_uses_scenario_prompt(tmp_path):
    r = make_retriever(tmp_path)
    seen = {}

    def fake(messages):
        seen["system"] = messages[0]["content"]
        return "Unsafe. Water spreads burning oil [1]."

    from src import rag
    old = rag.config.MIN_SCORE
    res = explain_scenario("oil fire in the pan", "Pour water on the pan", r, llm_chat=fake)
    assert "interactive safety scenario" in seen["system"] or res["status"] == "unsure"
