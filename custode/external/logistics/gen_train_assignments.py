#!/usr/bin/env python3
"""Write TRAIN_ASSIGNMENTS.md: brief + batches of 3 curated training cases."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(HERE, "cases_train", "plan.json"), encoding="utf-8"))
B = 3
batches = [plan[i:i + B] for i in range(0, len(plan), B)]
BRIEF = """# TRAINING case brief — one agent per batch of 3, mega-curated

Read first: `BRIEF.md` (document shape, references, gold rules), `train_schema.json`
(the training queue fields/enums), `taxonomy.json` (scenario_class/tag meanings),
`train_gate.py` (the checks), and one accepted eval case under `cases/` for style.

For each assigned case:
- Websearch / webfetch 2-6 REAL sources on the artifact. Take structure, field names
  and conventions only; never copy sentences. The `## Appendix` is our own plant rule.
- Write exactly ONE JSON at the given path, keys exactly:
  `id, queue, scenario_class, scenario_tag, document, query, trap, references, gold`.
- `document`: markdown, 1600-1900 words (hard wall 2500), >=2 markdown tables, an
  `## Appendix` that decides the hard part (precedence / tolerance / unit). NEVER print
  the answer: no `status:`/`result:`/`disposition:`/`class:` next to its field name.
- `gold`: every train_schema field in order; each `{value, source, confidence}`. A
  non-null `source` must be an exact >=8-char substring printed in the document. Null
  only if the field is nullable and genuinely undecided, with a >=15-char reason. Enums
  are never null (use `unknown`). Confidence: 0.97 printed / 0.85 derived / 0.75
  disambiguated / 0.05 null.
- Conventions: dates YYYY-MM-DD, currency ISO 4217, units canonical.
- `references`: >=2 real https URLs, each with a `borrowed` sentence (>=15 chars).
  `query`: >=6 words. `trap`: >=8 words.
- Verify: `python train_gate.py --case <path>` until it prints `"fails": []`.
- Distinguish: run `python maxcont.py <path>`; it must print a value < 0.6. If it
  prints 0.6 or more, rewrite the document to be clearly different (other artifact
  sub-type, structure, wording) and re-run until both checks pass.

Reply one line per case: `<id> PASS` or `<id> FAIL <reason>`.
"""
lines = [BRIEF, "\nTotal training cases: %d  |  Batches: %d\n\n## Batches\n" % (len(plan), len(batches))]
for i, b in enumerate(batches, 1):
    lines.append("\n### Batch %d\n" % i)
    for r in b:
        lines.append("- `%s`  queue=%s  class=%s  tag=%s\n" % (r["path"], r["queue"], r["scenario_class"], r["scenario_tag"]))
open(os.path.join(HERE, "TRAIN_ASSIGNMENTS.md"), "w", encoding="utf-8").write("".join(lines))
print("wrote TRAIN_ASSIGNMENTS.md", len(plan), "cases", len(batches), "batches")
