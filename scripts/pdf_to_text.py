"""Convert PDFs in data/raw_pdf/ to .md files in data/raw/ with a header you then complete.
    python scripts/pdf_to_text.py
Open each generated file, fill title/category/source/url/licence, delete headers/footers/page
numbers, and check the text is clean. Scanned PDFs need OCR (this script skips empty pages)."""
import sys
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
HEADER = "---\ntitle: {title}\ncategory: FILL_ONE_OF_fire_earthquake_road_home\nsource: FILL_ORGANISATION\nurl: FILL_URL\nlicence: FILL_LICENCE_OR_PERMISSION\n---\n"

for pdf in sorted((ROOT / "data" / "raw_pdf").glob("*.pdf")):
    out = ROOT / "data" / "raw" / f"{pdf.stem}.md"
    if out.exists():
        print("skip (exists):", out.name)
        continue
    pages = [(p.extract_text() or "").strip() for p in PdfReader(str(pdf)).pages]
    text = "\n\n".join(p for p in pages if p)
    if not text:
        print("no text found (scanned?):", pdf.name, file=sys.stderr)
        continue
    out.write_text(HEADER.format(title=pdf.stem) + text, encoding="utf-8")
    print("written:", out.name)
