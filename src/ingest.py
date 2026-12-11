"""Load documents. Primary source: official documents in data/raw/*.md|txt.
Optional: the Android app's lesson JSON files (only when lessons are final)."""
import json
import re
from pathlib import Path

from .config import APP_LESSONS_DIR, CATEGORIES, DATA_RAW


def parse_front_matter(text: str):
    """Files start with a --- block: title, category, source, url, licence."""
    meta, body = {}, text
    if text.lstrip().startswith("---"):
        parts = text.lstrip().split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = value.strip()
            body = parts[2]
    return meta, body.strip()


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def load_documents(raw_dir: Path = DATA_RAW):
    docs = []
    for path in sorted(Path(raw_dir).rglob("*")):
        if path.suffix.lower() not in {".md", ".txt"} or path.name.lower() == "readme.md":
            continue
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
        if not body:
            continue
        category = meta.get("category", "").lower()
        if category not in CATEGORIES:
            raise ValueError(f"{path.name}: category must be one of {CATEGORIES}, got '{category}'")
        if not meta.get("source"):
            raise ValueError(f"{path.name}: 'source' is required in the header (SOP-9.1)")
        docs.append({
            "doc_id": slugify(path.stem),
            "title": meta.get("title", path.stem),
            "category": category,
            "source": meta["source"],
            "url": meta.get("url", ""),
            "text": body,
        })
    return docs


def load_app_lessons(lessons_dir: Path = APP_LESSONS_DIR):
    """Turn the app's lesson JSON into documents so the chatbot can point to lessons.
    Copy assets/content/*.json into data/app_lessons/ once the lessons are final."""
    docs = []
    for path in sorted(Path(lessons_dir).glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        category = data["id"]
        for lesson in data.get("lessons", []):
            text = (f"{lesson['summary']} {lesson['overview']} "
                    f"Steps: {' '.join(lesson['steps'])} "
                    f"Avoid: {' '.join(lesson['avoid'])} Tip: {lesson['tip']}")
            docs.append({"doc_id": lesson["id"], "title": lesson["title"], "category": category,
                         "source": "SafetyWise lesson", "url": f"lesson:{lesson['id']}", "text": text})
        for sc in data.get("scenarios", []):
            options = " ".join(f"{o['text']}: {o['feedback']}" for o in sc["options"])
            docs.append({"doc_id": sc["id"], "title": sc["title"], "category": category,
                         "source": "SafetyWise scenario", "url": f"scenario:{sc['id']}",
                         "text": f"{sc['situation']} {options}"})
    return docs
