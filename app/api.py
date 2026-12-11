"""REST API for the Android app:  uvicorn app.api:app --host 0.0.0.0 --port 8000
Contract is documented in docs/ANDROID_INTEGRATION.md"""
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src import config
from src.explain import explain_scenario
from src.quiz import generate_quiz
from src.rag import answer
from src.retrieval import Retriever

app = FastAPI(title="SafetyWise AI API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    category: Optional[str] = None


class QuizRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    category: Optional[str] = None
    n: int = Field(default=5, ge=1, le=10)


class ExplainRequest(BaseModel):
    situation: str = Field(..., min_length=3, max_length=500)
    chosen_option: str = Field(..., min_length=1, max_length=300)
    category: Optional[str] = None


def _check(x_api_key, category):
    if config.APP_API_KEY and x_api_key != config.APP_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if category and category not in config.CATEGORIES:
        raise HTTPException(status_code=422, detail=f"category must be one of {config.CATEGORIES}")


@lru_cache(maxsize=1)
def get_retriever():
    return Retriever()

@app.on_event("startup")
def warm_up():
    retriever = get_retriever()
    answer("warm up", retriever, category="fire")  # one full call: embedding + LLM

@app.get("/health")
def health():
    return {"status": "ok", "prompt_version": config.PROMPT_VERSION}


@app.post("/chat")
def chat(req: ChatRequest, x_api_key: Optional[str] = Header(default=None)):
    if config.APP_API_KEY and x_api_key != config.APP_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message is empty")
    if req.category and req.category not in config.CATEGORIES:
        raise HTTPException(status_code=422, detail=f"category must be one of {config.CATEGORIES}")
    res = answer(message, get_retriever(), category=req.category)
    return {
        "status": res["status"], "answer": res["answer"], "sources": res["sources"],
        "emergency": res["emergency"],
        "emergency_notice": config.EMERGENCY_NOTICE if res["emergency"] else None,
        "disclaimer": config.DISCLAIMER, "latency_sec": res["latency_sec"],
    }


@app.post("/quiz")
def quiz(req: QuizRequest, x_api_key: Optional[str] = Header(default=None)):
    _check(x_api_key, req.category)
    res = generate_quiz(req.topic.strip(), get_retriever(), category=req.category, n=req.n)
    return {"status": res["status"], "questions": res["questions"], "message": res.get("message"),
            "disclaimer": config.DISCLAIMER, "latency_sec": res["latency_sec"]}


@app.post("/explain")
def explain(req: ExplainRequest, x_api_key: Optional[str] = Header(default=None)):
    _check(x_api_key, req.category)
    res = explain_scenario(req.situation.strip(), req.chosen_option.strip(), get_retriever(), category=req.category)
    return {"status": res["status"], "answer": res["answer"], "sources": res["sources"],
            "disclaimer": config.DISCLAIMER, "latency_sec": res["latency_sec"]}
