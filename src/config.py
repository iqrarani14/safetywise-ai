"""Central settings. Everything tunable lives here or in .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_RAW = ROOT / "data" / "raw"
APP_LESSONS_DIR = ROOT / "data" / "app_lessons"
INDEX_DIR = ROOT / "index"
PROMPTS_DIR = ROOT / "prompts"

# Same ids as the Android app (assets/content/<id>.json)
CATEGORIES = ["fire", "earthquake", "road", "home"]

SEED = 42
CHUNK_WORDS = int(os.getenv("CHUNK_WORDS", "180"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "40"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
TOP_K = int(os.getenv("TOP_K", "4"))
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.30"))

# OpenRouter works out of the box: set OPENROUTER_API_KEY (and LLM_MODEL). Any other
# OpenAI-compatible provider: set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL instead.
_OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY", "")
LLM_API_KEY = os.getenv("LLM_API_KEY") or _OPENROUTER_KEY
LLM_BASE_URL = os.getenv("LLM_BASE_URL") or ("https://openrouter.ai/api/v1" if _OPENROUTER_KEY else "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "500"))
LLM_REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT", "")
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1")

APP_API_KEY = os.getenv("APP_API_KEY", "")

DISCLAIMER = (
    "SafetyWise gives learning guidance and can make mistakes. "
    "It must not be used for medical, legal or financial decisions and is not a "
    "substitute for professional or emergency help. In an emergency call Rescue 1122."
)
EMERGENCY_NOTICE = "If this is happening right now, stop reading and call Rescue 1122 immediately."
UNSURE_MESSAGE = (
    "I could not find reliable information about this in my sources, so I will not guess. "
    "Please check official guidance (for example Rescue 1122 or NDMA) or ask a trained person."
)


def llm_headers(env=os.environ) -> dict:
    """Optional OpenRouter headers. Only sent when you set them in .env."""
    mapping = {"LLM_HTTP_REFERER": "HTTP-Referer", "LLM_APP_TITLE": "X-Title",
               "OPENROUTER_WORKSPACE_ID": "OpenRouter-Workspace-ID"}
    return {header: env[key] for key, header in mapping.items() if env.get(key)}
