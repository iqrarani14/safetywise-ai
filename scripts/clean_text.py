"""Light cleanup of a converted document.
    python scripts/clean_text.py "data/raw/Road Safety Syllabus (NHMP).md"
Keeps the --- header, saves a .bak copy first. Removes lines that are only a page number,
lines repeated many times (running headers/footers) and rejoins words split by a hyphen."""
import re
import sys
from collections import Counter
from pathlib import Path

MIN_REPEAT = 5

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
end = text.find("---", 3) + 3          # end of the header block
header, body = text[:end], text[end:]

path.with_suffix(".bak").write_text(text, encoding="utf-8")
body = re.sub(r"(\w)-\n(\w)", r"\1\2", body)
lines = [l.strip() for l in body.splitlines()]
counts = Counter(l for l in lines if l)
page_re = re.compile(r"(?:page|p\.)?\s*\d{1,3}(?:\s*(?:of|/)\s*\d{1,3})?", re.I)
kept = [l for l in lines
        if not (l and (page_re.fullmatch(l) or (len(l) <= 120 and counts[l] >= MIN_REPEAT)))]
clean = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()

path.write_text(header + "\n" + clean + "\n", encoding="utf-8")
print(f"words before: {len(body.split())}  after: {len(clean.split())}  (backup: {path.with_suffix('.bak').name})")