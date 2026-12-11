"""Generative AI quiz maker: retrieves passages about a topic, then asks the LLM to write
multiple-choice questions ONLY from them. Output matches the Android app's quiz JSON
(id, question, options, answerIndex, explanation) plus the supporting source.
Generated questions are DRAFTS: a human must review them before they go into the app."""
import json
import random
import re
import time

from . import config, llm
from .rag import load_prompt

QUIZ_K = 6


def _extract_json(text: str):
    text = re.sub(r"```(?:json)?", "", text).strip()
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1 or end < start:
        raise ValueError("no JSON array found")
    return json.loads(text[start:end + 1])


def _validate(item, n_passages):
    """Return a cleaned question dict or None if it breaks the rules."""
    try:
        question = str(item["question"]).strip()
        options = [str(o).strip() for o in item["options"]]
        index = int(item["answerIndex"])
        explanation = str(item["explanation"]).strip()
        source = int(item["source"])
    except (KeyError, TypeError, ValueError):
        return None
    if not question or not explanation or len(options) != 4 or len(set(options)) != 4:
        return None
    if any(not o for o in options) or not 0 <= index < 4 or not 1 <= source <= n_passages:
        return None
    return {"question": question, "options": options, "answerIndex": index,
            "explanation": explanation, "source": source}


def generate_quiz(topic: str, retriever, category: str = None, n: int = 5,
                  llm_chat=llm.chat, min_score: float = config.MIN_SCORE) -> dict:
    started = time.perf_counter()
    n = max(1, min(int(n), 10))
    result = {"status": "ok", "topic": topic, "questions": [], "dropped": 0,
              "prompt_version": config.PROMPT_VERSION}

    hits = retriever.search(topic, k=QUIZ_K, category=category)
    if not hits or hits[0]["score"] < min_score:
        result.update(status="unsure", message=config.UNSURE_MESSAGE)
        result["latency_sec"] = round(time.perf_counter() - started, 2)
        return result

    context = "\n\n".join(f"[{i}] ({h['title']} - {h['source']})\n{h['text']}" for i, h in enumerate(hits, 1))
    messages = [{"role": "system", "content": load_prompt("quiz")},
                {"role": "user", "content": f"Context:\n{context}\n\nWrite {n} questions about: {topic}"}]
    try:
        raw_items = None
        for attempt in range(2):          # one retry if the model does not return clean JSON
            text = llm_chat(messages)
            try:
                raw_items = _extract_json(text)
                break
            except ValueError:
                messages = messages + [{"role": "assistant", "content": text},
                                       {"role": "user", "content": "Return ONLY the JSON array, nothing else."}]
        if raw_items is None:
            raise llm.LLMError("model did not return valid JSON")
    except llm.LLMError as exc:
        result.update(status="error", message="Quiz generation is not available right now.", error=str(exc))
        result["latency_sec"] = round(time.perf_counter() - started, 2)
        return result

    rng = random.Random(config.SEED)
    for item in raw_items[:n]:
        clean = _validate(item, len(hits))
        if clean is None:
            result["dropped"] += 1
            continue
        correct = clean["options"][clean["answerIndex"]]
        rng.shuffle(clean["options"])                 # LLMs like putting the answer first
        clean["answerIndex"] = clean["options"].index(correct)
        hit = hits[clean.pop("source") - 1]
        clean["id"] = f"{category or 'gen'}_gq{len(result['questions']) + 1}"
        clean["source"] = {"title": hit["title"], "source": hit["source"], "url": hit["url"]}
        clean["reviewed"] = False
        result["questions"].append(clean)

    if not result["questions"]:
        result.update(status="unsure", message="No valid questions could be created from the sources.")
    result["latency_sec"] = round(time.perf_counter() - started, 2)
    return result
