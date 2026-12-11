# Prompt version log (SOP: keep a log of prompt versions and what changed)

Rule: never edit a version after you used it for results. Copy to `system_v2.txt`, change it, and add a row here. Tune prompts on the DEV questions only.

| Version | Date | File(s) | What changed | Why / effect on dev questions |
|---|---|---|---|---|
| v1 | 2026-12-01 | `system_v1.txt`, `baseline_v1.txt` | First initial system and baseline prompts | Baseline reference for comparison |
| v1 | 2026-12-01 | `scenario_v1.txt` | Scenario explanation prompt | Initial scenario mode setup |
| v1 | 2026-12-01 | `quiz_v1.txt` | Quiz generator prompt (JSON output) | Initial quiz mode setup |
| v2 | 2026-12-04 | `system_v2.txt`, `baseline_v2.txt` | Limited answer to 6 steps / 120 words and added explicit English/Roman Urdu script rule | Fixed max_tokens truncation (~21s to ~2.5s) and stopped Devanagari/Hindi script output (3/9 dev answers) |
| v3 | 2026-12-11 | `baseline_v3.txt` | Preserved post-run language rule update as a separate version (`baseline_v3.txt`) | Keeps `baseline_v2.txt` immutable per SOP-8 before final evaluation |