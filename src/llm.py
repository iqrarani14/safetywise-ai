"""Generative AI part: one thin wrapper around any OpenAI-compatible chat API.
Switching provider = changing LLM_BASE_URL / LLM_API_KEY / LLM_MODEL in .env."""
from . import config
from functools import lru_cache


class LLMError(Exception):
    """Raised when the model is not configured or the API call fails."""


@lru_cache(maxsize=1)
def _client():
    from openai import OpenAI
    return OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_BASE_URL or None, timeout=30,
                  default_headers=config.llm_headers() or None, max_retries=2)

def chat(messages, temperature: float = None, max_tokens: int = None) -> str:
    if not (config.LLM_API_KEY and config.LLM_MODEL):
        raise LLMError("LLM is not configured. Fill LLM_API_KEY and LLM_MODEL in .env")
    client = _client()
    extra = {}
    if config.LLM_REASONING_EFFORT:  # "low" or "minimal" makes thinking models answer faster
        extra["extra_body"] = {"reasoning": {"effort": config.LLM_REASONING_EFFORT}}
    try:
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=messages,
            temperature=config.LLM_TEMPERATURE if temperature is None else temperature,
            max_tokens=config.LLM_MAX_TOKENS if max_tokens is None else max_tokens,
            **extra,
        )
    except Exception as exc:  # network, quota, bad key...
        raise LLMError(str(exc)) from exc
    text = (response.choices[0].message.content or "").strip()
    if not text:
        raise LLMError("The model returned an empty answer (a reasoning model may have used all tokens)")
    return text