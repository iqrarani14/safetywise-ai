# Data (SOP-4.3, SOP-9.1)

Knowledge base = public safety documents. Every document needs a source and a licence or permission note.

## How to add a document
1. Put the PDF in `data/raw_pdf/` and run `python scripts/pdf_to_text.py`, or write a `.md` file in `data/raw/` yourself.
2. Every file in `data/raw/` starts with this header (all four are required except `url`/`licence` which are strongly advised):

```
---
title: Using a fire extinguisher
category: fire          # one of: fire, earthquake, road, home  (same ids as the Android app)
source: Rescue 1122
url: https://...
licence: Public safety guidance, permission checked on YYYY-MM-DD
---
(clean text of the document here)
```
3. Remove page numbers, headers and footers. Read the text once: bad text gives bad answers.
4. Add a row to the table below.
5. Rebuild the index: `python scripts/build_index.py`

## Source Register

| File (`data/raw/`) | Title | Category | Source | URL | Licence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `usfa_fire.md` | USFA Home Fire Safety | fire | USFA | https://www.usfa.fema.gov/ | Public Domain |
| `ndma_fire.md` | NDMA Fire Safety Guidelines | fire | NDMA Pakistan | http://www.ndma.gov.pk/ | Public Official |
| `ndma_earthquake.md` | NDMA Earthquake Safety Guidelines | earthquake | NDMA Pakistan | http://www.ndma.gov.pk/ | Public Official |
| `nhmp_road.md` | NHMP Road & Highway Safety Rules | road | NHMP Pakistan | http://nhmp.gov.pk/ | Public Official |
| `icrc_first_aid.md` | ICRC First Aid & Emergency Care | home | ICRC | https://www.icrc.org/ | Public Official |
| `who_burns.md` | WHO Burns Prevention and First Aid Guidelines | home | World Health Organization (WHO) | https://www.who.int/news-room/fact-sheets/detail/burns | Public Official |
| `gas_safety.md` | Winter Gas Saving and Safety Guidelines (SNGPL & SSGC) | home | SNGPL / SSGC Guidelines (BillHelp PK) | https://billhelp.pk/blog/gas-saving-tips-winter-sngpl-ssgc | Public Article |

## Corpus Summary
- **Total Documents:** 7
- **Total Chunks:** 147 (`earthquake`: 38, `home`: 36, `road`: 61, `fire`: 12)
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)

## Excluded Files (`data/excluded/`)
- **IFRC First Aid Guidelines:** Excluded due to excessive document length and overlapping basic first-aid instructions already covered concisely by the ICRC and WHO guidelines.

Plan: about 20 to 30 documents in total (5 to 8 per category). No personal data is collected (SOP-9.2).

## App lessons (optional, later)
The Android app lessons are not part of the index yet. When they are final, copy
`android-app/.../assets/content/*.json` into `data/app_lessons/` and run
`python scripts/build_index.py --with-app-lessons`. The chatbot can then point users to the app's own lessons.
